import pytest
from core.models import Fatec, Curso, CursoFatec, NotaCorte
from core.calculadora import simular_aprovacao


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
        assert resultado["nota_corte_exibicao"] == 55.0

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
