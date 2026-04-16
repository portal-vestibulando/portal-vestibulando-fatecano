"""
Testes unitários para as funções de cálculo de nota conforme Anexo II do edital Fatec.
Também cobre a função simular_aprovacao (integração com banco de dados).
"""

import pytest
from core.models import Fatec, Curso, CursoFatec, NotaCorte
from core.calculadora import (
    calcular_p,
    calcular_n,
    calcular_nf,
    calcular_nfc,
    calcular_nota_candidato,
    simular_aprovacao,
)


# ===========================================================================
# calcular_p: P = (100 × NPC) / 60
# ===========================================================================

class TestCalcularP:
    def test_zero_acertos(self):
        assert calcular_p(0) == 0.0

    def test_todos_acertos(self):
        assert calcular_p(60) == pytest.approx(100.0)

    def test_metade_acertos(self):
        assert calcular_p(30) == pytest.approx(50.0)

    def test_resultado_nao_inteiro(self):
        # 40 acertos → (100*40)/60 ≈ 66.666...
        assert calcular_p(40) == pytest.approx(66.6667, rel=1e-4)

    def test_um_acerto(self):
        assert calcular_p(1) == pytest.approx(100 / 60)


# ===========================================================================
# calcular_n: combina P e ENEM (opcional)
# ===========================================================================

class TestCalcularN:
    def test_sem_enem_retorna_p(self):
        assert calcular_n(70.0) == pytest.approx(70.0)

    def test_enem_none_retorna_p(self):
        assert calcular_n(70.0, None) == pytest.approx(70.0)

    def test_enem_menor_que_p_retorna_p(self):
        assert calcular_n(70.0, 50.0) == pytest.approx(70.0)

    def test_enem_igual_a_p_retorna_p(self):
        assert calcular_n(70.0, 70.0) == pytest.approx(70.0)

    def test_enem_maior_que_p_aplica_formula(self):
        # N = ((4*60) + (1*80)) / 5 = (240+80)/5 = 64
        assert calcular_n(60.0, 80.0) == pytest.approx(64.0)

    def test_enem_100_p_0(self):
        # N = ((4*0) + (1*100)) / 5 = 20
        assert calcular_n(0.0, 100.0) == pytest.approx(20.0)

    def test_enem_ligeiramente_maior_que_p(self):
        # N = ((4*50) + (1*51)) / 5 = (200+51)/5 = 50.2
        assert calcular_n(50.0, 51.0) == pytest.approx(50.2)


# ===========================================================================
# calcular_nf: NF = ((8 × N) + (2 × R)) / 10
# ===========================================================================

class TestCalcularNF:
    def test_nota_zero_redacao_zero(self):
        assert calcular_nf(0.0, 0.0) == pytest.approx(0.0)

    def test_nota_100_redacao_100(self):
        assert calcular_nf(100.0, 100.0) == pytest.approx(100.0)

    def test_formula_basica(self):
        # NF = ((8*80) + (2*60)) / 10 = (640+120)/10 = 76
        assert calcular_nf(80.0, 60.0) == pytest.approx(76.0)

    def test_apenas_redacao_conta_20_por_cento(self):
        # N=0, R=100 → NF = (0 + 200) / 10 = 20
        assert calcular_nf(0.0, 100.0) == pytest.approx(20.0)

    def test_apenas_prova_conta_80_por_cento(self):
        # N=100, R=0 → NF = (800 + 0) / 10 = 80
        assert calcular_nf(100.0, 0.0) == pytest.approx(80.0)


# ===========================================================================
# calcular_nfc: multiplicadores por pontuação acrescida
# ===========================================================================

class TestCalcularNFC:
    def test_nenhuma_situacao_especial(self):
        assert calcular_nfc(80.0, escola_publica=False, afrodescendente=False) == pytest.approx(80.0)

    def test_so_escola_publica(self):
        assert calcular_nfc(80.0, escola_publica=True, afrodescendente=False) == pytest.approx(88.0)

    def test_so_afrodescendente(self):
        assert calcular_nfc(80.0, escola_publica=False, afrodescendente=True) == pytest.approx(82.4)

    def test_afrodescendente_e_escola_publica(self):
        assert calcular_nfc(80.0, escola_publica=True, afrodescendente=True) == pytest.approx(90.4)

    def test_multiplicador_113_prevalece_sobre_110(self):
        # Quando ambos são True, usa 1.13 (não 1.10)
        resultado = calcular_nfc(100.0, escola_publica=True, afrodescendente=True)
        assert resultado == pytest.approx(113.0)


# ===========================================================================
# calcular_nota_candidato: pipeline completo NPC -> NFC
# ===========================================================================

class TestCalcularNotaCandidato:
    def test_pipeline_sem_enem_sem_bonificacao(self):
        # NPC=30, R=50, sem ENEM, sem bônus
        # P = 50.0, N = 50.0, NF = (400+100)/10 = 50.0, NFC = 50.0
        resultado = calcular_nota_candidato(30, 50.0)
        assert resultado == pytest.approx(50.0)

    def test_pipeline_com_enem_beneficia(self):
        # NPC=30 → P=50.0; ENEM=80 > P → N=((4*50)+(1*80))/5=56; R=50
        # NF=((8*56)+(2*50))/10=(448+100)/10=54.8; NFC=54.8 (sem bônus)
        resultado = calcular_nota_candidato(30, 50.0, enem=80.0)
        assert resultado == pytest.approx(54.8)

    def test_pipeline_com_escola_publica(self):
        # NPC=60 → P=100; N=100; R=100; NF=100; NFC=100*1.10=110
        resultado = calcular_nota_candidato(60, 100.0, escola_publica=True)
        assert resultado == pytest.approx(110.0)

    def test_pipeline_afrodescendente_e_escola_publica(self):
        # NPC=60 → NFC=100*1.13=113
        resultado = calcular_nota_candidato(60, 100.0, escola_publica=True, afrodescendente=True)
        assert resultado == pytest.approx(113.0)

    def test_nota_arredondada_em_duas_casas(self):
        resultado = calcular_nota_candidato(40, 33.33)
        # deve retornar float com no máximo 2 casas decimais de precisão
        assert isinstance(resultado, float)
        assert resultado == round(resultado, 2)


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


