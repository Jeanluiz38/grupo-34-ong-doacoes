from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models


class Doacao(models.Model):
    class Tipo(models.TextChoices):
        ALIMENTO = "alimento", "Alimento"
        ROUPA = "roupa", "Roupa"
        HIGIENE = "higiene", "Higiene"
        OUTRO = "outro", "Outro"

    doador_nome = models.CharField("nome do doador", max_length=120)
    tipo = models.CharField("tipo", max_length=10, choices=Tipo.choices)
    descricao = models.TextField("descrição", validators=[MinLengthValidator(5)])
    quantidade = models.PositiveIntegerField("quantidade", validators=[MinValueValidator(1)])
    data_recebimento = models.DateField("data de recebimento")
    distribuida = models.BooleanField("distribuída", default=False)

    class Meta:
        verbose_name = "doação"
        verbose_name_plural = "doações"
        ordering = ("-data_recebimento", "-id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantidade__gt=0),
                name="doacao_quantidade_positiva",
            ),
        ]

    def __str__(self):
        return f"{self.doador_nome} — {self.get_tipo_display()} ({self.quantidade})"
