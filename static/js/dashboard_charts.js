(function () {
    const demandaElement = document.getElementById('data-demanda');
    const notasElement = document.getElementById('data-notas');
    
    if (!demandaElement) return;

    let dadosDemanda, dadosNotasComp;
    try {
        dadosDemanda = JSON.parse(demandaElement.textContent);
        dadosNotasComp = notasElement ? JSON.parse(notasElement.textContent) : [];
    } catch (e) {
        console.error("Erro ao processar dados do dashboard:", e);
        return;
    }

    if (!dadosDemanda || dadosDemanda.length === 0) return;

    const anos = dadosDemanda.map(d => d.ano);
    const vagas = dadosDemanda.map(d => d.total_vagas);
    const inscritos = dadosDemanda.map(d => d.total_inscritos);
    const demanda = dadosDemanda.map(d => parseFloat(d.media_demanda.toFixed(2)));

    // Preparar dados para o gráfico de comparação de notas
    const labelsNotas = dadosNotasComp.map(n => 
        n.curso_fatec__curso__nome ? `${n.curso_fatec__curso__nome} (${n.curso_fatec__periodo})` : n.curso_fatec__fatec__nome
    );
    const valoresNotas = dadosNotasComp.map(n => parseFloat(n.media_nota.toFixed(2)));

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: 'bottom' } },
        scales: { y: { beginAtZero: true } },
    };

    // Gráfico 1: Vagas vs Inscritos
    const ctxVagas = document.getElementById('chartVagasInscritos');
    if (ctxVagas) {
        new Chart(ctxVagas, {
            type: 'bar',
            data: {
                labels: anos,
                datasets: [
                    { label: 'Vagas', data: vagas, backgroundColor: 'rgba(26, 115, 232, 0.7)' },
                    { label: 'Inscritos', data: inscritos, backgroundColor: 'rgba(230, 81, 0, 0.7)' },
                ],
            },
            options: chartOptions,
        });
    }

    // Gráfico 2: Demanda Média
    const ctxDemanda = document.getElementById('chartDemanda');
    if (ctxDemanda) {
        new Chart(ctxDemanda, {
            type: 'line',
            data: {
                labels: anos,
                datasets: [{
                    label: 'Demanda Média',
                    data: demanda,
                    borderColor: 'rgba(46, 125, 50, 1)',
                    backgroundColor: 'rgba(46, 125, 50, 0.1)',
                    fill: true,
                    tension: 0.3,
                }],
            },
            options: chartOptions,
        });
    }

    // Gráfico 3: Notas de Corte
    const ctxNotas = document.getElementById('chartNotas');
    if (ctxNotas) {
        new Chart(ctxNotas, {
            type: 'bar',
            data: {
                labels: labelsNotas,
                datasets: [{
                    label: 'Nota de Corte',
                    data: valoresNotas,
                    backgroundColor: 'rgba(230, 81, 0, 0.7)',
                    borderColor: 'rgba(230, 81, 0, 1)',
                    borderWidth: 1
                }],
            },
            options: {
                ...chartOptions,
                indexAxis: 'y',
                scales: { x: { min: 0, max: 100 } }
            },
        });
    }
})();
