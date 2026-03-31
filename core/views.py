from django.shortcuts import render
from .models import Fatec, CursoFatec


def inicio(request):
    return render(request, 'core/inicio.html')


def calculadora(request):
    return render(request, 'core/calculadora.html')


def dicas(request):
    return render(request, 'core/dicas.html')


def sobre(request):
    return render(request, 'core/sobre.html')


def validacao_dados(request):
    fatecs = Fatec.objects.all().order_by('nome')
    selected_fatec_id = request.GET.get('fatec_id')
    
    selected_fatec = None
    cursos_fatec = []
    
    if selected_fatec_id:
        selected_fatec = Fatec.objects.filter(id=selected_fatec_id).first()
        if selected_fatec:
            cursos_fatec = CursoFatec.objects.filter(fatec=selected_fatec).select_related('curso').prefetch_related('demandas', 'notas_de_corte')

    context = {
        'fatecs': fatecs,
        'selected_fatec': selected_fatec,
        'cursos_fatec': cursos_fatec,
    }
    return render(request, 'core/validacao_dados.html', context)
