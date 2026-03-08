from django.contrib import admin
from .models import Fatec, Curso, Demanda, NotaCorte


@admin.register(Fatec)
class FatecAdmin(admin.ModelAdmin):
    list_display = ("nome",)
    search_fields = ("nome",)


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("nome",)
    search_fields = ("nome",)


@admin.register(Demanda)
class DemandaAdmin(admin.ModelAdmin):
    list_display = (
        "fatec",
        "curso",
        "ano",
        "semestre",
        "periodo",
        "vagas",
        "inscritos",
        "demanda",
    )
    list_filter = ("ano", "semestre", "periodo", "fatec")
    search_fields = ("fatec__nome", "curso__nome")


@admin.register(NotaCorte)
class NotaCorteAdmin(admin.ModelAdmin):
    list_display = ("fatec", "curso", "ano", "semestre", "periodo", "nota", "posicao")
    list_filter = ("ano", "semestre", "periodo", "fatec")
    search_fields = ("fatec__nome", "curso__nome")
