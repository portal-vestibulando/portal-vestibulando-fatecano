from django.db import models
from django.db.models import Sum, Avg


class Fatec(models.Model):
    nome = models.CharField(max_length=255, unique=True)
    codigo_unidade = models.CharField(max_length=10, unique=True, null=True, blank=True)
    cidade = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.nome


class Curso(models.Model):
    nome = models.CharField(max_length=255, unique=True)  # nome canônico atual

    def __str__(self):
        return self.nome


class CursoAlias(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name="aliases")
    nome_original = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return f"{self.nome_original} → {self.curso.nome}"


class CursoFatec(models.Model):
    fatec = models.ForeignKey(Fatec, on_delete=models.CASCADE, related_name="cursos")
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name="fatecs")
    codigo_curso = models.CharField(max_length=20, unique=True, null=True, blank=True)
    periodo = models.CharField(max_length=20)  # Manhã, Tarde, Noite, Integral, EaD
    ativo = models.BooleanField(default=True)

    class Meta:
        unique_together = ("fatec", "curso", "periodo")

    def __str__(self):
        return f"{self.curso.nome} — {self.fatec.nome} ({self.periodo})"


class DemandaQuerySet(models.QuerySet):
    def stats_por_ano(self):
        return self.values("ano").annotate(
            total_vagas=Sum("vagas"),
            total_inscritos=Sum("inscritos"),
            media_demanda=Avg("demanda"),
        ).order_by("ano")

    def stats_ultimo_semestre(self):
        """Agrega vagas/inscritos/demanda do período mais recente (ano+semestre)."""
        ultimo = self.order_by("-ano", "-semestre").values("ano", "semestre").first()
        if not ultimo:
            return None
        agg = self.filter(ano=ultimo["ano"], semestre=ultimo["semestre"]).aggregate(
            total_vagas=Sum("vagas"),
            total_inscritos=Sum("inscritos"),
            media_demanda=Avg("demanda"),
        )
        agg["ano"] = ultimo["ano"]
        agg["semestre"] = ultimo["semestre"]
        return agg

    def top_cursos(self, ano, semestre, limit=10):
        return self.filter(ano=ano, semestre=semestre).select_related(
            "curso_fatec__curso", "curso_fatec__fatec"
        ).order_by("-demanda")[:limit]

    def top_fatecs(self, ano, semestre, limit=10):
        return self.filter(ano=ano, semestre=semestre).values(
            "curso_fatec__fatec__id", "curso_fatec__fatec__nome"
        ).annotate(
            media_demanda=Avg("demanda")
        ).order_by("-media_demanda")[:limit]


class Demanda(models.Model):
    curso_fatec = models.ForeignKey(
        CursoFatec, on_delete=models.CASCADE, related_name="demandas"
    )
    ano = models.IntegerField()
    semestre = models.IntegerField()
    vagas = models.IntegerField()
    inscritos = models.IntegerField()
    demanda = models.FloatField()

    objects = DemandaQuerySet.as_manager()

    class Meta:
        unique_together = ("curso_fatec", "ano", "semestre")

    def __str__(self):
        return f"{self.curso_fatec} ({self.ano}/{self.semestre})"


class NotaCorteQuerySet(models.QuerySet):
    def comparacao_atual(self, ano, semestre, selected_fatec=None, limit=10):
        qs = self.filter(ano=ano, semestre=semestre)
        if selected_fatec:
            return qs.filter(curso_fatec__fatec=selected_fatec).values(
                "curso_fatec__curso__nome", "curso_fatec__periodo"
            ).annotate(media_nota=Avg("nota")).order_by("-media_nota")[:limit]

        return qs.values("curso_fatec__fatec__nome").annotate(
            media_nota=Avg("nota")
        ).order_by("-media_nota")[:limit]


class NotaCorte(models.Model):
    curso_fatec = models.ForeignKey(
        CursoFatec, on_delete=models.CASCADE, related_name="notas_de_corte"
    )
    ano = models.IntegerField()
    semestre = models.IntegerField()
    posicao = models.IntegerField()
    situacao = models.CharField(max_length=20, default="Classificado")
    nota = models.FloatField()
    afro = models.BooleanField(default=False)
    escola_publica = models.BooleanField(default=False)

    objects = NotaCorteQuerySet.as_manager()

    class Meta:
        unique_together = ("curso_fatec", "ano", "semestre", "posicao")

    def __str__(self):
        return f"{self.curso_fatec} — #{self.posicao} ({self.nota})"