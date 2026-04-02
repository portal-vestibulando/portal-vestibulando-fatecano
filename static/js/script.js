function verificarNota() {
    // 1. Captura dos elementos
    let notaInput = document.getElementById("nota").value;
    let fatec = document.getElementById("fatec").value.toLowerCase();
    let curso = document.getElementById("curso").value;
    let turno = document.getElementById("turno").value;
    let secaoResultados = document.querySelector(".resultados");

    // 2. ALERTA: Verifica se todos os campos estão preenchidos
    if (notaInput === "" || fatec === "" || curso === "" || turno === "") {
        alert("⚠️ Por favor, preencha todos os campos (Nota, Fatec, Curso e Turno) para realizar o cálculo.");
        return; // Interrompe a função aqui
    }

    let nota = parseFloat(notaInput);
    let notaCorte = 55; // Base inicial

    // 3. Lógica de cálculo (Seguindo seu padrão)
    if (fatec.includes("são paulo")) {
        notaCorte += 15;
    } else if (fatec.includes("santos")) {
        notaCorte += 5;
    } else if (fatec.includes("campinas")) {
        notaCorte += 8;
    }

    if (curso === "ads") notaCorte += 10;
    if (turno === "noite") notaCorte += 5;

    // 4. EXIBIÇÃO DOS RESULTADOS (A mágica acontece aqui)
    // Muda o display de 'none' para 'flex' (ou 'block') ao clicar no botão
    secaoResultados.style.display = "flex";

    // 5. Atualiza os textos na tela
    document.getElementById("notaCorte").innerText = notaCorte.toFixed(1);
    
    let statusTexto = document.getElementById("status");
    let boxStatus = statusTexto.parentElement;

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