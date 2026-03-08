import os
import glob
import csv
from django.core.management.base import BaseCommand
from core.models import Fatec, Curso, Demanda, NotaCorte
from django.conf import settings
from core.utils import normalize_fatec_name, normalize_curso_name


class Command(BaseCommand):
    help = "Popula o banco de dados a partir dos CSVs de Demanda e Classificados"

    def add_arguments(self, parser):
        parser.add_argument(
            "--ano-classificados",
            type=int,
            default=2026,
            help="Ano para os dados de classificados",
        )
        parser.add_argument(
            "--semestre-classificados",
            type=int,
            default=1,
            help="Semestre para os dados de classificados",
        )

    def parse_float(self, value):
        if not value:
            return 0.0
        val_str = str(value).replace(".", "").replace(",", ".")
        try:
            return float(val_str)
        except ValueError:
            return 0.0

    def parse_int(self, value):
        if not value:
            return 0
        value = str(value).strip()
        if value.isdigit():
            return int(value)
        return 0

    def handle(self, *args, **options):
        base_dir = settings.BASE_DIR
        demanda_dir = base_dir / "data" / "output_demanda"
        classificados_dir = base_dir / "data" / "output_classificados"

        ano_classificados = options["ano_classificados"]
        semestre_classificados = options["semestre_classificados"]

        self.stdout.write(
            self.style.NOTICE("Iniciando importação de Dados de Demanda...")
        )
        demanda_files = glob.glob(str(demanda_dir / "*.csv"))

        for file_path in demanda_files:
            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    fatec_nome_raw = row["unidade_original"].strip()
                    curso_nome_raw = row["curso"].strip()

                    fatec_nome = normalize_fatec_name(fatec_nome_raw)
                    curso_nome = normalize_curso_name(curso_nome_raw)

                    fatec, _ = Fatec.objects.get_or_create(nome=fatec_nome)
                    curso, _ = Curso.objects.get_or_create(nome=curso_nome)

                    ano = self.parse_int(row.get("ano"))
                    semestre = self.parse_int(row.get("semestre"))
                    periodo = row.get("periodo", "").strip().title()
                    vagas = self.parse_int(row.get("vagas"))
                    inscritos = self.parse_int(row.get("inscritos"))
                    demanda_val = self.parse_float(row.get("demanda"))

                    Demanda.objects.update_or_create(
                        fatec=fatec,
                        curso=curso,
                        ano=ano,
                        semestre=semestre,
                        periodo=periodo,
                        defaults={
                            "vagas": vagas,
                            "inscritos": inscritos,
                            "demanda": demanda_val,
                        },
                    )

        self.stdout.write(self.style.SUCCESS("Importação de Demanda concluída!"))

        self.stdout.write(
            self.style.NOTICE(
                f"Iniciando importação de Classificados ({ano_classificados}/{semestre_classificados})..."
            )
        )
        classificados_files = glob.glob(str(classificados_dir / "*.csv"))

        for file_path in classificados_files:
            filename = os.path.basename(file_path)

            nome_extraido_raw = filename.replace(".csv", "").strip()
            if " - " in nome_extraido_raw:
                nome_extraido_raw = nome_extraido_raw.split(" - ", 1)[1].strip()

            fatec_nome = normalize_fatec_name(nome_extraido_raw)
            fatec, _ = Fatec.objects.get_or_create(nome=fatec_nome)

            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    curso_nome_raw = row.get("curso", "").strip()
                    if not curso_nome_raw:
                        continue

                    curso_nome = normalize_curso_name(curso_nome_raw)
                    curso, _ = Curso.objects.get_or_create(nome=curso_nome)

                    periodo = row.get("periodo", "").strip().title()
                    posicao = self.parse_int(row.get("posição"))
                    nota_val = self.parse_float(row.get("nota"))

                    codigo_curso = row.get("codigo_curso", "").strip()

                    acoes_afirmativas_str = (
                        str(row.get("ações afirmativas", "")).strip().upper()
                    )
                    acoes_afirmativas = acoes_afirmativas_str == "SIM"

                    escola_publica_str = (
                        str(row.get("escola publica", "")).strip().upper()
                    )
                    escola_publica = escola_publica_str == "SIM"

                    NotaCorte.objects.update_or_create(
                        fatec=fatec,
                        curso=curso,
                        ano=ano_classificados,
                        semestre=semestre_classificados,
                        periodo=periodo,
                        posicao=posicao,
                        defaults={
                            "nota": nota_val,
                            "codigo_curso": codigo_curso,
                            "acoes_afirmativas": acoes_afirmativas,
                            "escola_publica": escola_publica,
                        },
                    )

        self.stdout.write(self.style.SUCCESS("Importação Completa!"))
