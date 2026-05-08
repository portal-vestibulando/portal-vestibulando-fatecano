/* ============================================================
   calculadora.js — Lógica da página Calculadora de Notas
   ============================================================ */

"use strict";

// ---------- URLs injetadas pelo template via data-attrs ----------
const calcRoot = document.getElementById("calc-root");
const URL_CURSOS   = calcRoot.dataset.urlCursos;
const URL_PERIODOS = calcRoot.dataset.urlPeriodos;
const URL_CALC     = calcRoot.dataset.urlCalc;

// ---------- Elementos ----------
const elNPC       = document.getElementById("npc");
const elRedacao   = document.getElementById("redacao");
const elUsaEnem   = document.getElementById("usa_enem");
const elEnem      = document.getElementById("enem");
const elEnemField = document.getElementById("grupo-enem");
const elEscola    = document.getElementById("escola_publica");
const elAfro      = document.getElementById("afrodescendente");
const elFatec     = document.getElementById("fatec_id");
const elCurso     = document.getElementById("curso_id");
const elPeriodo   = document.getElementById("periodo_id");
const elGrupoCurso   = document.getElementById("grupo-curso");
const elGrupoPeriodo = document.getElementById("grupo-periodo");
const elErro      = document.getElementById("calc-error");
const elBtn       = document.getElementById("btn-verificar");

const elPreview   = document.getElementById("preview-nfc");
const elPrevP     = document.getElementById("prev-p");
const elPrevN     = document.getElementById("prev-n");
const elPrevNF    = document.getElementById("prev-nf");
const elPrevNFC   = document.getElementById("prev-nfc");
const elPrevMult  = document.getElementById("preview-multiplicador");

const elResultReal        = document.getElementById("result-real");
const elResultNotaFinal   = document.getElementById("result-nota-final");
const elResultNotaCorte   = document.getElementById("result-nota-corte");
const elResultStatus      = document.getElementById("result-status");
const elResultStatusValue = document.getElementById("result-status-value");
const elResultHistorico   = document.getElementById("result-historico");
const elResultHistoricoBody = document.getElementById("result-historico-body");

// ---------- Máscaras de Input ----------
function enforceMinMax(el, min, max) {
    const handler = function() {
        if (this.value === "") return;
        let val = parseFloat(this.value);
        let changed = false;
        if (val < min) { this.value = min; changed = true; }
        if (val > max) { this.value = max; changed = true; }
        if (changed && typeof atualizarPreview === "function") {
            atualizarPreview();
        }
    };
    el.addEventListener('input', handler);
    el.addEventListener('blur', handler);
}
enforceMinMax(elNPC, 0, 60);
enforceMinMax(elRedacao, 0, 100);
enforceMinMax(elEnem, 0, 100);

// ---------- Utilitários ----------
function getCookie(name) {
    const value = "; " + document.cookie;
    const parts = value.split("; " + name + "=");
    if (parts.length === 2) return parts.pop().split(";").shift();
    return "";
}

function limparSelect(sel, placeholder) {
    sel.innerHTML = `<option value="">${placeholder}</option>`;
}

function showErro(msg) {
    elErro.textContent   = msg;
    elErro.classList.add("visible");
}

function hideErro() {
    elErro.classList.remove("visible");
    elErro.textContent = "";
}

function esconderResultado() {
    elResultReal.classList.remove("visible");
}

function atualizarBotao() {
    const fatec = elFatec.value ? elFatec.options[elFatec.selectedIndex].text : "";
    const curso = elCurso.value ? elCurso.options[elCurso.selectedIndex].text : "";
    const periodo = elPeriodo.value;
    
    if (!fatec) {
        elBtn.textContent = "Verificar Aprovação Geral";
    } else if (!curso) {
        elBtn.textContent = `Verificar em ${fatec}`;
    } else if (!periodo) {
        elBtn.textContent = `Verificar Curso`;
    } else {
        elBtn.textContent = "Verificar Específico";
    }
}
// Inicializa o botão na carga
atualizarBotao();

// ---------- Fórmulas do Anexo II ----------
function calcularP(npc)              { return (100 * npc) / 60; }
function calcularN(p, enem)          { return (enem !== null && enem > p) ? ((4*p + enem) / 5) : p; }
function calcularNF(n, r)            { return (8*n + 2*r) / 10; }
function calcularNFC(nf, ep, afro)   {
    if (afro && ep) return nf * 1.13;
    if (ep)         return nf * 1.10;
    if (afro)       return nf * 1.03;
    return nf;
}

// ---------- Leitura de inputs ----------
function lerInputs() {
    const npc     = elNPC.value.trim()     !== "" ? parseFloat(elNPC.value)     : NaN;
    const redacao = elRedacao.value.trim() !== "" ? parseFloat(elRedacao.value) : NaN;
    const usaEnem = elUsaEnem.checked;
    const enem    = (usaEnem && elEnem.value.trim() !== "") ? parseFloat(elEnem.value) : null;
    const ep      = elEscola.checked;
    const afro    = elAfro.checked;
    return { npc, redacao, enem, ep, afro };
}

// ---------- Preview dinâmico ----------
function atualizarPreview() {
    const { npc, redacao, enem, ep, afro } = lerInputs();

    const npcOk = !isNaN(npc)     && npc     >= 0 && npc     <= 60;
    const redOk = !isNaN(redacao) && redacao >= 0 && redacao <= 100;

    if (!npcOk || !redOk) {
        elPreview.classList.remove("visible");
        elFatec.disabled = true;
        elCurso.disabled = true;
        elPeriodo.disabled = true;
        elBtn.disabled = true;
        return;
    }

    elFatec.disabled = false;
    elCurso.disabled = false;
    elPeriodo.disabled = false;
    elBtn.disabled = false;

    const enemFinal = (enem !== null && !isNaN(enem) && enem >= 0 && enem <= 100) ? enem : null;
    const p   = calcularP(npc);
    const n   = calcularN(p, enemFinal);
    const nf  = calcularNF(n, redacao);
    const nfc = calcularNFC(nf, ep, afro);

    elPrevP.textContent   = p.toFixed(2);
    elPrevN.textContent   = n.toFixed(2);
    elPrevNF.textContent  = nf.toFixed(2);
    elPrevNFC.textContent = nfc.toFixed(2);

    // Multiplicador
    let multText = null;
    if (afro && ep)      multText = "× 1,13 — afrodescendente + escola pública (+13%)";
    else if (ep)         multText = "× 1,10 — escola pública (+10%)";
    else if (afro)       multText = "× 1,03 — afrodescendente (+3%)";

    if (multText) {
        elPrevMult.textContent   = multText;
        elPrevMult.style.display = "";
    } else {
        elPrevMult.style.display = "none";
    }

    elPreview.classList.add("visible");
}

// ---------- Checkbox ENEM ----------
elUsaEnem.addEventListener("change", function () {
    if (this.checked) {
        elEnemField.classList.add("visible");
        elEnem.focus();
    } else {
        elEnemField.classList.remove("visible");
        elEnem.value = "";
        atualizarPreview();
    }
});

// ---------- Listeners para preview em tempo real ----------
["npc", "redacao", "enem", "escola_publica", "afrodescendente"].forEach(function(id) {
    const el  = document.getElementById(id);
    const evt = (el.type === "checkbox") ? "change" : "input";
    el.addEventListener(evt, atualizarPreview);
});

// Inicialização de estado
atualizarPreview();

// ---------- Selects Fatec / Curso / Período ----------
elFatec.addEventListener("change", function () {
    const fatecId = this.value;
    limparSelect(elCurso,   "-- Selecione --");
    limparSelect(elPeriodo, "-- Selecione --");
    elGrupoCurso.style.display   = "none";
    elGrupoPeriodo.style.display = "none";
    esconderResultado();

    if (!fatecId) {
        atualizarBotao();
        return;
    }

    fetch(URL_CURSOS + "?fatec_id=" + fatecId)
        .then(r => r.json())
        .then(data => {
            if (data.erro || !data.cursos.length) return;
            data.cursos.forEach(c => {
                const opt = document.createElement("option");
                opt.value       = c["curso__id"];
                opt.textContent = c["curso__nome"];
                elCurso.appendChild(opt);
            });
            elGrupoCurso.style.display = "";
            atualizarBotao();
        });
});

elCurso.addEventListener("change", function () {
    const fatecId = elFatec.value;
    const cursoId = this.value;
    limparSelect(elPeriodo, "-- Selecione --");
    elGrupoPeriodo.style.display = "none";
    esconderResultado();

    if (!cursoId) {
        atualizarBotao();
        return;
    }

    fetch(`${URL_PERIODOS}?fatec_id=${fatecId}&curso_id=${cursoId}`)
        .then(r => r.json())
        .then(data => {
            if (data.erro || !data.periodos.length) return;
            if (data.periodos.length === 1) {
                const opt = document.createElement("option");
                opt.value = opt.textContent = data.periodos[0];
                opt.selected = true;
                elPeriodo.appendChild(opt);
            } else {
                data.periodos.forEach(p => {
                    const opt = document.createElement("option");
                    opt.value = opt.textContent = p;
                    elPeriodo.appendChild(opt);
                });
            }
            elGrupoPeriodo.style.display = "";
            atualizarBotao();
        });
});

elPeriodo.addEventListener("change", () => {
    esconderResultado();
    atualizarBotao();
});

// ---------- Submit / Verificar ----------
elBtn.addEventListener("click", verificarNota);

function verificarNota() {
    hideErro();
    esconderResultado();

    const { npc, redacao, enem, ep, afro } = lerInputs();

    // Validações
    if (isNaN(npc) || npc < 0 || npc > 60) {
        return showErro("O número de acertos (NPC) deve ser entre 0 e 60.");
    }
    if (isNaN(redacao) || redacao < 0 || redacao > 100) {
        return showErro("A nota da redação deve ser entre 0 e 100.");
    }
    if (enem !== null && (isNaN(enem) || enem < 0 || enem > 100)) {
        return showErro("A nota do ENEM deve ser entre 0 e 100.");
    }

    const enemFinal = (enem !== null && !isNaN(enem)) ? enem : null;
    const p   = calcularP(npc);
    const n   = calcularN(p, enemFinal);
    const nf  = calcularNF(n, redacao);
    const nfc = calcularNFC(nf, ep, afro);

    elBtn.disabled    = true;
    elBtn.textContent = "Verificando…";

    fetch(URL_CALC, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken":  getCookie("csrftoken"),
        },
        body: JSON.stringify({
            nota:  nfc,
            fatec: elFatec.value ? elFatec.options[elFatec.selectedIndex].text : "",
            curso: elCurso.value ? elCurso.options[elCurso.selectedIndex].text : "",
            turno: elPeriodo.value,
        }),
    })
    .then(r => r.json().then(data => ({ ok: r.ok, data })))
    .then(({ ok, data }) => {
        if (!ok || data.erro) {
            return showErro(data.erro || "Erro ao consultar o servidor.");
        }

        const container = document.getElementById("resultado-dinamico");
        if (container) {
            container.innerHTML = "";
            switch(data.tipo_analise) {
                case "geral": renderGeral(container, data, nfc); break;
                case "fatec": renderFatec(container, data, nfc); break;
                case "curso": renderCurso(container, data, nfc); break;
                case "especifico": renderEspecifico(container, data, nfc); break;
            }
        }
        
        elResultReal.classList.add("visible");
        document.getElementById("btn-resetar").style.display = "";
    })
    .catch(() => showErro("Erro de conexão. Tente novamente."))
    .finally(() => {
        elBtn.disabled    = false;
        atualizarBotao();
    });
}

// ==========================================
// RENDERIZADORES DE RESULTADO
// ==========================================

function renderEspecifico(container, data, nfc) {
    const periodo = data.historico_cortes[0].periodo;

    const cardPosicao = `<div class="calc-result-card">
        <p class="calc-result-card-label">Sua Posição Estimada (${periodo})</p>
        <p class="calc-result-card-value">#${data.posicao_estimada}º</p>
    </div>`;

    const cardPontos = data.status_texto !== "APROVADO" && data.pontos_para_classificado > 0
        ? `<div class="calc-result-card">
               <p class="calc-result-card-label">Pontos para Classificação</p>
               <p class="calc-result-card-value">+${data.pontos_para_classificado.toFixed(2)}</p>
           </div>`
        : "";

    container.innerHTML = `
        <div class="calc-result-card">
            <p class="calc-result-card-label">Sua Nota Final</p>
            <p class="calc-result-card-value">${nfc.toFixed(2)}</p>
        </div>
        <div class="calc-result-card">
            <p class="calc-result-card-label">Nota de Corte (${periodo})</p>
            <p class="calc-result-card-value">${data.nota_corte_exibicao}</p>
        </div>
        ${cardPosicao}
        ${cardPontos}
        <div class="calc-result-status status-${data.classe_cor}" id="result-status">
            <p class="calc-result-status-label">Status</p>
            <p class="calc-result-status-value">${data.status_texto}</p>
        </div>
        <div class="calc-historico" style="display: block;">
            <p class="calc-historico-title">Histórico de Notas de Corte</p>
            <table class="calc-historico-table">
                <thead><tr><th>Período</th><th>Corte</th></tr></thead>
                <tbody>
                    ${data.historico_cortes.map(h => `
                        <tr>
                            <td>${h.periodo}</td>
                            <td>${h.nota_corte !== null ? h.nota_corte.toFixed(2) : '-'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

function renderGeral(container, data, nfc) {
    container.innerHTML = `
        <div class="calc-result-status status-aprovado">
            <p class="calc-result-status-label">Aprovação Global Estimada</p>
            <p class="calc-result-status-value">${data.taxa_sucesso}%</p>
        </div>
        <p style="font-size: 0.85rem; color: var(--color-secondary); margin-bottom: 1rem;">
            Você passaria em ${Math.round((data.taxa_sucesso/100)*data.total_cursos)} dos ${data.total_cursos} oferecidos.
        </p>

        <h4 class="calc-list-title calc-text-success" style="display: flex; align-items: center; gap: 0.3rem;">
            <span class="material-symbols-outlined">check_circle</span> Top Cursos com Folga (2026.1)
        </h4>
        <div class="calc-simple-list">
            ${data.aprovados_top.map(c => `
                <div class="calc-simple-item approved">
                    <strong>${c.curso}</strong> (${c.turno})<br>
                    <small>${c.fatec} — Sobrou ${c.margem} pts</small>
                </div>
            `).join('')}
        </div>

        <h4 class="calc-list-title calc-text-danger" style="margin-top: 1.5rem; display: flex; align-items: center; gap: 0.3rem;">
            <span class="material-symbols-outlined">cancel</span> Quase Lá (Menor Margem)
        </h4>
        <div class="calc-simple-list">
            ${data.reprovados_quase.map(c => `
                <div class="calc-simple-item reproved">
                    <strong>${c.curso}</strong> (${c.turno})<br>
                    <small>${c.fatec} — Faltou ${Math.abs(c.margem).toFixed(2)} pts</small>
                </div>
            `).join('')}
        </div>
    `;
}

function renderFatec(container, data, nfc) {
    const aprovadosCount = data.aprovados.length;
    const total = data.aprovados.length + data.reprovados.length;
    
    let html = `
        <h3 style="margin-bottom: 1rem; font-size: 1.1rem">${data.fatec_nome}</h3>
        <p style="font-size: 0.85rem; color: var(--color-secondary); margin-bottom: 1.5rem;">
            Sua nota <b>${nfc.toFixed(2)}</b> aprova em ${aprovadosCount} de ${total} cursos disponíveis.
        </p>
    `;

    if (aprovadosCount > 0) {
        html += `<h4 class="calc-list-title calc-text-success">Aprovado:</h4><div class="calc-simple-list">`;
        html += data.aprovados.map(c => `
            <div class="calc-simple-item approved">
                <strong>${c.curso}</strong> (${c.turno})<br>
                <small>Corte: ${c.nota_corte.toFixed(2)} — Sobrou ${(nfc - c.nota_corte).toFixed(2)} pts</small>
            </div>
        `).join('');
        html += `</div>`;
    }

    if (data.reprovados.length > 0) {
        html += `<h4 class="calc-list-title calc-text-danger" style="margin-top: 1.5rem">Reprovado:</h4><div class="calc-simple-list">`;
        html += data.reprovados.map(c => `
            <div class="calc-simple-item reproved">
                <strong>${c.curso}</strong> (${c.turno})<br>
                <small>Corte: ${c.nota_corte.toFixed(2)} — Faltou ${(c.nota_corte - nfc).toFixed(2)} pts</small>
            </div>
        `).join('');
        html += `</div>`;
    }
    container.innerHTML = html;
}

function renderCurso(container, data, nfc) {
    container.innerHTML = `
        <h3 style="margin-bottom: 0.5rem; font-size: 1.1rem">${data.curso_nome}</h3>
        <p style="font-size: 0.85rem; color: var(--color-secondary); margin-bottom: 1.5rem;">${data.fatec_nome}</p>
        
        <div class="calc-simple-list">
            ${data.turnos.map(t => `
                <div class="calc-simple-item ${t.status === 'aprovado' ? 'approved' : 'reproved'}">
                    <div style="display:flex; justify-content:space-between">
                        <strong>Turno: ${t.turno}</strong>
                        <span>${t.status === 'aprovado' ? 'APROVADO' : 'REPROVADO'}</span>
                    </div>
                    <small>Corte: ${t.nota_corte}</small>
                </div>
            `).join('')}
        </div>
    `;
}

// ==========================================
// PERSISTÊNCIA DE FORMULÁRIO (localStorage)
// ==========================================

const STORAGE_KEY = "calc_form_state";

function salvarEstado() {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify({
        npc:             elNPC.value,
        redacao:         elRedacao.value,
        usa_enem:        elUsaEnem.checked,
        enem:            elEnem.value,
        escola_publica:  elEscola.checked,
        afrodescendente: elAfro.checked,
        fatec_id:        elFatec.value,
        curso_id:        elCurso.value,
        periodo_id:      elPeriodo.value,
    }));
}

async function restaurarEstado() {
    let estado;
    try { estado = JSON.parse(sessionStorage.getItem(STORAGE_KEY)); } catch { return; }
    if (!estado) return;

    // Campos simples
    elNPC.value     = estado.npc     || "";
    elRedacao.value = estado.redacao || "";
    elEscola.checked = !!estado.escola_publica;
    elAfro.checked   = !!estado.afrodescendente;

    if (estado.usa_enem && estado.enem) {
        elUsaEnem.checked = true;
        elEnemField.classList.add("visible");
        elEnem.value = estado.enem;
    }

    atualizarPreview();

    // Cascade: fatec → cursos → periodos
    if (!estado.fatec_id) return;
    elFatec.value = estado.fatec_id;
    atualizarBotao();

    if (!estado.curso_id) return;

    const cursosData = await fetch(`${URL_CURSOS}?fatec_id=${estado.fatec_id}`).then(r => r.json()).catch(() => null);
    if (!cursosData || cursosData.erro || !cursosData.cursos.length) return;

    limparSelect(elCurso, "-- Selecione --");
    cursosData.cursos.forEach(c => {
        const opt = document.createElement("option");
        opt.value = c["curso__id"];
        opt.textContent = c["curso__nome"];
        elCurso.appendChild(opt);
    });
    elGrupoCurso.style.display = "";
    elCurso.value = estado.curso_id;
    atualizarBotao();

    if (!estado.periodo_id) return;

    const periodosData = await fetch(`${URL_PERIODOS}?fatec_id=${estado.fatec_id}&curso_id=${estado.curso_id}`).then(r => r.json()).catch(() => null);
    if (!periodosData || periodosData.erro || !periodosData.periodos.length) return;

    limparSelect(elPeriodo, "-- Selecione --");
    periodosData.periodos.forEach(p => {
        const opt = document.createElement("option");
        opt.value = opt.textContent = p;
        elPeriodo.appendChild(opt);
    });
    elGrupoPeriodo.style.display = "";
    elPeriodo.value = estado.periodo_id;
    atualizarBotao();
}

function resetarFormulario() {
    sessionStorage.removeItem(STORAGE_KEY);

    elNPC.value = "";
    elRedacao.value = "";
    elEnem.value = "";
    elUsaEnem.checked = false;
    elEnemField.classList.remove("visible");
    elEscola.checked = false;
    elAfro.checked = false;

    elFatec.selectedIndex = 0;
    limparSelect(elCurso, "-- Selecione --");
    limparSelect(elPeriodo, "-- Selecione --");
    elGrupoCurso.style.display = "none";
    elGrupoPeriodo.style.display = "none";

    document.getElementById("btn-resetar").style.display = "none";
    esconderResultado();
    atualizarPreview();
    atualizarBotao();
}

document.getElementById("btn-resetar").addEventListener("click", resetarFormulario);

// Salvar em cada mudança (após os listeners originais já registrados)
[elNPC, elRedacao, elEnem].forEach(el => el.addEventListener("input", salvarEstado));
[elUsaEnem, elEscola, elAfro, elFatec, elCurso, elPeriodo].forEach(el => el.addEventListener("change", salvarEstado));

restaurarEstado();
