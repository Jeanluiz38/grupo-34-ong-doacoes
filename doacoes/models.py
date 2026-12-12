from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models


class Doador(models.Model):
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True, null=True, blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    endereco = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "doador"
        verbose_name_plural = "doadores"
        ordering = ("nome", "id")

    def __str__(self):
        return self.nome


class Beneficiario(models.Model):
    nome = models.CharField(max_length=120)
    codigo = models.CharField(max_length=30, unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    endereco = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "beneficiário"
        verbose_name_plural = "beneficiários"
        ordering = ("nome", "id")

    def __str__(self):
        return f"{self.codigo} - {self.nome}"


class Doacao(models.Model):
    class Tipo(models.TextChoices):
        ALIMENTO = "alimento", "Alimento"
        ROUPA = "roupa", "Roupa"
        HIGIENE = "higiene", "Higiene"
        OUTRO = "outro", "Outro"

    doador = models.ForeignKey(
        Doador, on_delete=models.PROTECT, related_name="doacoes",
    )
    # Campo legado mantido até a adaptação da API da Entrega 2.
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
        return f"{self.doador} — {self.get_tipo_display()} ({self.quantidade})"


class Distribuicao(models.Model):
    doacao = models.ForeignKey(
        Doacao, on_delete=models.PROTECT, related_name="distribuicoes",
    )
    beneficiario = models.ForeignKey(
        Beneficiario, on_delete=models.PROTECT, related_name="distribuicoes",
    )
    data_distribuicao = models.DateField()
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    responsavel = models.CharField(max_length=120)
    observacao = models.TextField(blank=True)

    class Meta:
        verbose_name = "distribuição"
        verbose_name_plural = "distribuições"
        ordering = ("-data_distribuicao", "-id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantidade__gt=0),
                name="distribuicao_quantidade_positiva",
            ),
        ]

    def __str__(self):
        return f"Doação {self.doacao_id} - {self.beneficiario} ({self.quantidade})"
