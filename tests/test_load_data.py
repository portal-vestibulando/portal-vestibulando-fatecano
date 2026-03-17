import pytest
from unittest.mock import patch, mock_open
from django.core.management import call_command
from core.models import Fatec, Curso, Demanda, NotaCorte
import io


@pytest.mark.django_db
class TestLoadDataCommand:
    def test_load_data_success(self):
        """
        Testa se o comando load_data popula corretamente o banco de dados
        simulando arquivos CSV de demanda e classificados com formato PT-BR.
        """
        # Dados simulados para o CSV de Demanda (usando aspas para valores com vírgula)
        demanda_csv_content = (
            "unidade_original,curso,ano,semestre,periodo,vagas,inscritos,demanda\n"
            'Fatec Zona Sul,Análise e Desenvolvimento de Sistemas,2024,1,Noite,40,400,"10,0"\n'
        )

        # Dados simulados para o CSV de Classificados
        classificados_csv_content = (
            "curso,periodo,posição,nota,codigo_curso,ações afirmativas,escola publica\n"
            'Análise e Desenvolvimento de Sistemas,Noite,1,"85,5",123,Sim,Não\n'
        )

        # Mocking glob.glob para retornar nossos caminhos fictícios
        def mocked_glob(pattern):
            if "output_demanda" in pattern:
                return ["/fake/path/demanda.csv"]
            if "output_classificados" in pattern:
                return ["/fake/path/Fatec Zona Sul.csv"]
            return []

        metropolitana_content = "São Paulo - Fatec Zona Sul - Dom Paulo Evaristo Arns\n"

        # Mocking open para retornar o conteúdo dos CSVs baseado no caminho
        def mocked_open_func(file, *args, **kwargs):
            if str(file).endswith("data/metropolitana.txt"):
                return io.StringIO(metropolitana_content)
            if "demanda.csv" in str(file):
                return io.StringIO(demanda_csv_content)
            if "Fatec Zona Sul.csv" in str(file):
                return io.StringIO(classificados_csv_content)
            return mock_open()()

        with (
            patch("glob.glob", side_effect=mocked_glob),
            patch("builtins.open", side_effect=mocked_open_func),
        ):
            # Executa o comando
            call_command("load_data", ano_classificados=2024, semestre_classificados=1)

        # Verificações
        fatec = Fatec.objects.get(nome="Fatec Zona Sul")
        curso = Curso.objects.get(nome="Análise e Desenvolvimento de Sistemas")

        # Verifica Demanda
        demanda = Demanda.objects.get(
            curso_fatec__fatec=fatec, curso_fatec__curso=curso, ano=2024, semestre=1
        )
        assert demanda.demanda == 10.0

        # Verifica NotaCorte
        nota = NotaCorte.objects.get(
            curso_fatec__fatec=fatec, curso_fatec__curso=curso, ano=2024, semestre=1
        )
        assert nota.nota == 85.5

    def test_parse_methods(self):
        """
        Testa os métodos auxiliares de parse internos do comando.
        """
        from core.management.commands.load_data import Command

        cmd = Command()

        # Teste parse_float (formato BR: 1.234,56 -> 1234.56)
        assert cmd.parse_float("10,5") == 10.5
        assert cmd.parse_float("1.234,56") == 1234.56
        assert cmd.parse_float("") == 0.0

        # Teste parse_int
        assert cmd.parse_int("100") == 100
        assert cmd.parse_int("abc") == 0
        assert cmd.parse_int("") == 0
