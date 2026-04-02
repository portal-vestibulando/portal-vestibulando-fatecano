import pytest
from django.urls import reverse
from core.models import Fatec, Curso, CursoFatec, Demanda

@pytest.mark.django_db
class TestDashboardFilters:
    @pytest.fixture
    def setup_data(self):
        f1 = Fatec.objects.create(nome="Fatec Alpha", codigo_unidade="001")
        c1 = Curso.objects.create(nome="Curso A")
        cf1 = CursoFatec.objects.create(fatec=f1, curso=c1, periodo="Noite")
        Demanda.objects.create(curso_fatec=cf1, ano=2024, semestre=1, vagas=40, inscritos=100, demanda=2.5)
        
        f2 = Fatec.objects.create(nome="Fatec Beta", codigo_unidade="002")
        c2 = Curso.objects.create(nome="Curso B")
        cf2 = CursoFatec.objects.create(fatec=f2, curso=c2, periodo="Manhã")
        Demanda.objects.create(curso_fatec=cf2, ano=2024, semestre=1, vagas=30, inscritos=60, demanda=2.0)
        
        return f1, f2, cf1, cf2

    def test_filter_by_fatec_isolates_data(self, client, setup_data):
        f1, f2, cf1, cf2 = setup_data
        url = reverse('dashboard')
        
        response = client.get(url, {'fatec_id': f1.id})
        
        assert response.status_code == 200
        demanda_data = response.context['demanda_por_ano']
        
        assert len(demanda_data) == 1
        assert demanda_data[0]['total_vagas'] == 40
        assert demanda_data[0]['total_inscritos'] == 100

    def test_filter_by_course_isolates_data(self, client, setup_data):
        f1, f2, cf1, cf2 = setup_data
        url = reverse('dashboard')
        
        response = client.get(url, {'fatec_id': f1.id, 'curso_fatec_id': cf1.id})
        
        assert response.status_code == 200
        demanda_data = response.context['demanda_por_ano']
        
        assert demanda_data[0]['total_vagas'] == 40
        
        response = client.get(url, {'fatec_id': f1.id, 'curso_fatec_id': cf2.id})
        demanda_data = response.context['demanda_por_ano']
        
        assert len(demanda_data) == 0
