import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from .calculadora import simular_aprovacao
from .models import Fatec, CursoFatec, Demanda, NotaCorte


def inicio(request):
    ultima_demanda = Demanda.objects.order_by('-ano', '-semestre').first()
    stats = {
        'total_fatecs': Fatec.objects.count(),
        'total_cursos': CursoFatec.objects.filter(ativo=True).values('curso').distinct().count(),
        'total_ofertas': CursoFatec.objects.filter(ativo=True).count(),
        'ultimo_periodo': f"{ultima_demanda.ano}.{ultima_demanda.semestre}" if ultima_demanda else '—',
    }
    return render(request, 'core/inicio.html', {'stats': stats})


@ensure_csrf_cookie
def calculadora(request):
    fatecs = Fatec.objects.all().order_by('nome')
    return render(request, 'core/calculadora.html', {'fatecs': fatecs})


@ratelimit(key="ip", rate="60/m", block=True)
def api_cursos_por_fatec(request):
    fatec_id = request.GET.get('fatec_id')
    if not fatec_id:
        return JsonResponse({'erro': 'fatec_id obrigatório.'}, status=400)
    # Apenas cursos que tenham ao menos um período com dados de NotaCorte
    cursos = (
        CursoFatec.objects
        .filter(fatec_id=fatec_id, ativo=True, notas_de_corte__isnull=False)
        .select_related('curso')
        .values('curso__id', 'curso__nome')
        .distinct()
        .order_by('curso__nome')
    )
    return JsonResponse({'cursos': list(cursos)})


@ratelimit(key="ip", rate="60/m", block=True)
def api_periodos_por_curso(request):
    fatec_id = request.GET.get('fatec_id')
    curso_id = request.GET.get('curso_id')
    if not fatec_id or not curso_id:
        return JsonResponse({'erro': 'fatec_id e curso_id são obrigatórios.'}, status=400)
    # Apenas períodos que tenham dados de NotaCorte
    periodos = (
        CursoFatec.objects
        .filter(fatec_id=fatec_id, curso_id=curso_id, ativo=True, notas_de_corte__isnull=False)
        .values_list('periodo', flat=True)
        .distinct()
        .order_by('periodo')
    )
    return JsonResponse({'periodos': list(periodos)})


@ratelimit(key="ip", rate="30/m", block=True)
@require_POST
def api_calculadora(request):
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"erro": "Requisição inválida."}, status=400)

    fatec = (body.get("fatec") or "").strip()
    curso = (body.get("curso") or "").strip()
    turno = (body.get("turno") or "").strip()
    nota_raw = body.get("nota")

    # Tratamento caso o frontend envie os placeholders literais
    if fatec.startswith("—") or fatec.startswith("--"):
        fatec = ""
    if curso.startswith("—") or curso.startswith("--"):
        curso = ""
    if turno.startswith("—") or turno.startswith("--"):
        turno = ""

    try:
        nota = float(nota_raw)
    except (TypeError, ValueError):
        return JsonResponse({"erro": "Nota inválida. Informe um número entre 0 e 100."}, status=400)

    resultado = simular_aprovacao(fatec, curso, turno, nota)

    if "erro" in resultado:
        return JsonResponse(resultado, status=404)

    return JsonResponse(resultado)


def dicas(request):
    return render(request, 'core/dicas.html')


def sobre(request):
    return render(request, 'core/sobre.html')


def dashboard(request):
    selected_fatec_id = request.GET.get('fatec_id')
    selected_curso_fatec_id = request.GET.get('curso_fatec_id')

    fatecs = Fatec.objects.all().order_by('nome')
    selected_fatec = Fatec.objects.filter(id=selected_fatec_id).first() if selected_fatec_id else None
    
    cursos_da_fatec = []
    selected_curso_fatec = None
    display_cursos = []

    if selected_fatec:
        cursos_da_fatec = CursoFatec.objects.filter(fatec=selected_fatec).select_related('curso').order_by('curso__nome', 'periodo')
        if selected_curso_fatec_id:
            selected_curso_fatec = cursos_da_fatec.filter(id=selected_curso_fatec_id).first()
            if not selected_curso_fatec:
                display_cursos = CursoFatec.objects.none()
            else:
                display_cursos = [selected_curso_fatec]
        else:
            display_cursos = cursos_da_fatec.prefetch_related('demandas', 'notas_de_corte')

    top_cursos, top_fatecs = [], []
    ultima_demanda = Demanda.objects.order_by('-ano', '-semestre').first()
    if not selected_fatec and ultima_demanda:
        top_cursos = Demanda.objects.top_cursos(ultima_demanda.ano, ultima_demanda.semestre)
        top_fatecs = Demanda.objects.top_fatecs(ultima_demanda.ano, ultima_demanda.semestre)

    qs_demanda = Demanda.objects.all()
    if selected_fatec:
        if selected_curso_fatec:
            qs_demanda = qs_demanda.filter(curso_fatec=selected_curso_fatec)
        elif selected_curso_fatec_id:
            qs_demanda = qs_demanda.none()
        else:
            qs_demanda = qs_demanda.filter(curso_fatec__fatec=selected_fatec)
    
    demanda_por_ano = list(qs_demanda.stats_por_ano())
    ultimo_periodo = qs_demanda.stats_ultimo_semestre()

    notas_comparacao = []
    periodo_notas = None
    if ultima_demanda:
        periodo_notas = f"{ultima_demanda.ano}/{ultima_demanda.semestre}"
        notas_comparacao = list(NotaCorte.objects.comparacao_atual(
            ultima_demanda.ano, ultima_demanda.semestre, selected_fatec
        ))

    context = {
        'fatecs': fatecs,
        'cursos_da_fatec': cursos_da_fatec,
        'selected_fatec': selected_fatec,
        'selected_curso_fatec': selected_curso_fatec,
        'cursos_fatec': display_cursos,
        'top_cursos': top_cursos,
        'top_fatecs': top_fatecs,
        'demanda_por_ano': demanda_por_ano,
        'ultimo_periodo': ultimo_periodo,
        'notas_comparacao': notas_comparacao,
        'periodo_notas': periodo_notas,
    }
    return render(request, 'core/dashboard.html', context)
