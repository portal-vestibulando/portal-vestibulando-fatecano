from django.contrib import admin
from .models import Fatec, Curso, CursoAlias, CursoFatec, Demanda, NotaCorte


@admin.register(Fatec)
class FatecAdmin(admin.ModelAdmin):
    list_display = ("nome", "codigo_unidade", "cidade")
    search_fields = ("nome", "cidade")


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("nome",)
    search_fields = ("nome",)


@admin.register(CursoAlias)
class CursoAliasAdmin(admin.ModelAdmin):
    list_display = ("nome_original", "curso")
    search_fields = ("nome_original", "curso__nome")


@admin.register(CursoFatec)
class CursoFatecAdmin(admin.ModelAdmin):
    list_display = ("curso", "fatec", "periodo", "codigo_curso", "ativo")
    list_filter = ("periodo", "ativo", "fatec")
    search_fields = ("curso__nome", "fatec__nome", "codigo_curso")


@admin.register(Demanda)
class DemandaAdmin(admin.ModelAdmin):
    list_display = (
        "get_fatec",
        "get_curso",
        "get_periodo",
        "ano",
        "semestre",
        "vagas",
        "inscritos",
        "demanda",
    )
    list_filter = ("ano", "semestre", "curso_fatec__periodo", "curso_fatec__fatec")
    search_fields = ("curso_fatec__fatec__nome", "curso_fatec__curso__nome")

    @admin.display(description="Fatec", ordering="curso_fatec__fatec__nome")
    def get_fatec(self, obj):
        return obj.curso_fatec.fatec.nome

    @admin.display(description="Curso", ordering="curso_fatec__curso__nome")
    def get_curso(self, obj):
        return obj.curso_fatec.curso.nome

    @admin.display(description="Período", ordering="curso_fatec__periodo")
    def get_periodo(self, obj):
        return obj.curso_fatec.periodo


@admin.register(NotaCorte)
class NotaCorteAdmin(admin.ModelAdmin):
    list_display = (
        "get_fatec",
        "get_curso",
        "get_periodo",
        "ano",
        "semestre",
        "posicao",
        "nota",
        "afro",
        "escola_publica",
    )
    list_filter = ("ano", "semestre", "curso_fatec__periodo", "curso_fatec__fatec")
    search_fields = ("curso_fatec__fatec__nome", "curso_fatec__curso__nome")

    @admin.display(description="Fatec", ordering="curso_fatec__fatec__nome")
    def get_fatec(self, obj):
        return obj.curso_fatec.fatec.nome

    @admin.display(description="Curso", ordering="curso_fatec__curso__nome")
    def get_curso(self, obj):
        return obj.curso_fatec.curso.nome

    @admin.display(description="Período", ordering="curso_fatec__periodo")
    def get_periodo(self, obj):
        return obj.curso_fatec.periodo