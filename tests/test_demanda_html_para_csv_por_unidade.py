import csv
import pytest
from pathlib import Path
import sys

# Adiciona o diretório raiz ao path para importar core.utils
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "scripts"))

from core.utils import normalize_fatec_name, normalize_curso_name  # noqa: E402
from demanda_html_para_csv_por_unidade import (  # noqa: E402
    normalize_periodo,
    _parse_html_rows,
    processar_demanda,
)

# ---------------------------------------------------------------------------
# HTML de Exemplo
# ---------------------------------------------------------------------------

HTML_EXEMPLO = """
<table>
    <tr><th>Curso</th><th>Período</th><th>Inscritos</th><th>Vagas</th><th>Demanda</th></tr>
    <tr>
        <td>ANÁLISE E DESENVOLVIMENTO DE SISTEMAS</td>
        <td>Noite</td>
        <td>500</td>
        <td>40</td>
        <td>12,50</td>
    </tr>
    <tr>
        <td>GESTÃO COMERCIAL</td>
        <td>Manhã</td>
        <td>100</td>
        <td>40</td>
        <td>2,50</td>
    </tr>
    <tr>
        <td>Treineiro</td>
        <td>-</td>
        <td>10</td>
        <td>0</td>
        <td>0,00</td>
    </tr>
</table>
"""

# ---------------------------------------------------------------------------
# Testes Unitários
# ---------------------------------------------------------------------------


class TestNormalizeFatecName:
    def test_limpeza_basica(self):
        assert normalize_fatec_name("Fatec de Americana") == "Fatec Americana"

    def test_remocao_titulos_e_patronos(self):
        assert (
            normalize_fatec_name("Fatec Americana - Prof. Jessen Vidal")
            == "Fatec Americana"
        )
        assert (
            normalize_fatec_name("Fatec de Franca - Dr. Thomaz Novelino")
            == "Fatec Franca"
        )

    def test_mapeamentos_especiais(self):
        assert normalize_fatec_name("Jau") == "Fatec Jaú"
        assert normalize_fatec_name("Baixada Santista") == "Fatec Baixada Santista"
        assert normalize_fatec_name("Rubens Lara") == "Fatec Baixada Santista"


class TestNormalizePeriodo:
    @pytest.mark.parametrize(
        "entrada,esperado",
        [
            ("MANHÃ", "Manhã"),
            ("MATUTINO", "Manhã"),
            ("VESPERTINO", "Tarde"),
            ("NOTURNO", "Noite"),
            ("EAD", "EAD"),
            ("MANHÃ/TARDE/NOITE", "Integral"),
            ("MATUTINO E NOTURNO", "Matutino/Noturno"),
        ],
    )
    def test_periodos_comuns(self, entrada, esperado):
        assert normalize_periodo(entrada) == esperado


class TestNormalizeCursoName:
    def test_caps_lock_para_title(self):
        assert (
            normalize_curso_name("ANÁLISE E DESENVOLVIMENTO DE SISTEMAS")
            == "Análise e Desenvolvimento de Sistemas"
        )

    def test_preservar_siglas(self):
        # A nova implementação é baseada em Title Case simples + exceções manuais se houver
        assert normalize_curso_name("ADS") == "ADS"
        assert normalize_curso_name("GESTÃO DE TI") == "Gestão de TI"


class TestParseHtmlRows:
    def test_extrai_dados_corretamente(self):
        rows = _parse_html_rows(HTML_EXEMPLO)
        assert len(rows) == 2
        assert rows[0]["curso"] == "Análise e Desenvolvimento de Sistemas"
        assert rows[0]["inscritos"] == "500"
        assert rows[1]["curso"] == "Gestão Comercial"


# ---------------------------------------------------------------------------
# Teste de Integração
# ---------------------------------------------------------------------------


class TestProcessarDemanda:
    def test_fluxo_completo(self, tmp_path):
        # Setup: cria estrutura de pastas data/demanda_scraping/20242/Americana.html
        html_dir = tmp_path / "demanda_scraping"
        sem_dir = html_dir / "20242"
        sem_dir.mkdir(parents=True)

        html_file = sem_dir / "Americana.html"
        html_file.write_text(HTML_EXEMPLO, encoding="utf-8")

        output_dir = tmp_path / "output_demanda"

        processar_demanda(html_dir, output_dir)

        # Verifica se o CSV foi criado com o nome normalizado: "Fatec Americana.csv"
        csv_path = output_dir / "Fatec Americana.csv"
        assert csv_path.exists()

        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["ano"] == "2024"
        assert rows[0]["semestre"] == "2"
        assert rows[0]["unidade_original"] == "Americana"
        assert rows[0]["curso"] == "Análise e Desenvolvimento de Sistemas"

    def test_agrupamento_multiplos_semestres(self, tmp_path):
        html_dir = tmp_path / "demanda_scraping"

        # Semestre 20241
        s1 = html_dir / "20241"
        s1.mkdir(parents=True)
        (s1 / "Americana.html").write_text(HTML_EXEMPLO, encoding="utf-8")

        # Semestre 20242
        s2 = html_dir / "20242"
        s2.mkdir(parents=True)
        (s2 / "Americana.html").write_text(HTML_EXEMPLO, encoding="utf-8")

        output_dir = tmp_path / "output_demanda"
        processar_demanda(html_dir, output_dir)

        csv_path = output_dir / "Fatec Americana.csv"
        with open(csv_path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        # 2 cursos por semestre * 2 semestres = 4 linhas
        assert len(rows) == 4
        # Verifica ordenação (20241 deve vir antes de 20242)
        assert rows[0]["semestre"] == "1"
        assert rows[2]["semestre"] == "2"
