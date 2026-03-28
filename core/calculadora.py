from core.models import CursoFatec, NotaCorte

def simular_aprovacao(nome_fatec, nome_curso, periodo, nota_candidato):
    """
   Calculdadora Fatec.
   Recebe os dados do candidato e cruza com o histórico do banco de dados (apenas 2026) para prever as chances de aprovação
    """
    
    #Encontra o ID do curso da Fatec e turno
    try:
        curso_fatec = CursoFatec.objects.get(
            fatec__nome__icontains=nome_fatec,
            curso__nome__icontains=nome_curso,
            periodo__icontains=periodo
        )
    except CursoFatec.DoesNotExist:
        return {"erro": "Curso ou Unidade não encontrada no banco."}

    #Busca o histórico de notas de corte para o curso
    historico = NotaCorte.objects.filter(
        curso_fatec=curso_fatec, 
        ano=2026, 
        semestre=1
    ).order_by('nota')

    if not historico.exists():
        return {"erro": "Sem dados históricos para este curso."}

    #Pega a nota dos classificados e do último da fila (Suplente)
    corte_direto = historico.filter(situacao='Classificado').first()
    ultimo_suplente = historico.filter(situacao='Suplente').first()

    nota_corte_oficial = corte_direto.nota if corte_direto else 0
    nota_minima_suplente = ultimo_suplente.nota if ultimo_suplente else nota_corte_oficial

    if nota_candidato >= nota_corte_oficial:
        return {
            "nota_corte_exibicao": round(nota_corte_oficial, 2),
            "status_texto": "APROVADO",
            "classe_cor": "aprovado"
        }
    
    elif nota_candidato >= nota_minima_suplente:
        return {
            "nota_corte_exibicao": round(nota_minima_suplente, 2),
            "status_texto": "SUPLENTE",
            "classe_cor": "suplente"
        }
    
    else:
        return {
            "nota_corte_exibicao": round(nota_corte_oficial, 2),
            "status_texto": "REPROVADO",
            "classe_cor": "reprovado"
        }