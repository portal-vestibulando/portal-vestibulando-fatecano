import os
import glob
import csv
from django.core.management.base import BaseCommand
from core.models import Fatec, Curso, Demanda, NotaCorte
from django.conf import settings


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
        return float(str(value).replace(".", "").replace(",", "."))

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
                    fatec_nome = row["unidade_original"].strip()
                    curso_nome = row["curso"].strip()

                    fatec, _ = Fatec.objects.get_or_create(nome=fatec_nome)
                    curso, _ = Curso.objects.get_or_create(nome=curso_nome)

                    ano = self.parse_int(row.get("ano"))
                    semestre = self.parse_int(row.get("semestre"))
                    periodo = row.get("periodo", "").strip()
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

            nome_extraido = filename.replace(".csv", "").strip()
            if " - " in nome_extraido:
                nome_extraido = nome_extraido.split(" - ", 1)[1].strip()

            fatec, created = Fatec.objects.get_or_create(nome=nome_extraido)
            if created:
                self.stdout.write(
                    self.style.WARNING(
                        f"Atenção: Fatec '{nome_extraido}' criada a partir do arquivo de classificados, possivelmente devido à divergência de nome com arquivo de demandas."
                    )
                )

            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    curso_nome = row.get("curso", "").strip()
                    if not curso_nome:
                        continue

                    curso, _ = Curso.objects.get_or_create(nome=curso_nome)

                    periodo = row.get("periodo", "").strip()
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
