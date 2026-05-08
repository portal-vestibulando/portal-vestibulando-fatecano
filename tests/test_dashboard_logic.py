import pytest
from django.urls import reverse
from core.models import Fatec, Curso, CursoFatec, Demanda, NotaCorte

@pytest.mark.django_db
class TestDashboardLogic:
    @pytest.fixture
    def setup_data(self):
        f1 = Fatec.objects.create(nome="Fatec Alpha", codigo_unidade="001")
        c1 = Curso.objects.create(nome="ADS")
        c2 = Curso.objects.create(nome="SI")
        
        cf1 = CursoFatec.objects.create(fatec=f1, curso=c1, periodo="Noite", codigo_curso="123")
        cf2 = CursoFatec.objects.create(fatec=f1, curso=c2, periodo="Manhã", codigo_curso=None) # Sem código
        
        Demanda.objects.create(curso_fatec=cf1, ano=2024, semestre=1, vagas=40, inscritos=120, demanda=3.0)
        Demanda.objects.create(curso_fatec=cf2, ano=2024, semestre=1, vagas=40, inscritos=80, demanda=2.0)
        
        NotaCorte.objects.create(curso_fatec=cf1, ano=2024, semestre=1, posicao=1, nota=75.5)
        
        return f1, cf1, cf2

    def test_manager_stats_por_ano(self, setup_data):
        """Testa se o Manager calcula a média e soma correta por ano."""
        f1, cf1, cf2 = setup_data
        stats = Demanda.objects.filter(curso_fatec__fatec=f1).stats_por_ano()
        
        assert stats[0]['total_vagas'] == 80
        assert stats[0]['total_inscritos'] == 200
        assert stats[0]['media_demanda'] == 2.5

    def test_view_filtro_curso_especifico(self, client, setup_data):
        """Testa se a View isola os dados de um curso específico dentro da Fatec."""
        f1, cf1, cf2 = setup_data
        url = reverse('dashboard')
        
        response = client.get(url, {'fatec_id': f1.id, 'curso_fatec_id': cf1.id})
        
        assert response.status_code == 200
        demanda_data = response.context['demanda_por_ano']
        
        assert len(demanda_data) == 1
        assert demanda_data[0]['total_vagas'] == 40
        assert demanda_data[0]['total_inscritos'] == 120

    def test_curso_sem_codigo_e_sem_nota(self, client, setup_data):
        """Testa se a View identifica corretamente cursos sem código ou sem nota."""
        f1, cf1, cf2 = setup_data
        url = reverse('dashboard')
        
        response = client.get(url, {'fatec_id': f1.id})
        cursos_fatec = response.context['cursos_fatec']
        
        curso_si = next(c for c in cursos_fatec if c.id == cf2.id)
        
        assert curso_si.codigo_curso is None
        assert curso_si.notas_de_corte.count() == 0

    def test_ranking_global_sem_filtros(self, client, setup_data):
        """Testa se o ranking global é carregado quando nenhuma Fatec é selecionada."""
        setup_data
        url = reverse('dashboard')
        response = client.get(url)

        assert 'top_cursos' in response.context
        assert len(response.context['top_cursos']) > 0
        assert response.context['top_cursos'][0].demanda == 3.0 # ADS da Fatec Alpha

    def test_periodo_notas_consistente_com_periodo_demanda(self, client):
        """periodo_notas deve usar o mesmo semestre de referência que top_cursos/top_fatecs."""
        f = Fatec.objects.create(nome="Fatec Beta", codigo_unidade="099")
        c = Curso.objects.create(nome="GTI")
        cf = CursoFatec.objects.create(fatec=f, curso=c, periodo="Noite", codigo_curso="999")

        # Demanda mais recente: 2026/1
        Demanda.objects.create(curso_fatec=cf, ano=2026, semestre=1, vagas=40, inscritos=120, demanda=3.0)
        # NotaCorte mais recente: 2025/1 (período mais antigo — simula dessincronização)
        NotaCorte.objects.create(curso_fatec=cf, ano=2025, semestre=1, posicao=1, nota=70.0, situacao="Classificado")

        response = client.get(reverse('dashboard'))
        assert response.status_code == 200
        # periodo_notas deve bater com o período de Demanda, não com o de NotaCorte
        assert response.context['periodo_notas'] == "2026/1"
