"""
Testes de integração para a função simular_aprovacao (cruza nota do candidato com histórico do banco).
"""

import pytest
from core.models import Fatec, Curso, CursoFatec, NotaCorte
from core.calculadora import simular_aprovacao


# ===========================================================================
# simular_aprovacao: integração com banco de dados (Django fixtures)
# ===========================================================================

@pytest.mark.django_db
class TestSimularAprovacao:
    def setup_method(self):
        self.fatec = Fatec.objects.create(nome="Fatec São Paulo", codigo_unidade="001", cidade="São Paulo")
        self.curso = Curso.objects.create(nome="Análise e Desenvolvimento de Sistemas")
        self.curso_fatec = CursoFatec.objects.create(
            fatec=self.fatec,
            curso=self.curso,
            periodo="Noite",
            codigo_curso="123",
            ativo=True,
        )

    def _cria_nota(self, situacao, nota, posicao):
        NotaCorte.objects.create(
            curso_fatec=self.curso_fatec,
            ano=2026,
            semestre=1,
            posicao=posicao,
            situacao=situacao,
            nota=nota,
        )

    # --- Erros de busca ---

    def test_fatec_nao_encontrada(self):
        resultado = simular_aprovacao("Fatec Inexistente", "Análise", "Noite", 70.0)
        assert resultado == {"erro": "Curso ou Unidade não encontrada no banco."}

    def test_curso_nao_encontrado(self):
        resultado = simular_aprovacao("São Paulo", "Curso Inexistente", "Noite", 70.0)
        assert resultado == {"erro": "Curso ou Unidade não encontrada no banco."}

    def test_periodo_nao_encontrado(self):
        resultado = simular_aprovacao("São Paulo", "Análise", "Manhã", 70.0)
        assert resultado == {"erro": "Curso ou Unidade não encontrada no banco."}

    def test_sem_historico_de_notas(self):
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 70.0)
        assert resultado == {"erro": "Sem dados históricos para este curso."}

    # --- Aprovado ---

    def test_aprovado_acima_da_nota_de_corte(self):
        self._cria_nota("Classificado", 60.0, posicao=1)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 75.0)
        assert resultado["status_texto"] == "APROVADO"
        assert resultado["classe_cor"] == "aprovado"
        assert resultado["nota_corte_exibicao"] == 60.0

    def test_aprovado_exatamente_na_nota_de_corte(self):
        self._cria_nota("Classificado", 60.0, posicao=1)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 60.0)
        assert resultado["status_texto"] == "APROVADO"

    # --- Suplente ---

    def test_suplente_entre_corte_e_minima_suplente(self):
        self._cria_nota("Classificado", 65.0, posicao=1)
        self._cria_nota("Suplente", 55.0, posicao=2)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 60.0)
        assert resultado["status_texto"] == "SUPLENTE"
        assert resultado["classe_cor"] == "suplente"
        # nota_corte_exibicao sempre mostra a nota de corte real (aprovação)
        assert resultado["nota_corte_exibicao"] == 65.0
        # posição 2 pois só 65.0 está acima de 60.0
        assert resultado["posicao_estimada"] == 2
        # faltam 5 pontos para ser classificado (65.0 - 60.0)
        assert resultado["pontos_para_classificado"] == 5.0

    def test_suplente_exatamente_na_nota_minima_suplente(self):
        self._cria_nota("Classificado", 65.0, posicao=1)
        self._cria_nota("Suplente", 55.0, posicao=2)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 55.0)
        assert resultado["status_texto"] == "SUPLENTE"

    # --- Reprovado ---

    def test_reprovado_abaixo_de_tudo(self):
        self._cria_nota("Classificado", 65.0, posicao=1)
        self._cria_nota("Suplente", 55.0, posicao=2)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 40.0)
        assert resultado["status_texto"] == "REPROVADO"
        assert resultado["classe_cor"] == "reprovado"
        assert resultado["nota_corte_exibicao"] == 65.0

    def test_reprovado_sem_suplente_usa_nota_corte_como_fallback(self):
        self._cria_nota("Classificado", 65.0, posicao=1)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 50.0)
        assert resultado["status_texto"] == "REPROVADO"
        assert resultado["nota_corte_exibicao"] == 65.0

    # --- Arredondamento ---

    def test_nota_exibicao_arredondada_em_duas_casas(self):
        self._cria_nota("Classificado", 72.555, posicao=1)
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 80.0)
        assert resultado["nota_corte_exibicao"] == 72.56

    # --- Busca parcial (icontains) ---

    def test_busca_por_nome_parcial_fatec(self):
        self._cria_nota("Classificado", 60.0, posicao=1)
        resultado = simular_aprovacao("paulo", "análise", "noite", 70.0)
        assert resultado["status_texto"] == "APROVADO"

    # --- Histórico completo ---

    def test_historico_retorna_todos_os_semestres(self):
        for ano in [2024, 2025, 2026]:
            NotaCorte.objects.create(
                curso_fatec=self.curso_fatec, ano=ano, semestre=1,
                posicao=1, situacao="Classificado", nota=60.0 + ano - 2024,
            )
        resultado = simular_aprovacao("São Paulo", "Análise", "Noite", 70.0)
        assert len(resultado["historico_cortes"]) == 3
        assert resultado["historico_cortes"][0]["periodo"] == "2026/1"

    def test_n_mais_1_queries_especifico(self):
        """Com múltiplos semestres, deve usar queries fixas independente do histórico."""
        for ano in [2023, 2024, 2025, 2026]:
            NotaCorte.objects.create(
                curso_fatec=self.curso_fatec, ano=ano, semestre=1,
                posicao=1, situacao="Classificado", nota=65.0,
            )
            NotaCorte.objects.create(
                curso_fatec=self.curso_fatec, ano=ano, semestre=1,
                posicao=2, situacao="Suplente", nota=55.0,
            )
        from django.test.utils import CaptureQueriesContext
        from django.db import connection
        with CaptureQueriesContext(connection) as ctx:
            simular_aprovacao("São Paulo", "Análise", "Noite", 70.0)
        # 1 get curso_fatec + 1 periodos + 1 historico agregado + 1 posicao = 4 queries fixas
        assert len(ctx.captured_queries) <= 4, (
            f"N+1 detectado: {len(ctx.captured_queries)} queries para 4 semestres"
        )

@pytest.mark.django_db
class TestSimularAprovacaoHierarquica:
    def setup_method(self):
        self.fatec = Fatec.objects.create(nome="Fatec Bauru")
        self.curso1 = Curso.objects.create(nome="Jogos Digitais")
        self.curso2 = Curso.objects.create(nome="Sistemas")
        self.cf1 = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso1, periodo="Noite", ativo=True)
        self.cf2 = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso2, periodo="Manhã", ativo=True)
        
        NotaCorte.objects.create(curso_fatec=self.cf1, ano=2026, semestre=1, posicao=1, situacao="Classificado", nota=80.0)
        NotaCorte.objects.create(curso_fatec=self.cf2, ano=2026, semestre=1, posicao=1, situacao="Classificado", nota=60.0)
        
    def test_geral(self):
        res = simular_aprovacao("", "", "", 70.0)
        assert res["tipo_analise"] == "geral"
        assert res["taxa_sucesso"] == 50.0 # 1 aprova, 1 reprova
        assert len(res["aprovados_top"]) == 1
        assert len(res["reprovados_quase"]) == 1

    def test_fatec(self):
        res = simular_aprovacao("Bauru", "", "", 70.0)
        assert res["tipo_analise"] == "fatec"
        assert res["fatec_nome"] == "Fatec Bauru"
        assert len(res["aprovados"]) == 1
        assert len(res["reprovados"]) == 1

    def test_curso(self):
        res = simular_aprovacao("Bauru", "Jogos", "", 70.0)
        assert res["tipo_analise"] == "curso"
        assert len(res["turnos"]) == 1
        assert res["turnos"][0]["status"] == "reprovado"


