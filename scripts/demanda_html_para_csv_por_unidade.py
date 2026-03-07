import csv
import re
import sys
import unicodedata
import html as html_lib
from collections import defaultdict
from pathlib import Path

# Diretórios padrão
BASE_DIR = Path(__file__).resolve().parent.parent
HTML_DIR = BASE_DIR / "data" / "demanda_scraping"
OUTPUT_DIR = BASE_DIR / "data" / "output_demanda"

CSV_FIELDNAMES = [
    "ano",
    "semestre",
    "unidade_original",
    "curso",
    "periodo",
    "inscritos",
    "vagas",
    "demanda",
]


def normalize_unidade(name: str) -> str:
    """Consolida nomes de unidades removendo títulos e aplicando sinônimos."""
    name = html_lib.unescape(name)
    name = name.replace(".html", "").strip()

    # Remove acentos e converte para maiúsculas
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    name = name.upper()

    name = re.sub(r"^FATEC\s+(DE\s+)?", "", name)
    name = re.split(r"[\-\(\:\;]", name)[0].strip()
    name = re.sub(
        r"\s+(PROF|DR|PADRE|JORNALISTA|DEPUTADO|MINISTRO|ESTUDANTE).*", "", name
    )

    sinonimos = {
        "JAU": "JAHU",
        "BAIXADA SANTISTA": "SANTOS",
        "RUBENS LARA": "SANTOS",
        "SAO CAETANO": "SAO CAETANO DO SUL",
    }

    essence = sinonimos.get(name, name)
    return re.sub(r"\s+", " ", essence).strip()


def normalize_periodo(p: str) -> str:
    """Normaliza a string do período para um padrão comum."""
    p = p.strip().upper()

    if p in ["MANHÃ", "MATUTINO"]:
        return "Manhã"
    if p in ["TARDE", "VESPERTINO"]:
        return "Tarde"
    if p in ["NOITE", "NOTURNO"] or "NOTURNO (PRÁTICAS" in p:
        return "Noite"
    if p in ["EAD", "ENSINO A DISTÂNCIA"]:
        return "EAD"
    if p == "MANHÃ/TARDE/NOITE":
        return "Integral"
    if "MATUTINO" in p and "NOTURNO" in p:
        return "Matutino/Noturno"
    if "VESPERTINO" in p and "NOTURNO" in p:
        return "Vespertino/Noturno"
    if p == "MANHÃ/TARDE":
        return "Manhã/Tarde"
    if p == "MANHÃ/NOITE":
        return "Manhã/Noite"

    return p.title()


def normalize_title(text: str) -> str:
    """Converte nomes em CAPS LOCK para Title Case."""
    if not text or not text.isupper():
        return text.strip() if text else ""

    text = text.title()
    for word, replacement in [
        (" De ", " de "),
        (" Da ", " da "),
        (" Do ", " do "),
        (" E ", " e "),
        (" Para ", " para "),
    ]:
        text = text.replace(word, replacement)

    # Siglas comuns
    return text.replace("Ads", "ADS").replace("It", "IT").replace("Ti", "TI").strip()


def _parse_html_rows(html_content: str) -> list[dict]:
    """Extrai dados da tabela HTML."""
    rows = []
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html_content, re.DOTALL | re.IGNORECASE)

    for tr in trs:
        tds = re.findall(
            r"<(?:td|th)[^>]*>(.*?)</(?:td|th)>", tr, re.DOTALL | re.IGNORECASE
        )
        if len(tds) < 5:
            continue

        cols = [html_lib.unescape(re.sub(r"<[^>]+>", "", td).strip()) for td in tds]

        if "curso" in cols[0].lower() or cols[0].lower() == "treineiro":
            continue

        rows.append(
            {
                "curso": normalize_title(cols[0]),
                "periodo": normalize_periodo(cols[1]),
                "inscritos": cols[2],
                "vagas": cols[3],
                "demanda": cols[4],
            }
        )
    return rows


def processar_demanda(html_dir: Path, output_dir: Path):
    """Lê os semestres, agrupa por unidade e salva os CSVs."""
    if not html_dir.exists():
        print(f"✘ Diretório não encontrado: {html_dir}")
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    data_por_unidade = defaultdict(list)

    semestres = sorted([d for d in html_dir.iterdir() if d.is_dir()])

    if not semestres:
        print("Nenhum semestre encontrado para processar.")
        return

    print(f"Lendo arquivos de {len(semestres)} semestres...")

    for sem_path in semestres:
        # Tenta extrair ano e semestre do nome da pasta (ex: 20242 -> ano=2024, sem=2)
        match = re.match(r"^(\d{4})(\d)$", sem_path.name)
        if match:
            ano, sem_num = match.groups()
        else:
            ano, sem_num = sem_path.name, ""

        for html_file in sorted(sem_path.glob("*.html")):
            if html_file.name.startswith("_"):
                continue

            unidade_raw = html_file.stem
            unidade_norm = normalize_unidade(unidade_raw)

            try:
                content = html_file.read_text(encoding="utf-8")
                rows = _parse_html_rows(content)

                for row in rows:
                    data_por_unidade[unidade_norm].append(
                        {
                            "ano": ano,
                            "semestre": sem_num,
                            "unidade_original": unidade_raw,
                            **row,
                        }
                    )
            except Exception as e:
                print(f"✘ Erro em {html_file.relative_to(BASE_DIR)}: {e}")

    sucesso = 0
    for unidade, records in data_por_unidade.items():
        safe_filename = unidade.replace("/", "-").replace("\\", "-") + ".csv"
        csv_path = output_dir / safe_filename

        # Ordena por ano e semestre
        records.sort(key=lambda x: (x["ano"], x["semestre"]))

        try:
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
                writer.writeheader()
                writer.writerows(records)
            sucesso += 1
        except Exception as e:
            print(f"✘ Erro ao salvar {safe_filename}: {e}")

    try:
        rel_output = output_dir.relative_to(BASE_DIR)
    except ValueError:
        rel_output = output_dir

    print(f"\n✔ {sucesso} unidades processadas e salvas em {rel_output}")


def main():
    # Permite passar um diretório específico via argumento, senão usa o padrão
    html_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HTML_DIR
    processar_demanda(html_dir, OUTPUT_DIR)


if __name__ == "__main__":
    main()
