from django.db import models


class Fatec(models.Model):
    nome = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.nome


class Curso(models.Model):
    nome = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.nome


class Demanda(models.Model):
    fatec = models.ForeignKey(Fatec, on_delete=models.CASCADE, related_name="demandas")
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name="demandas")
    ano = models.IntegerField()
    semestre = models.IntegerField()
    periodo = models.CharField(max_length=50)  # Ex: Manhã, Tarde, Noite, Integral
    vagas = models.IntegerField()
    inscritos = models.IntegerField()
    demanda = models.FloatField()

    class Meta:
        unique_together = ("fatec", "curso", "ano", "semestre", "periodo")

    def __str__(self):
        return f"{self.fatec.nome} - {self.curso.nome} ({self.ano}/{self.semestre})"


class NotaCorte(models.Model):
    fatec = models.ForeignKey(
        Fatec, on_delete=models.CASCADE, related_name="notas_de_corte"
    )
    curso = models.ForeignKey(
        Curso, on_delete=models.CASCADE, related_name="notas_de_corte"
    )
    ano = models.IntegerField()
    semestre = models.IntegerField()
    periodo = models.CharField(max_length=50)

    posicao = models.IntegerField(help_text="Posição do classificado")
    nota = models.FloatField()

    codigo_curso = models.CharField(max_length=50, null=True, blank=True)
    acoes_afirmativas = models.BooleanField(default=False, help_text="Afrodescendente")
    escola_publica = models.BooleanField(
        default=False, help_text="Ingressante de Escola Pública"
    )

    def __str__(self):
        return f"{self.curso.nome} na {self.fatec.nome} - Nota: {self.nota}"
