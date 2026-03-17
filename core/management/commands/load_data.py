import os
import glob
import csv
from django.core.management.base import BaseCommand
from core.models import Fatec, Curso, CursoAlias, CursoFatec, Demanda, NotaCorte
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

    def resolver_curso(self, nome_bruto, nome_normalizado):
        """
        Resolve o nome normalizado para um Curso canônico.
        Registra tanto o nome normalizado quanto o bruto como CursoAlias,
        preservando o rastro completo de como os dados chegaram.
        """
        def registrar_aliases(curso):
            CursoAlias.objects.get_or_create(
                nome_original=nome_normalizado,
                defaults={"curso": curso}
            )
            # Só registra o bruto se for diferente do normalizado
            if nome_bruto != nome_normalizado:
                CursoAlias.objects.get_or_create(
                    nome_original=nome_bruto,
                    defaults={"curso": curso}
                )

        # Tenta nome canônico direto
        curso = Curso.objects.filter(nome=nome_normalizado).first()
        if curso:
            registrar_aliases(curso)
            return curso

        # Tenta pelo alias do nome normalizado
        alias = CursoAlias.objects.filter(nome_original=nome_normalizado).first()
        if alias:
            registrar_aliases(alias.curso)
            return alias.curso

        # Não achou — cria novo curso e registra os aliases
        curso = Curso.objects.create(nome=nome_normalizado)
        registrar_aliases(curso)
        return curso

    def resolver_curso_fatec(self, fatec, curso, periodo, codigo_curso=None):
        """
        Retorna o CursoFatec correspondente, criando se não existir.
        Se codigo_curso vier preenchido e o registro já existir sem código, atualiza.
        """
        curso_fatec, created = CursoFatec.objects.get_or_create(
            fatec=fatec,
            curso=curso,
            periodo=periodo,
            defaults={"codigo_curso": codigo_curso},
        )

        if not created and codigo_curso and not curso_fatec.codigo_curso:
            curso_fatec.codigo_curso = codigo_curso
            curso_fatec.save(update_fields=["codigo_curso"])

        return curso_fatec

    def handle(self, *args, **options):
        base_dir = settings.BASE_DIR
        demanda_dir = base_dir / "data" / "output_demanda"
        classificados_dir = base_dir / "data" / "output_classificados"

        ano_classificados = options["ano_classificados"]
        semestre_classificados = options["semestre_classificados"]

        # Filtro temporário: apenas Fatecs da região metropolitana
        metropolitana_path = base_dir / "data" / "metropolitana.txt"
        fatecs_permitidas = set()
        with open(metropolitana_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Formato: "Cidade - Fatec Nome - Subtítulo" → pega a parte após o primeiro " - "
                fatec_raw = line.split(" - ", 1)[1] if " - " in line else line
                fatecs_permitidas.add(normalize_fatec_name(fatec_raw))

        # ------------------------------------------------------------------ #
        #  DEMANDA                                                             #
        # ------------------------------------------------------------------ #
        self.stdout.write(self.style.NOTICE("Iniciando importação de Demanda..."))

        demanda_files = glob.glob(str(demanda_dir / "*.csv"))

        for file_path in demanda_files:
            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    fatec_nome_bruto = row["unidade_original"].strip()
                    curso_nome_bruto = row["curso"].strip()

                    fatec_nome = normalize_fatec_name(fatec_nome_bruto)
                    if fatec_nome not in fatecs_permitidas:
                        continue

                    curso_nome = normalize_curso_name(curso_nome_bruto)
                    periodo = row.get("periodo", "").strip().title()

                    fatec, _ = Fatec.objects.get_or_create(nome=fatec_nome)
                    curso = self.resolver_curso(curso_nome_bruto, curso_nome)
                    curso_fatec = self.resolver_curso_fatec(fatec, curso, periodo)

                    Demanda.objects.update_or_create(
                        curso_fatec=curso_fatec,
                        ano=self.parse_int(row.get("ano")),
                        semestre=self.parse_int(row.get("semestre")),
                        defaults={
                            "vagas": self.parse_int(row.get("vagas")),
                            "inscritos": self.parse_int(row.get("inscritos")),
                            "demanda": self.parse_float(row.get("demanda")),
                        },
                    )

        self.stdout.write(self.style.SUCCESS("Importação de Demanda concluída!"))

        # ------------------------------------------------------------------ #
        #  CLASSIFICADOS                                                       #
        # ------------------------------------------------------------------ #
        self.stdout.write(
            self.style.NOTICE(
                f"Iniciando importação de Classificados "
                f"({ano_classificados}/{semestre_classificados})..."
            )
        )

        classificados_files = glob.glob(str(classificados_dir / "*.csv"))

        for file_path in classificados_files:
            filename = os.path.basename(file_path)

            nome_extraido_raw = filename.replace(".csv", "").strip()
            if " - " in nome_extraido_raw:
                nome_extraido_raw = nome_extraido_raw.split(" - ", 1)[1].strip()

            fatec_nome = normalize_fatec_name(nome_extraido_raw)
            if fatec_nome not in fatecs_permitidas:
                continue

            fatec, _ = Fatec.objects.get_or_create(nome=fatec_nome)

            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    curso_nome_bruto = row.get("curso", "").strip()
                    if not curso_nome_bruto:
                        continue

                    curso_nome = normalize_curso_name(curso_nome_bruto)
                    periodo = row.get("periodo", "").strip().title()
                    codigo_curso = row.get("codigo_curso", "").strip() or None

                    curso = self.resolver_curso(curso_nome_bruto, curso_nome)
                    curso_fatec = self.resolver_curso_fatec(
                        fatec, curso, periodo, codigo_curso
                    )

                    NotaCorte.objects.update_or_create(
                        curso_fatec=curso_fatec,
                        ano=ano_classificados,
                        semestre=semestre_classificados,
                        posicao=self.parse_int(row.get("posição")),
                        defaults={
                            "situacao": row.get("situacao", "Classificado").strip().capitalize(),
                            "nota": self.parse_float(row.get("nota")),
                            "afro": str(row.get("ações afirmativas", "")).strip().upper() == "SIM",
                            "escola_publica": str(row.get("escola publica", "")).strip().upper() == "SIM",
                        },
                    )

        self.stdout.write(self.style.SUCCESS("Importação Completa!"))