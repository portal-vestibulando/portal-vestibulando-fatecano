import pytest
from django.core.cache import cache

from core.models import Curso, CursoFatec, Demanda, Fatec


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()
    yield
    cache.clear()


def make_fatec(nome="Fatec SP", cidade="São Paulo", codigo="001"):
    return Fatec.objects.create(nome=nome, cidade=cidade, codigo_unidade=codigo)


def make_curso(nome="ADS"):
    return Curso.objects.create(nome=nome)


def make_curso_fatec(fatec, curso, periodo="Noite"):
    return CursoFatec.objects.create(fatec=fatec, curso=curso, periodo=periodo)


def make_demanda(curso_fatec, ano, semestre=1, vagas=40, inscritos=120):
    return Demanda.objects.create(
        curso_fatec=curso_fatec,
        ano=ano,
        semestre=semestre,
        vagas=vagas,
        inscritos=inscritos,
        demanda=inscritos / vagas,
    )
