"""
Testes para scripts/pdf_para_csv.py

Não dependem de PDFs reais — o pdfplumber é mockado para simular
o texto extraído de cada página.
"""

import csv
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from classificados_pdf_para_csv import (
    _extrair_linhas,
    _parse_curso,
    _salvar_csv,
    normalizar_texto_pdf,
    pdf_para_csv,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mock_pdf(pages_text: list[str]):
    """Retorna um mock de pdfplumber.open() com páginas de texto definidas."""
    mock_pages = []
    for text in pages_text:
        page = MagicMock()
        page.extract_text.return_value = text
        mock_pages.append(page)

    mock_pdf = MagicMock()
    mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
    mock_pdf.__exit__ = MagicMock(return_value=False)
    mock_pdf.pages = mock_pages
    return mock_pdf


PAGINA_EXEMPLO = """\
Curso: 1999 ANÁLISE E DESENVOLVIMENTO DE SISTEMAS Período: Noite
1 LEONARDO CARDOSO ESPINDOLA 01.01763-2 SIM SIM 97,180 Classificado
2 HENRIQUE AMORIM DA SILVA 01.02647-5 SIM SIM 97,180 Classificado
3 DENER YUKIO OYAKAWA 01.02882-4 NÃO SIM 96,800 Classificado
4 JOSE DA SILVA 01.03000-1 NÃO NÃO 80,000 Suplente
"""

PAGINA_CURSO_ESPACADO = """\
Curso: 900 S O L D A G E M Período: Noite
1 FULANO DA SILVA 01.00001-0 NÃO SIM 87,266 Classificado
2 CICLANO SOUZA 01.00002-1 NÃO SIM 75,534 Classificado
"""

PAGINA_MULTIPLOS_CURSOS = """\
Curso: 1999 ANÁLISE E DESENVOLVIMENTO DE SISTEMAS Período: Noite
1 ALUNO UM 01.00001-0 SIM SIM 95,000 Classificado
2 ALUNO DOIS 01.00002-1 NÃO SIM 90,000 Suplente

Curso: 902 E S T R A D A S Período: Noite
1 ALUNO TRES 02.00001-0 SIM SIM 94,166 Classificado
"""

PAGINA_COM_LIXO_NO_INICIO = """\
Curso: 1999 ANÁLISE E DESENVOLVIMENTO DE SISTEMAS Período: Noite
   * 1 ALUNO COM LIXO 01.00001-0 SIM SIM 95,000 Classificado
"""


# ---------------------------------------------------------------------------
# normalizar_texto_pdf
# ---------------------------------------------------------------------------


class TestNormalizarTextoPdf:
    def test_letras_espacadas(self):
        # Alta densidade de espaços → remove todos
        assert normalizar_texto_pdf("S O L D A G E M") == "SOLDAGEM"

    def test_estradas_espacado(self):
        assert normalizar_texto_pdf("E S T R A D A S") == "ESTRADAS"

    def test_texto_normal_nao_alterado(self):
        resultado = normalizar_texto_pdf("Análise e Desenvolvimento")
        assert resultado == "Análise e Desenvolvimento"

    def test_texto_vazio(self):
        assert normalizar_texto_pdf("") == ""

    def test_none_retorna_vazio(self):
        assert normalizar_texto_pdf(None) == ""

    def test_espacos_extras_normalizados(self):
        # Texto normal com espaços duplos deve ser normalizado
        assert normalizar_texto_pdf("NOME  COM   ESPACOS") == "NOME COM ESPACOS"


# ---------------------------------------------------------------------------
# _parse_curso
# ---------------------------------------------------------------------------


class TestParseCurso:
    def test_formato_completo(self):
        codigo, nome, periodo = _parse_curso(
            "1999 ANÁLISE E DESENVOLVIMENTO DE SISTEMAS Período: Noite"
        )
        assert codigo == "1999"
        assert nome == "Análise e Desenvolvimento de Sistemas"
        assert periodo == "Noite"

    def test_curso_com_nome_espacado(self):
        codigo, nome, periodo = _parse_curso("900 S O L D A G E M Período: Noite")
        assert codigo == "900"
        assert nome == "Soldagem"
        assert periodo == "Noite"

    def test_estradas_espacado(self):
        codigo, nome, periodo = _parse_curso("902 E S T R A D A S Período: Noite")
        assert codigo == "902"
        assert nome == "Estradas"
        assert periodo == "Noite"

    def test_periodo_manha(self):
        _, _, periodo = _parse_curso("100 ADMINISTRAÇÃO Período: Manhã")
        assert periodo == "Manhã"

    def test_formato_desconhecido_fallback(self):
        codigo, nome, periodo = _parse_curso("Curso sem padrão conhecido")
        assert codigo == ""
        assert periodo == ""
        assert "Curso Sem Padrão Conhecido" in nome

    def test_formato_desconhecido_normaliza_nome_espacado(self):
        codigo, nome, _ = _parse_curso("S O L D A G E M")
        assert nome == "Soldagem"


# ---------------------------------------------------------------------------
# _extrair_linhas (mockando pdfplumber)
# ---------------------------------------------------------------------------


class TestExtrairLinhas:
    def test_extrai_apenas_classificados(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO]),
        ):
            rows = _extrair_linhas(pdf_path)

        # posição 4 é Suplente e não deve aparecer
        posicoes = [r["posição"] for r in rows]
        assert "4" not in posicoes
        assert len(rows) == 3

    def test_campos_corretos(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO]),
        ):
            rows = _extrair_linhas(pdf_path)

        primeiro = rows[0]
        assert primeiro["codigo_curso"] == "1999"
        assert primeiro["curso"] == "Análise e Desenvolvimento de Sistemas"
        assert primeiro["periodo"] == "Noite"
        assert primeiro["posição"] == "1"
        assert primeiro["nota"] == "97,180"
        assert primeiro["ações afirmativas"] == "SIM"
        assert primeiro["escola publica"] == "SIM"

    def test_curso_espacado_normalizado(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_CURSO_ESPACADO]),
        ):
            rows = _extrair_linhas(pdf_path)

        assert rows[0]["curso"] == "Soldagem"

    def test_multiplos_cursos_na_mesma_pagina(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_MULTIPLOS_CURSOS]),
        ):
            rows = _extrair_linhas(pdf_path)

        cursos = [r["curso"] for r in rows]
        assert "Análise e Desenvolvimento de Sistemas" in cursos
        assert "Estradas" in cursos

    def test_pagina_vazia_ignorada(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf(["", PAGINA_EXEMPLO]),
        ):
            rows = _extrair_linhas(pdf_path)

        assert len(rows) == 3

    def test_sem_linhas_validas_retorna_lista_vazia(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf(["Texto sem candidatos"]),
        ):
            rows = _extrair_linhas(pdf_path)

        assert rows == []

    def test_search_captura_linha_com_lixo_no_inicio(self, tmp_path):
        # LINE_RE usa search (não match), então lixo antes da posição é ignorado
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_COM_LIXO_NO_INICIO]),
        ):
            rows = _extrair_linhas(pdf_path)

        assert len(rows) == 1
        assert rows[0]["posição"] == "1"

    def test_multiplas_paginas(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO, PAGINA_CURSO_ESPACADO]),
        ):
            rows = _extrair_linhas(pdf_path)

        assert len(rows) == 5  # 3 da primeira página + 2 da segunda


# ---------------------------------------------------------------------------
# _salvar_csv
# ---------------------------------------------------------------------------


class TestSalvarCsv:
    def test_gera_arquivo(self, tmp_path):
        csv_path = tmp_path / "output.csv"
        rows = [
            {
                "codigo_curso": "1999",
                "curso": "ADS",
                "periodo": "Noite",
                "posição": "1",
                "nota": "97,180",
                "ações afirmativas": "SIM",
                "escola publica": "SIM",
            }
        ]
        _salvar_csv(rows, csv_path)
        assert csv_path.exists()

    def test_conteudo_correto(self, tmp_path):
        csv_path = tmp_path / "output.csv"
        rows = [
            {
                "codigo_curso": "1999",
                "curso": "ADS",
                "periodo": "Noite",
                "posição": "1",
                "nota": "97,180",
                "ações afirmativas": "SIM",
                "escola publica": "SIM",
            }
        ]
        _salvar_csv(rows, csv_path)

        with open(csv_path, encoding="utf-8") as f:
            resultado = list(csv.DictReader(f))

        assert len(resultado) == 1
        assert resultado[0]["curso"] == "ADS"
        assert resultado[0]["nota"] == "97,180"

    def test_cabecalho_correto(self, tmp_path):
        csv_path = tmp_path / "output.csv"
        _salvar_csv([], csv_path)

        with open(csv_path, encoding="utf-8") as f:
            cabecalho = f.readline().strip()

        assert (
            cabecalho
            == "codigo_curso,curso,periodo,posição,nota,ações afirmativas,escola publica"
        )

    def test_encoding_utf8(self, tmp_path):
        csv_path = tmp_path / "output.csv"
        rows = [
            {
                "codigo_curso": "902",
                "curso": "ESTRADAS",
                "periodo": "Noite",
                "posição": "1",
                "nota": "94,166",
                "ações afirmativas": "NÃO",
                "escola publica": "SIM",
            }
        ]
        _salvar_csv(rows, csv_path)

        with open(csv_path, encoding="utf-8") as f:
            conteudo = f.read()

        assert "NÃO" in conteudo


# ---------------------------------------------------------------------------
# pdf_para_csv (integração)
# ---------------------------------------------------------------------------


class TestPdfParaCsv:
    def test_gera_csv_no_output_dir(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO]),
        ):
            csv_path = pdf_para_csv(pdf_path, output_dir)

        assert csv_path == output_dir / "Fatec Lista.csv"

        assert csv_path.exists()

    def test_erro_se_pdf_nao_existe(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            pdf_para_csv(tmp_path / "inexistente.pdf", tmp_path)

    def test_erro_se_sem_linhas_validas(self, tmp_path):
        pdf_path = tmp_path / "vazio.pdf"
        pdf_path.touch()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf(["sem candidatos"]),
        ):
            with pytest.raises(ValueError):
                pdf_para_csv(pdf_path, tmp_path)

    def test_csv_contem_apenas_classificados(self, tmp_path):
        pdf_path = tmp_path / "lista.pdf"
        pdf_path.touch()
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO]),
        ):
            csv_path = pdf_para_csv(pdf_path, output_dir)

        with open(csv_path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        # PAGINA_EXEMPLO tem 3 classificados e 1 suplente
        assert len(rows) == 3

    def test_nome_csv_igual_ao_pdf(self, tmp_path):
        pdf_path = tmp_path / "fatec_sp.pdf"
        pdf_path.touch()
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with patch(
            "classificados_pdf_para_csv.pdfplumber.open",
            return_value=_mock_pdf([PAGINA_EXEMPLO]),
        ):
            csv_path = pdf_para_csv(pdf_path, output_dir)

        assert csv_path.name == "Fatec Fatec_Sp.csv"
