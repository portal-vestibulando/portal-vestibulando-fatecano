import pytest
from django.db import IntegrityError

from core.models import CursoFatec, Demanda, Fatec, NotaCorte
from tests.conftest import make_curso, make_curso_fatec, make_demanda, make_fatec


@pytest.mark.django_db
class TestFatecModel:
    def test_str(self):
        fatec = make_fatec()
        assert str(fatec) == "Fatec SP"

    def test_cidade_opcional(self):
        fatec = Fatec.objects.create(nome="Fatec X", codigo_unidade="999")
        assert fatec.cidade is None


@pytest.mark.django_db
class TestCursoFatecModel:
    def test_str(self):
        fatec = make_fatec()
        curso = make_curso()
        cf = make_curso_fatec(fatec, curso)
        assert "ADS" in str(cf)
        assert "Fatec SP" in str(cf)

    def test_unique_together(self):
        fatec = make_fatec()
        curso = make_curso()
        make_curso_fatec(fatec, curso, periodo="Noite")
        with pytest.raises(IntegrityError):
            CursoFatec.objects.create(fatec=fatec, curso=curso, periodo="Noite")


@pytest.mark.django_db
class TestDemandaModel:
    def test_demanda_calculada(self):
        fatec = make_fatec()
        curso = make_curso()
        cf = make_curso_fatec(fatec, curso)
        d = make_demanda(cf, ano=2024, vagas=40, inscritos=120)
        assert d.demanda == pytest.approx(3.0)

    def test_unique_together(self):
        fatec = make_fatec()
        curso = make_curso()
        cf = make_curso_fatec(fatec, curso)
        make_demanda(cf, ano=2024)
        with pytest.raises(IntegrityError):
            Demanda.objects.create(
                curso_fatec=cf, ano=2024, semestre=1,
                vagas=40, inscritos=100, demanda=2.5,
            )


@pytest.mark.django_db
class TestDemandaQuerySet:
    @pytest.fixture(autouse=True)
    def setup(self):
        fatec = make_fatec()
        curso = make_curso()
        self.cf = make_curso_fatec(fatec, curso)
        make_demanda(self.cf, ano=2024, semestre=1, vagas=40, inscritos=80)
        make_demanda(self.cf, ano=2024, semestre=2, vagas=40, inscritos=120)
        make_demanda(self.cf, ano=2025, semestre=1, vagas=40, inscritos=160)

    def test_stats_por_ano_agrega_semestres(self):
        stats = {s["ano"]: s for s in Demanda.objects.stats_por_ano()}
        assert stats[2024]["total_vagas"] == 80
        assert stats[2024]["total_inscritos"] == 200

    def test_stats_ultimo_semestre_retorna_periodo_mais_recente(self):
        ultimo = Demanda.objects.stats_ultimo_semestre()
        assert ultimo["ano"] == 2025
        assert ultimo["semestre"] == 1
        assert ultimo["total_vagas"] == 40
        assert ultimo["total_inscritos"] == 160

    def test_stats_ultimo_semestre_vazio(self):
        Demanda.objects.all().delete()
        assert Demanda.objects.stats_ultimo_semestre() is None


@pytest.mark.django_db
class TestNotaCorteModel:
    @pytest.fixture(autouse=True)
    def setup(self):
        fatec = make_fatec()
        curso = make_curso()
        self.cf = make_curso_fatec(fatec, curso)

    def test_str(self):
        nota = NotaCorte.objects.create(
            curso_fatec=self.cf, ano=2024, semestre=1, posicao=1, nota=750.0,
        )
        assert "750" in str(nota)

    def test_defaults(self):
        nota = NotaCorte.objects.create(
            curso_fatec=self.cf, ano=2024, semestre=1, posicao=1, nota=700.0,
        )
        assert nota.afro is False
        assert nota.escola_publica is False
        assert nota.situacao == "Classificado"
