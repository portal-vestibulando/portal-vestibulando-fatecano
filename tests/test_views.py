import pytest
from django.urls import reverse
from core.models import Fatec, Curso, CursoFatec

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
        """Testa se a raiz redireciona para a tela de validação."""
        response = client.get("/")
        assert response.status_code == 302
        assert response.url == reverse("validacao_dados")

    def test_validacao_view_status_code(self, client):
        """Testa se a tela de validação abre corretamente."""
        url = reverse("validacao_dados")
        response = client.get(url)
        assert response.status_code == 200
        assert "Validação de Dados por Unidade" in response.content.decode("utf-8")
        # Deve listar as Fatecs no select
        assert self.fatec1.nome in response.content.decode("utf-8")
        assert self.fatec2.nome in response.content.decode("utf-8")

    def test_validacao_view_with_selected_fatec(self, client):
        """Testa se a tela exibe os dados de uma Fatec selecionada."""
        url = reverse("validacao_dados")
        response = client.get(url, {"fatec_id": str(self.fatec1.id)})
        
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        assert f"Informações da Unidade: {self.fatec1.nome}" in content
        assert self.curso.nome in content
        assert "Código do Curso:</strong> 123" in content

    def test_validacao_view_invalid_fatec_id(self, client):
        """Testa se a view lida bem com um ID de Fatec inexistente."""
        url = reverse("validacao_dados")
        response = client.get(url, {"fatec_id": 9999})
        
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        # Não deve mostrar detalhes de unidade
        assert "Informações da Unidade:" not in content
        # Mas deve continuar mostrando o formulário de seleção
        assert "Selecione a Fatec:" in content
