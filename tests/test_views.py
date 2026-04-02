import pytest
from django.urls import reverse
from core.models import Curso, CursoFatec, Fatec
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
        assert "Código:</strong> 123" in content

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
