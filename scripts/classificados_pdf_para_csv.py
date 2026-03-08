import csv
import logging
import re
import sys
from pathlib import Path

import pdfplumber

# Adiciona o diretório raiz ao path para importar core.utils
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from core.utils import normalize_fatec_name, normalize_curso_name  # noqa: E402

logging.getLogger("pdfminer").setLevel(logging.ERROR)

# Diretórios padrão
BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = BASE_DIR / "data" / "classificados_pdf"
OUTPUT_DIR = BASE_DIR / "data" / "output_classificados"

# Regex para detectar a linha do curso
COURSE_RE = re.compile(r"^\s*Curso:\s*(.*)$", re.IGNORECASE)

# Regex para separar código, nome e período
COURSE_PARTS_RE = re.compile(r"^(\d+)\s+(.+?)\s+Per[ií]odo:\s*(.+)$", re.IGNORECASE)

# Regex de linha aprimorada: Captura posição, nome (flexível), inscrição, afirmativas, escola, nota e situação
LINE_RE = re.compile(
    r"(\d+)\s+"  # Posição
    r"(.+?)\s+"  # Nome (captura o que estiver entre posição e inscrição)
    r"(\d{2}\.\d{5}-\d)\s+"  # Inscrição
    r"(SIM|NÃO)\s+"  # Afirmativas
    r"(SIM|NÃO)\s+"  # Escola Pública
    r"([\d,.]+)\s+"  # Nota
    r"(Classificado|Suplente)",  # Situação
    re.IGNORECASE,
)

CSV_FIELDNAMES = [
    "codigo_curso",
    "curso",
    "periodo",
    "posição",
    "nota",
    "ações afirmativas",
    "escola publica",
]


def normalizar_texto_pdf(texto: str) -> str:
    """Corrige textos com espaços entre letras como 'S O L D A G E M'."""
    if not texto:
        return ""
    # Se houver espaços entre quase todas as letras (ex: "S O L D A"), remove-os
    # Verifica se a densidade de espaços é alta
    letras_sem_espaco = texto.replace(" ", "")
    if len(texto) > 3 and len(letras_sem_espaco) < len(texto) / 1.5:
        # Se for um nome de curso separado por espaços, reconstrói
        return letras_sem_espaco
    return re.sub(r"\s+", " ", texto).strip()


def _parse_curso(curso_raw: str) -> tuple[str, str, str]:
    match = COURSE_PARTS_RE.match(curso_raw)
    if match:
        codigo = match.group(1)
        nome = normalize_curso_name(match.group(2))
        periodo = match.group(3).strip()
        return codigo, nome, periodo
    return "", normalize_curso_name(curso_raw), ""


def _extrair_linhas(pdf_path: Path) -> list[dict]:
    rows = []
    current_course_raw = "Desconhecido"

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            for line in text.split("\n"):
                line = line.strip()
                if not line:
                    continue

                # Detecta mudança de curso
                course_match = COURSE_RE.match(line)
                if course_match:
                    current_course_raw = course_match.group(1).strip()
                    continue

                # Busca candidatos na linha (usando search para ignorar lixo no início)
                line_match = LINE_RE.search(line)
                if line_match:
                    posicao, _nome, _inscricao, afirmativas, escola, nota, situacao = (
                        line_match.groups()
                    )

                    # Filtra apenas classificados
                    if situacao.lower() != "classificado":
                        continue

                    codigo, nome_curso, periodo = _parse_curso(current_course_raw)
                    rows.append(
                        {
                            "codigo_curso": codigo,
                            "curso": nome_curso,
                            "periodo": periodo,
                            "posição": posicao,
                            "nota": nota,
                            "ações afirmativas": afirmativas,
                            "escola publica": escola,
                        }
                    )

    return rows


def _salvar_csv(rows: list[dict], csv_path: Path) -> None:
    # Garante que as linhas sejam salvas com quebras de linha corretas
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) > 1:
        pdfs = [Path(p) for p in sys.argv[1:]]
    else:
        if not PDF_DIR.exists():
            print(f"Diretório não encontrado: {PDF_DIR}")
            sys.exit(1)
        pdfs = sorted(PDF_DIR.glob("*.pdf"))

    if not pdfs:
        print("Nenhum PDF encontrado para processar.")
        sys.exit(0)

    sucesso = 0
    falha = 0

    for pdf_path in pdfs:
        if not pdf_path.exists():
            print(f"✘ {pdf_path.name}: arquivo não encontrado")
            falha += 1
            continue
        try:
            csv_path = pdf_para_csv(pdf_path, OUTPUT_DIR)
            print(f"✔ {pdf_path.name} → {csv_path.name}")
            sucesso += 1
        except Exception as e:
            print(f"✘ {pdf_path.name}: {e}")
            falha += 1

    print(f"\n{sucesso} convertido(s), {falha} erro(s).")


def pdf_para_csv(pdf_path: Path, output_dir: Path) -> Path:
    rows = _extrair_linhas(pdf_path)
    if not rows:
        raise ValueError("Nenhum candidato encontrado.")

    # Extrai o nome da Fatec do arquivo (ex: "20241 - Fatec Sao Paulo.pdf")
    filename = pdf_path.stem
    prefixo = ""
    if " - " in filename:
        partes = filename.split(" - ", 1)
        prefixo = partes[0] + " - "
        fatec_raw = partes[1]
    else:
        fatec_raw = filename

    fatec_norm = normalize_fatec_name(fatec_raw)
    csv_filename = f"{prefixo}{fatec_norm}.csv"
    csv_path = output_dir / csv_filename

    _salvar_csv(rows, csv_path)
    return csv_path


if __name__ == "__main__":
    main()
