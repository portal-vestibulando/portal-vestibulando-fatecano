function verificarNota() {
    let nota = parseFloat(document.getElementById("nota").value);
    let fatec = document.getElementById("fatec").value.toLowerCase();

    let notaCorte;

    // Definindo notas de corte por FATEC
    if (fatec.includes("são paulo")) {
        notaCorte = 72.5;
    } else if (fatec.includes("santos")) {
        notaCorte = 65;
    } else if (fatec.includes("campinas")) {
        notaCorte = 68;
    } else {
        notaCorte = 60; // padrão
    }

    // Atualiza a nota de corte na tela
    document.getElementById("notaCorte").innerText = notaCorte;

    let statusTexto = document.getElementById("status");
    let boxStatus = statusTexto.parentElement;

    // Verificação
    if (nota >= notaCorte) {
        statusTexto.innerText = "APROVADO ✅";
        boxStatus.classList.remove("reprovado");
        boxStatus.classList.add("aprovado");
    } else {
        statusTexto.innerText = "REPROVADO ❌";
        boxStatus.classList.remove("aprovado");
        boxStatus.classList.add("reprovado");
    }
}