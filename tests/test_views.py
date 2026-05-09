import json

import pytest
from django.urls import reverse
from core.models import Curso, CursoFatec, Fatec, NotaCorte
from tests.conftest import make_curso, make_curso_fatec, make_demanda, make_fatec

@pytest.mark.django_db
class TestViews:
    def setup_method(self):
        # Setup de dados básicos para os testes
        self.fatec1 = Fatec.objects.create(nome="Fatec São Paulo", codigo_unidade="001", cidade="São Paulo")
        self.fatec2 = Fatec.objects.create(nome="Fatec Zona Sul", codigo_unidade="071", cidade="São Paulo")
        
        self.curso = Curso.objects.create(nome="Análise e Desenvolvimento de Sistemas")
        
        self.curso_fatec = CursoFatec.objects.create(
            fatec=self.fatec1,
            curso=self.curso,
            periodo="Noite",
            codigo_curso="123",
            ativo=True
        )

    def test_index_redirect(self, client):
        """Testa se a raiz redireciona para a tela inicial."""
        response = client.get("/")
        assert response.status_code == 302
        assert response.url == reverse("inicio")

    def test_dashboard_view_status_code(self, client):
        """Testa se a tela de dashboard abre corretamente."""
        url = reverse("dashboard")
        response = client.get(url)
        assert response.status_code == 200
        assert "Dashboard" in response.content.decode("utf-8")
        # Deve listar as Fatecs no select
        assert self.fatec1.nome in response.content.decode("utf-8")
        assert self.fatec2.nome in response.content.decode("utf-8")

    def test_dashboard_view_with_selected_fatec(self, client):
        """Testa se a tela exibe os dados de uma Fatec selecionada."""
        url = reverse("dashboard")
        response = client.get(url, {"fatec_id": str(self.fatec1.id)})

        assert response.status_code == 200
        content = response.content.decode("utf-8")
        assert f"Informações da Unidade: {self.fatec1.nome}" in content
        assert self.curso.nome in content
        assert "Cód: 123" in content

    def test_dashboard_view_invalid_fatec_id(self, client):
        """Testa se a view lida bem com um ID de Fatec inexistente."""
        url = reverse("dashboard")
        response = client.get(url, {"fatec_id": 9999})
        
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        # Não deve mostrar detalhes de unidade
        assert "Informações da Unidade:" not in content
        # Mas deve continuar mostrando o formulário de seleção
        assert "Selecione a Fatec:" in content


@pytest.mark.django_db
class TestDashboardContext:
    """Testa dados de contexto e lógica de filtragem da view dashboard."""

    @pytest.fixture(autouse=True)
    def setup(self, client):
        self.client = client
        self.url = reverse("dashboard")
        self.fatec = make_fatec("Fatec Campinas", "Campinas", "010")
        self.curso = make_curso("Gestão")
        self.cf = make_curso_fatec(self.fatec, self.curso)
        make_demanda(self.cf, ano=2023, vagas=40, inscritos=80)
        make_demanda(self.cf, ano=2024, vagas=40, inscritos=120)
        make_demanda(self.cf, ano=2025, vagas=40, inscritos=160)

    def test_lista_fatecs_no_contexto(self):
        resp = self.client.get(self.url)
        nomes = [f.nome for f in resp.context["fatecs"]]
        assert "Fatec Campinas" in nomes

    def test_sem_selecao_retorna_todos_os_anos(self):
        resp = self.client.get(self.url)
        anos = [d["ano"] for d in resp.context["demanda_por_ano"]]
        assert 2023 in anos
        assert 2024 in anos
        assert 2025 in anos

    def test_sem_selecao_soma_correta(self):
        resp = self.client.get(self.url)
        dados = {d["ano"]: d for d in resp.context["demanda_por_ano"]}
        assert dados[2024]["total_vagas"] == 40
        assert dados[2024]["total_inscritos"] == 120
        assert dados[2024]["media_demanda"] == pytest.approx(3.0)

    def test_sem_selecao_selected_fatec_none(self):
        resp = self.client.get(self.url)
        assert resp.context["selected_fatec"] is None

    def test_demanda_por_ano_ordenada_crescente(self):
        resp = self.client.get(self.url)
        anos = [d["ano"] for d in resp.context["demanda_por_ano"]]
        assert anos == sorted(anos)

    def test_ultimo_periodo_no_contexto(self):
        resp = self.client.get(self.url)
        ultimo = resp.context["ultimo_periodo"]
        assert ultimo is not None
        assert ultimo["ano"] == 2025
        assert ultimo["total_vagas"] == 40
        assert ultimo["total_inscritos"] == 160

    def test_com_selecao_filtra_por_fatec(self):
        fatec2 = make_fatec("Fatec Sorocaba", "Sorocaba", "020")
        cf2 = make_curso_fatec(fatec2, make_curso("SI"))
        make_demanda(cf2, ano=2024, vagas=30, inscritos=30)

        resp = self.client.get(self.url, {"fatec_id": self.fatec.id})
        dados = {d["ano"]: d for d in resp.context["demanda_por_ano"]}
        assert dados[2024]["total_vagas"] == 40
        assert dados[2024]["total_inscritos"] == 120

    def test_com_selecao_retorna_selected_fatec(self):
        resp = self.client.get(self.url, {"fatec_id": self.fatec.id})
        assert resp.context["selected_fatec"] == self.fatec

    def test_com_selecao_retorna_cursos_fatec(self):
        resp = self.client.get(self.url, {"fatec_id": self.fatec.id})
        assert self.cf in resp.context["cursos_fatec"]

    def test_fatec_id_invalido_nao_quebra(self):
        resp = self.client.get(self.url, {"fatec_id": 99999})
        assert resp.status_code == 200
        assert resp.context["selected_fatec"] is None

    def test_html_contem_canvas_graficos(self):
        resp = self.client.get(self.url)
        content = resp.content.decode()
        assert 'id="chartVagasInscritos"' in content
        assert 'id="chartDemanda"' in content

    def test_html_sem_dados_nao_renderiza_canvas(self):
        fatec_vazia = make_fatec("Fatec Vazia", "SP", "099")
        resp = self.client.get(self.url, {"fatec_id": fatec_vazia.id})
        assert 'id="chartVagasInscritos"' not in resp.content.decode()


# ---------------------------------------------------------------------------
# api_cursos_por_fatec / api_periodos_por_curso
# ---------------------------------------------------------------------------

def _cria_nota_corte(curso_fatec, nota=60.0, posicao=1):
    return NotaCorte.objects.create(
        curso_fatec=curso_fatec, ano=2026, semestre=1,
        posicao=posicao, situacao="Classificado", nota=nota,
    )


@pytest.mark.django_db
class TestApiCursosPorFatec:
    @pytest.fixture(autouse=True)
    def setup(self, client):
        self.client = client
        self.fatec = Fatec.objects.create(nome="Fatec SP", codigo_unidade="001", cidade="SP")
        self.curso_a = Curso.objects.create(nome="ADS")
        self.curso_b = Curso.objects.create(nome="GTI")
        cf_a = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso_a, periodo="Noite", ativo=True)
        cf_b = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso_b, periodo="Manhã", ativo=True)
        CursoFatec.objects.create(fatec=self.fatec, curso=self.curso_b, periodo="Noite", ativo=False)
        # Apenas cf_a e cf_b têm dados históricos
        _cria_nota_corte(cf_a)
        _cria_nota_corte(cf_b)

    def test_sem_fatec_id_retorna_400(self):
        resp = self.client.get(reverse("api_cursos_por_fatec"))
        assert resp.status_code == 400

    def test_retorna_apenas_cursos_com_dados(self):
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": self.fatec.id})
        assert resp.status_code == 200
        nomes = [c["curso__nome"] for c in resp.json()["cursos"]]
        assert "ADS" in nomes
        assert "GTI" in nomes

    def test_nao_retorna_cursos_sem_dados_historicos(self):
        curso_sem_dados = Curso.objects.create(nome="SEM DADOS")
        CursoFatec.objects.create(fatec=self.fatec, curso=curso_sem_dados, periodo="Noite", ativo=True)
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": self.fatec.id})
        nomes = [c["curso__nome"] for c in resp.json()["cursos"]]
        assert "SEM DADOS" not in nomes

    def test_nao_retorna_cursos_inativos(self):
        fatec2 = Fatec.objects.create(nome="Fatec Z", codigo_unidade="099", cidade="SP")
        curso_inativo = Curso.objects.create(nome="Inativo")
        CursoFatec.objects.create(fatec=fatec2, curso=curso_inativo, periodo="Noite", ativo=False)
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": fatec2.id})
        assert resp.json()["cursos"] == []

    def test_fatec_inexistente_retorna_lista_vazia(self):
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": 9999})
        assert resp.status_code == 200
        assert resp.json()["cursos"] == []

    def test_cursos_ordenados_por_nome(self):
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": self.fatec.id})
        nomes = [c["curso__nome"] for c in resp.json()["cursos"]]
        assert nomes == sorted(nomes)

    def test_sem_duplicatas_mesmo_curso_varios_periodos(self):
        curso_c = Curso.objects.create(nome="SI")
        cf_manha = CursoFatec.objects.create(fatec=self.fatec, curso=curso_c, periodo="Manhã", ativo=True)
        cf_noite = CursoFatec.objects.create(fatec=self.fatec, curso=curso_c, periodo="Noite", ativo=True)
        _cria_nota_corte(cf_manha, posicao=1)
        _cria_nota_corte(cf_noite, posicao=1)
        resp = self.client.get(reverse("api_cursos_por_fatec"), {"fatec_id": self.fatec.id})
        nomes = [c["curso__nome"] for c in resp.json()["cursos"]]
        assert nomes.count("SI") == 1


@pytest.mark.django_db
class TestApiPeriodosPorCurso:
    @pytest.fixture(autouse=True)
    def setup(self, client):
        self.client = client
        self.fatec = Fatec.objects.create(nome="Fatec SP", codigo_unidade="001", cidade="SP")
        self.curso = Curso.objects.create(nome="ADS")
        cf_manha = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso, periodo="Manhã", ativo=True)
        cf_noite = CursoFatec.objects.create(fatec=self.fatec, curso=self.curso, periodo="Noite", ativo=True)
        # Apenas os dois têm dados
        _cria_nota_corte(cf_manha, posicao=1)
        _cria_nota_corte(cf_noite, posicao=1)

    def test_sem_parametros_retorna_400(self):
        resp = self.client.get(reverse("api_periodos_por_curso"))
        assert resp.status_code == 400

    def test_retorna_periodos_corretos(self):
        resp = self.client.get(reverse("api_periodos_por_curso"), {
            "fatec_id": self.fatec.id, "curso_id": self.curso.id
        })
        assert resp.status_code == 200
        assert set(resp.json()["periodos"]) == {"Manhã", "Noite"}

    def test_periodos_ordenados(self):
        resp = self.client.get(reverse("api_periodos_por_curso"), {
            "fatec_id": self.fatec.id, "curso_id": self.curso.id
        })
        periodos = resp.json()["periodos"]
        assert periodos == sorted(periodos)

    def test_periodo_sem_dados_historicos_nao_aparece(self):
        # CursoFatec Tarde existe mas sem NotaCorte
        CursoFatec.objects.create(fatec=self.fatec, curso=self.curso, periodo="Tarde", ativo=True)
        resp = self.client.get(reverse("api_periodos_por_curso"), {
            "fatec_id": self.fatec.id, "curso_id": self.curso.id
        })
        assert "Tarde" not in resp.json()["periodos"]

    def test_combinacao_inexistente_retorna_lista_vazia(self):
        outro_curso = Curso.objects.create(nome="GTI")
        resp = self.client.get(reverse("api_periodos_por_curso"), {
            "fatec_id": self.fatec.id, "curso_id": outro_curso.id
        })
        assert resp.json()["periodos"] == []


# ---------------------------------------------------------------------------
# rate limiting
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestRateLimit:
    def test_api_calculadora_bloqueia_apos_limite(self, client):
        url = reverse("api_calculadora")
        payload = json.dumps({"fatec": "x", "curso": "y", "turno": "z", "nota": 70})
        for _ in range(30):
            client.post(url, data=payload, content_type="application/json")
        resp = client.post(url, data=payload, content_type="application/json")
        assert resp.status_code == 403

    def test_api_cursos_bloqueia_apos_limite(self, client):
        url = reverse("api_cursos_por_fatec")
        for _ in range(60):
            client.get(url, {"fatec_id": 1})
        resp = client.get(url, {"fatec_id": 1})
        assert resp.status_code == 403

    def test_api_periodos_bloqueia_apos_limite(self, client):
        url = reverse("api_periodos_por_curso")
        for _ in range(60):
            client.get(url, {"fatec_id": 1, "curso_id": 1})
        resp = client.get(url, {"fatec_id": 1, "curso_id": 1})
        assert resp.status_code == 403


# ---------------------------------------------------------------------------
# admin
# ---------------------------------------------------------------------------

class TestAdminSeguranca:
    def _reload_urls(self):
        import importlib
        import config.urls
        from django.urls import clear_url_caches
        importlib.reload(config.urls)
        clear_url_caches()

    def test_admin_inacessivel_em_producao(self, client, settings):
        settings.DEBUG = False
        self._reload_urls()
        resp = client.get("/admin/", follow=False)
        assert resp.status_code == 404

    def test_admin_acessivel_em_desenvolvimento(self, client, settings):
        settings.DEBUG = True
        self._reload_urls()
        resp = client.get("/admin/", follow=False)
        assert resp.status_code in (200, 302)


# ---------------------------------------------------------------------------
# api_calculadora
# ---------------------------------------------------------------------------

def _post(client, payload, *, csrf_client=False):
    url = reverse("api_calculadora")
    return client.post(
        url,
        data=json.dumps(payload),
        content_type="application/json",
    )


@pytest.mark.django_db
class TestApiCalculadora:
    @pytest.fixture(autouse=True)
    def setup(self, client):
        self.client = client
        self.fatec = Fatec.objects.create(nome="Fatec São Paulo", codigo_unidade="001", cidade="São Paulo")
        self.curso = Curso.objects.create(nome="Análise e Desenvolvimento de Sistemas")
        self.cf = CursoFatec.objects.create(
            fatec=self.fatec, curso=self.curso, periodo="Noite", codigo_curso="001", ativo=True
        )

    def _cria_nota(self, situacao, nota, posicao):
        NotaCorte.objects.create(
            curso_fatec=self.cf, ano=2026, semestre=1,
            posicao=posicao, situacao=situacao, nota=nota,
        )

    # --- método HTTP ---

    def test_get_nao_permitido(self):
        resp = self.client.get(reverse("api_calculadora"))
        assert resp.status_code == 405

    # --- validação de campos ---

    def test_campo_fatec_vazio_nao_da_erro_400(self):
        resp = _post(self.client, {"nota": 70, "fatec": "", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code != 400

    def test_campo_curso_ausente_nao_da_erro_400(self):
        resp = _post(self.client, {"nota": 70, "fatec": "São Paulo", "turno": "Noite"})
        assert resp.status_code != 400

    def test_nota_texto_retorna_400(self):
        resp = _post(self.client, {"nota": "abc", "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code == 400
        assert "Nota inválida" in resp.json()["erro"]

    def test_nota_negativa_retorna_erro(self):
        resp = _post(self.client, {"nota": -1, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code in (400, 404)
        assert "erro" in resp.json()

    def test_nota_acima_113_retorna_erro(self):
        resp = _post(self.client, {"nota": 114, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code in (400, 404)
        assert "erro" in resp.json()

    def test_nota_zero_valida(self):
        self._cria_nota("Classificado", 60.0, 1)
        resp = _post(self.client, {"nota": 0, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        data = resp.json()
        assert "erro" not in data
        assert data["status_texto"] == "REPROVADO"

    def test_nota_100_valida(self):
        self._cria_nota("Classificado", 60.0, 1)
        resp = _post(self.client, {"nota": 100, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        data = resp.json()
        assert "erro" not in data
        assert data["status_texto"] == "APROVADO"

    # --- resultados esperados ---

    def test_aprovado_retorna_200_com_dados(self):
        self._cria_nota("Classificado", 60.0, 1)
        resp = _post(self.client, {"nota": 75, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status_texto"] == "APROVADO"
        assert data["classe_cor"] == "aprovado"
        assert data["nota_corte_exibicao"] == 60.0

    def test_suplente_retorna_200_com_dados(self):
        self._cria_nota("Classificado", 65.0, 1)
        self._cria_nota("Suplente", 55.0, 2)
        resp = _post(self.client, {"nota": 60, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status_texto"] == "SUPLENTE"
        assert data["classe_cor"] == "suplente"

    def test_reprovado_retorna_200_com_dados(self):
        self._cria_nota("Classificado", 65.0, 1)
        resp = _post(self.client, {"nota": 40, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status_texto"] == "REPROVADO"
        assert data["classe_cor"] == "reprovado"

    def test_curso_nao_encontrado_retorna_404(self):
        resp = _post(self.client, {"nota": 70, "fatec": "São Paulo", "curso": "Curso Inexistente", "turno": "Noite"})
        assert resp.status_code == 404
        assert "erro" in resp.json()

    def test_sem_historico_retorna_404(self):
        resp = _post(self.client, {"nota": 70, "fatec": "São Paulo", "curso": "Análise", "turno": "Noite"})
        assert resp.status_code == 404
        assert "erro" in resp.json()

    def test_body_json_invalido_retorna_400(self):
        resp = self.client.post(
            reverse("api_calculadora"),
            data="isso não é json{{{",
            content_type="application/json",
        )
        assert resp.status_code == 400
