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
        return;
    }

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

// ---------- Selects Fatec / Curso / Período ----------
elFatec.addEventListener("change", function () {
    const fatecId = this.value;
    limparSelect(elCurso,   "-- Selecione --");
    limparSelect(elPeriodo, "-- Selecione --");
    elGrupoCurso.style.display   = "none";
    elGrupoPeriodo.style.display = "none";
    esconderResultado();

    if (!fatecId) return;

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
        });
});

elCurso.addEventListener("change", function () {
    const fatecId = elFatec.value;
    const cursoId = this.value;
    limparSelect(elPeriodo, "-- Selecione --");
    elGrupoPeriodo.style.display = "none";
    esconderResultado();

    if (!cursoId) return;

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
        });
});

elPeriodo.addEventListener("change", esconderResultado);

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
    if (!elFatec.value || !elCurso.value || !elPeriodo.value) {
        return showErro("Selecione a Fatec, o curso e o período antes de verificar.");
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
            fatec: elFatec.options[elFatec.selectedIndex].text,
            curso: elCurso.options[elCurso.selectedIndex].text,
            turno: elPeriodo.value,
        }),
    })
    .then(r => r.json().then(data => ({ ok: r.ok, data })))
    .then(({ ok, data }) => {
        if (!ok || data.erro) {
            return showErro(data.erro || "Erro ao consultar o servidor.");
        }

        elResultNotaFinal.textContent  = nfc.toFixed(2);
        elResultNotaCorte.textContent  = data.nota_corte_exibicao;
        elResultStatusValue.textContent = data.status_texto;

        elResultStatus.className = "calc-result-status status-" + data.classe_cor;
        
        // Renderiza histórico e atualiza texto da nota de corte
        if (data.historico_cortes && data.historico_cortes.length > 0) {
            const labelCorte = elResultNotaCorte.previousElementSibling;
            if (labelCorte) {
                labelCorte.textContent = `Nota de Corte (${data.historico_cortes[0].periodo})`;
            }

            elResultHistoricoBody.innerHTML = "";
            data.historico_cortes.forEach(h => {
                const tr = document.createElement("tr");
                const tdP = document.createElement("td"); tdP.textContent = h.periodo;
                const tdC = document.createElement("td"); tdC.textContent = h.nota_corte !== null ? h.nota_corte.toFixed(2) : "-";
                const tdS = document.createElement("td"); tdS.textContent = h.nota_suplente !== null ? h.nota_suplente.toFixed(2) : "-";
                tr.appendChild(tdP);
                tr.appendChild(tdC);
                tr.appendChild(tdS);
                elResultHistoricoBody.appendChild(tr);
            });
            elResultHistorico.style.display = "block";
        } else {
            elResultHistorico.style.display = "none";
        }

        elResultReal.classList.add("visible");
    })
    .catch(() => showErro("Erro de conexão. Tente novamente."))
    .finally(() => {
        elBtn.disabled    = false;
        elBtn.textContent = "Verificar Aprovação";
    });
}
