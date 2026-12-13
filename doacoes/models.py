from django.core.validators import MinLengthValidator, MinValueValidator
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Sum
from django.db.models.signals import post_delete
from django.dispatch import receiver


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

    def total_entregue(self, excluir=None):
        itens = self.distribuicoes.exclude(pk=excluir)
        return itens.aggregate(total=Sum("quantidade"))["total"] or 0

    def clean(self):
        if self.pk and self.quantidade and self.quantidade < self.total_entregue():
            raise ValidationError({"quantidade": "Já foram entregues mais unidades que o valor informado."})

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk and not self._state.adding:
            atual = Doacao.objects.select_for_update().get(pk=self.pk)
            self.clean()
            total = atual.total_entregue()
            self.distribuida = total == self.quantidade if total else atual.distribuida
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {"distribuida"}
        super().save(*args, **kwargs)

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


    def clean(self):
        if not self.doacao_id or not self.quantidade:
            return
        if self.pk and Distribuicao.objects.filter(pk=self.pk).exclude(doacao_id=self.doacao_id).exists():
            raise ValidationError({"doacao": "Exclua e recrie a distribuição para trocar o lote."})
        lote = Doacao.objects.filter(pk=self.doacao_id).first()
        if lote is None:
            raise ValidationError({"doacao": "Doação inexistente."})
        if lote.distribuida and not self.pk:
            raise ValidationError({"doacao": "Esta doação já foi distribuída."})
        if self.quantidade + lote.total_entregue(excluir=self.pk) > lote.quantidade:
            raise ValidationError({"quantidade": "A quantidade supera o saldo do lote."})

    @transaction.atomic
    def save(self, *args, **kwargs):
        # Serializa retiradas concorrentes do mesmo lote.
        lote = Doacao.objects.select_for_update().get(pk=self.doacao_id)
        self.clean()
        super().save(*args, **kwargs)
        Doacao.objects.filter(pk=lote.pk).update(distribuida=lote.total_entregue() == lote.quantidade)


@receiver(post_delete, sender=Distribuicao)
def reabrir_lote(sender, instance, using, **kwargs):
    # Também cobre a exclusão em massa do admin.
    Doacao.objects.using(using).filter(pk=instance.doacao_id).update(distribuida=False)
