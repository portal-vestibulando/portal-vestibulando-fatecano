from core.models import CursoFatec, NotaCorte


# ---------------------------------------------------------------------------
# Funções de cálculo conforme Anexo II
# ---------------------------------------------------------------------------

def calcular_p(npc: float) -> float:
    """
    Converte o número de acertos na prova objetiva (NPC, de 0 a 60) em nota P (0 a 100).
    P = (100 × NPC) / 60
    """
    return (100 * npc) / 60


def calcular_n(p: float, enem: float | None = None) -> float:
    """
    Calcula a nota final da parte objetiva (N), opcionalmente beneficiada pela nota do ENEM.
    N = ((4 × P) + (1 × ENEM)) / 5  se ENEM > P
    N = P                             se ENEM <= P ou ENEM não informado
    """
    if enem is not None and enem > p:
        return ((4 * p) + (1 * enem)) / 5
    return p


def calcular_nf(n: float, r: float) -> float:
    """
    Calcula a nota final da prova (NF), combinando a parte objetiva (N) e a redação (R).
    NF = ((8 × N) + (2 × R)) / 10
    """
    return ((8 * n) + (2 * r)) / 10


def calcular_nfc(nf: float, escola_publica: bool, afrodescendente: bool) -> float:
    """
    Aplica a Pontuação Acrescida para obter a Nota Final do Candidato (NFC).
    Critérios:
       × 1,13  → afrodescendente E escola pública integral
       × 1,10  → NÃO afrodescendente E escola pública integral
       × 1,03  → afrodescendente (sem escola pública)
       × 1,00  → nenhuma das situações anteriores
    """
    if afrodescendente and escola_publica:
        return nf * 1.13
    if escola_publica:
        return nf * 1.10
    if afrodescendente:
        return nf * 1.03
    return nf


def calcular_nota_candidato(
    npc: float,
    r: float,
    enem: float | None = None,
    escola_publica: bool = False,
    afrodescendente: bool = False,
) -> float:
    """
    Pipeline completo: NPC + R + ENEM (opcional) → NFC.
    Retorna a Nota Final do Candidato (NFC) arredondada em 2 casas decimais.
    """
    p = calcular_p(npc)
    n = calcular_n(p, enem)
    nf = calcular_nf(n, r)
    return round(calcular_nfc(nf, escola_publica, afrodescendente), 2)


# ---------------------------------------------------------------------------
# Lógica de simulação de aprovação (cruza NFC com histórico do banco)
# ---------------------------------------------------------------------------

def get_corte_periodo():
    latest = NotaCorte.objects.order_by("-ano", "-semestre").first()
    if not latest:
        return None, None
    return latest.ano, latest.semestre

def get_cortes(ano, sem, queryset_filter):
    notas = NotaCorte.objects.filter(
        ano=ano, semestre=sem, situacao="Classificado", **queryset_filter
    ).select_related("curso_fatec__curso", "curso_fatec__fatec")
    
    cortes = {}
    for n in notas:
        cf_id = n.curso_fatec_id
        if cf_id not in cortes or cortes[cf_id].nota > n.nota:
            cortes[cf_id] = n
    return cortes.values()

def simular_aprovacao_geral(nota_candidato):
    ano, sem = get_corte_periodo()
    if not ano:
        return {"erro": "Sem dados"}
    
    cortes = get_cortes(ano, sem, {})
    aprovados, reprovados = [], []
    for n in cortes:
        item = {
            "fatec": n.curso_fatec.fatec.nome,
            "curso": n.curso_fatec.curso.nome,
            "turno": n.curso_fatec.periodo,
            "nota_corte": round(n.nota, 2),
            "margem": round(nota_candidato - n.nota, 2)
        }
        if item["margem"] >= 0:
            aprovados.append(item)
        else:
            reprovados.append(item)
        
    aprovados.sort(key=lambda x: x["nota_corte"], reverse=True)
    reprovados.sort(key=lambda x: x["margem"], reverse=True)
    
    total = max(len(aprovados) + len(reprovados), 1)
    
    return {
        "tipo_analise": "geral",
        "taxa_sucesso": round(len(aprovados) / total * 100, 1),
        "total_cursos": total,
        "aprovados_top": aprovados[:5],
        "reprovados_quase": reprovados[:5]
    }

def simular_aprovacao_fatec(nome_fatec, nota_candidato):
    ano, sem = get_corte_periodo()
    if not ano:
        return {"erro": "Sem dados"}
    
    cortes = get_cortes(ano, sem, {"curso_fatec__fatec__nome__icontains": nome_fatec})
    if not cortes:
        return {"erro": "Fatec não encontrada ou sem histórico."}
    
    aprovados, reprovados = [], []
    for n in cortes:
        item = {
            "curso": n.curso_fatec.curso.nome,
            "turno": n.curso_fatec.periodo,
            "nota_corte": round(n.nota, 2)
        }
        if nota_candidato >= n.nota:
            aprovados.append(item)
        else:
            reprovados.append(item)
        
    fatec_nome = list(cortes)[0].curso_fatec.fatec.nome
    
    aprovados.sort(key=lambda x: x["curso"])
    reprovados.sort(key=lambda x: x["curso"])
    
    return {
        "tipo_analise": "fatec",
        "fatec_nome": fatec_nome,
        "aprovados": aprovados,
        "reprovados": reprovados
    }

def simular_aprovacao_curso(nome_fatec, nome_curso, nota_candidato):
    ano, sem = get_corte_periodo()
    if not ano:
        return {"erro": "Sem dados"}
    
    cortes = get_cortes(ano, sem, {
        "curso_fatec__fatec__nome__icontains": nome_fatec,
        "curso_fatec__curso__nome__icontains": nome_curso
    })
    
    if not cortes:
        return {"erro": "Curso não encontrado nesta Fatec."}
    
    turnos = []
    for n in cortes:
        status = "aprovado" if nota_candidato >= n.nota else "reprovado"
        turnos.append({
            "turno": n.curso_fatec.periodo,
            "nota_corte": round(n.nota, 2),
            "status": status,
            "margem": round(nota_candidato - n.nota, 2)
        })
        
    primeiro = list(cortes)[0]
    return {
        "tipo_analise": "curso",
        "fatec_nome": primeiro.curso_fatec.fatec.nome,
        "curso_nome": primeiro.curso_fatec.curso.nome,
        "turnos": turnos
    }

def simular_aprovacao_especifica(nome_fatec, nome_curso, periodo, nota_candidato):
    try:
        curso_fatec = CursoFatec.objects.get(
            fatec__nome__icontains=nome_fatec,
            curso__nome__icontains=nome_curso,
            periodo__icontains=periodo,
        )
    except CursoFatec.DoesNotExist:
        return {"erro": "Curso ou Unidade não encontrada no banco."}
    except CursoFatec.MultipleObjectsReturned:
        return {"erro": "Mais de um curso encontrado com esses dados. Seja mais específico."}

    periodos = (NotaCorte.objects.filter(curso_fatec=curso_fatec)
                .values("ano", "semestre").distinct().order_by("-ano", "-semestre"))

    if not periodos.exists():
        return {"erro": "Sem dados históricos para este curso."}

    historico_cortes = []
    for p in periodos:
        ano, sem = p["ano"], p["semestre"]
        classificados = NotaCorte.objects.filter(curso_fatec=curso_fatec, ano=ano, semestre=sem, situacao="Classificado").order_by("nota")
        suplentes = NotaCorte.objects.filter(curso_fatec=curso_fatec, ano=ano, semestre=sem, situacao="Suplente").order_by("nota")
        
        historico_cortes.append({
            "periodo": f"{ano}/{sem}",
            "nota_corte": round(classificados.first().nota, 2) if classificados.exists() else None,
            "nota_suplente": round(suplentes.first().nota, 2) if suplentes.exists() else None,
        })

    recente = historico_cortes[0]
    nota_corte_oficial = recente["nota_corte"] or 0
    nota_minima_suplente = recente["nota_suplente"] or nota_corte_oficial

    base = {
        "tipo_analise": "especifico",
        "nota_corte_exibicao": nota_corte_oficial,
        "historico_cortes": historico_cortes,
    }

    if nota_candidato >= nota_corte_oficial:
        return {**base, "status_texto": "APROVADO", "classe_cor": "aprovado"}
    if nota_candidato >= nota_minima_suplente:
        return {**base, "nota_corte_exibicao": nota_minima_suplente, "status_texto": "SUPLENTE", "classe_cor": "suplente"}
    return {**base, "status_texto": "REPROVADO", "classe_cor": "reprovado"}


def simular_aprovacao(nome_fatec, nome_curso, periodo, nota_candidato):
    """
    Roteador da Calculadora Fatec.
    Se enviar apenas parte dos parâmetros, avalia chance na hierarquia geral/fatec/curso/turno.
    """
    if nota_candidato is None or nota_candidato < 0 or nota_candidato > 113:
        return {"erro": "Nota inválida. O valor deve estar entre 0 e 113."}

    if not nome_fatec and not nome_curso and not periodo:
        return simular_aprovacao_geral(nota_candidato)
    if nome_fatec and not nome_curso and not periodo:
        return simular_aprovacao_fatec(nome_fatec, nota_candidato)
    if nome_fatec and nome_curso and not periodo:
        return simular_aprovacao_curso(nome_fatec, nome_curso, nota_candidato)
        
    return simular_aprovacao_especifica(nome_fatec, nome_curso, periodo, nota_candidato)