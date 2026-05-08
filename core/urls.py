from django.urls import path

from . import views

urlpatterns = [
    path("inicio/", views.inicio, name="inicio"),
    path("calculadora/", views.calculadora, name="calculadora"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dicas/", views.dicas, name="dicas"),
    path("sobre/", views.sobre, name="sobre"),
    path("api/calculadora/", views.api_calculadora, name="api_calculadora"),
    path("api/cursos/", views.api_cursos_por_fatec, name="api_cursos_por_fatec"),
    path("api/periodos/", views.api_periodos_por_curso, name="api_periodos_por_curso"),
]
