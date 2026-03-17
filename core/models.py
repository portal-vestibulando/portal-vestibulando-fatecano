from django.db import models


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


class Demanda(models.Model):
    curso_fatec = models.ForeignKey(
        CursoFatec, on_delete=models.CASCADE, related_name="demandas"
    )
    ano = models.IntegerField()
    semestre = models.IntegerField()
    vagas = models.IntegerField()
    inscritos = models.IntegerField()
    demanda = models.FloatField()

    class Meta:
        unique_together = ("curso_fatec", "ano", "semestre")

    def __str__(self):
        return f"{self.curso_fatec} ({self.ano}/{self.semestre})"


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

    class Meta:
        unique_together = ("curso_fatec", "ano", "semestre", "posicao")

    def __str__(self):
        return f"{self.curso_fatec} — #{self.posicao} ({self.nota})"