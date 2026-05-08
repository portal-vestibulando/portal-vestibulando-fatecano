from django.db.models import Min

from core.models import CursoFatec, NotaCorte


# ---------------------------------------------------------------------------
# Lógica de simulação de aprovação (cruza NFC com histórico do banco)
#
# O cálculo da NFC (Anexo II do edital) acontece no front-end —
# ver static/js/calculadora.js. Aqui o backend recebe a nota já pronta.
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

    notas_por_periodo = (
        NotaCorte.objects
        .filter(curso_fatec=curso_fatec)
        .values("ano", "semestre", "situacao")
        .annotate(nota_minima=Min("nota"))
        .order_by("-ano", "-semestre")
    )

    if not notas_por_periodo.exists():
        return {"erro": "Sem dados históricos para este curso."}

    agregado: dict[tuple, dict] = {}
    for row in notas_por_periodo:
        chave = (row["ano"], row["semestre"])
        agregado.setdefault(chave, {})
        if row["situacao"] == "Classificado":
            agregado[chave]["nota_corte"] = row["nota_minima"]
        elif row["situacao"] == "Suplente":
            agregado[chave]["nota_suplente"] = row["nota_minima"]

    historico_cortes = [
        {
            "periodo": f"{ano}/{sem}",
            "nota_corte": round(vals.get("nota_corte"), 2) if vals.get("nota_corte") is not None else None,
            "nota_suplente": round(vals.get("nota_suplente"), 2) if vals.get("nota_suplente") is not None else None,
        }
        for (ano, sem), vals in agregado.items()
    ]

    recente = historico_cortes[0]
    nota_corte_oficial = recente["nota_corte"] or 0
    nota_minima_suplente = recente["nota_suplente"] or nota_corte_oficial

    ano_recente, sem_recente = list(agregado.keys())[0]
    posicao_estimada = (
        NotaCorte.objects.filter(
            curso_fatec=curso_fatec,
            ano=ano_recente,
            semestre=sem_recente,
            nota__gt=nota_candidato,
        ).count()
        + 1
    )
    pontos_para_classificado = (
        round(nota_corte_oficial - nota_candidato, 2)
        if nota_candidato < nota_corte_oficial
        else 0
    )

    base = {
        "tipo_analise": "especifico",
        "nota_corte_exibicao": nota_corte_oficial,
        "posicao_estimada": posicao_estimada,
        "pontos_para_classificado": pontos_para_classificado,
        "historico_cortes": historico_cortes,
    }

    if nota_candidato >= nota_corte_oficial:
        return {**base, "status_texto": "APROVADO", "classe_cor": "aprovado"}
    if nota_candidato >= nota_minima_suplente:
        return {**base, "status_texto": "SUPLENTE", "classe_cor": "suplente"}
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