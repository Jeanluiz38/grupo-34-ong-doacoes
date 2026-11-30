from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Doacao",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("doador_nome", models.CharField(max_length=120, verbose_name="nome do doador")),
                (
                    "tipo",
                    models.CharField(
                        choices=[
                            ("alimento", "Alimento"),
                            ("roupa", "Roupa"),
                            ("higiene", "Higiene"),
                            ("outro", "Outro"),
                        ],
                        max_length=10,
                        verbose_name="tipo",
                    ),
                ),
                (
                    "descricao",
                    models.TextField(validators=[MinLengthValidator(5)], verbose_name="descrição"),
                ),
                (
                    "quantidade",
                    models.PositiveIntegerField(
                        validators=[MinValueValidator(1)], verbose_name="quantidade",
                    ),
                ),
                ("data_recebimento", models.DateField(verbose_name="data de recebimento")),
                ("distribuida", models.BooleanField(default=False, verbose_name="distribuída")),
            ],
            options={
                "verbose_name": "doação",
                "verbose_name_plural": "doações",
                "ordering": ("-data_recebimento", "-id"),
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(quantidade__gt=0),
                        name="doacao_quantidade_positiva",
                    ),
                ],
            },
        ),
    ]
