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

def simular_aprovacao(nome_fatec, nome_curso, periodo, nota_candidato):
    """
    Calculadora Fatec.
    Recebe a nota final do candidato (NFC, já calculada) e cruza com o
    histórico do banco de dados para prever as chances de aprovação.
    O status é determinado pelo período mais recente disponível no banco.
    O campo `historico_cortes` retorna todos os períodos para exibição na UI.
    """

    if nota_candidato is None or nota_candidato < 0 or nota_candidato > 113:
        return {"erro": "Nota inválida. O valor deve estar entre 0 e 113."}

    # Encontra o ID do curso da Fatec e turno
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

    # Todos os períodos com dados, do mais recente ao mais antigo
    periodos = (
        NotaCorte.objects
        .filter(curso_fatec=curso_fatec)
        .values("ano", "semestre")
        .distinct()
        .order_by("-ano", "-semestre")
    )

    if not periodos.exists():
        return {"erro": "Sem dados históricos para este curso."}

    # Monta histórico completo de cortes por semestre
    historico_cortes = []
    for p in periodos:
        ano, sem = p["ano"], p["semestre"]
        classificados = NotaCorte.objects.filter(
            curso_fatec=curso_fatec, ano=ano, semestre=sem, situacao="Classificado"
        ).order_by("nota")
        suplentes = NotaCorte.objects.filter(
            curso_fatec=curso_fatec, ano=ano, semestre=sem, situacao="Suplente"
        ).order_by("nota")

        nota_corte = round(classificados.first().nota, 2) if classificados.exists() else None
        nota_suplente = round(suplentes.first().nota, 2) if suplentes.exists() else None

        historico_cortes.append({
            "periodo": f"{ano}/{sem}",
            "nota_corte": nota_corte,
            "nota_suplente": nota_suplente,
        })

    # Status baseado no período mais recente
    recente = historico_cortes[0]
    nota_corte_oficial = recente["nota_corte"] or 0
    nota_minima_suplente = recente["nota_suplente"] or nota_corte_oficial

    base = {
        "nota_corte_exibicao": nota_corte_oficial,
        "historico_cortes": historico_cortes,
    }

    if nota_candidato >= nota_corte_oficial:
        return {**base, "status_texto": "APROVADO", "classe_cor": "aprovado"}

    if nota_candidato >= nota_minima_suplente:
        return {**base, "nota_corte_exibicao": nota_minima_suplente, "status_texto": "SUPLENTE", "classe_cor": "suplente"}

    return {**base, "status_texto": "REPROVADO", "classe_cor": "reprovado"}