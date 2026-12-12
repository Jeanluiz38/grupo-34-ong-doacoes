from django.core.validators import MinValueValidator
from django.db import migrations, models
import django.db.models.deletion


def vincular_doadores_legados(apps, schema_editor):
    Doador = apps.get_model("doacoes", "Doador")
    Doacao = apps.get_model("doacoes", "Doacao")
    alias = schema_editor.connection.alias
    # Nomes iguais não comprovam que duas pessoas são o mesmo doador.
    for doacao in Doacao.objects.using(alias).filter(doador__isnull=True).iterator():
        doador = Doador.objects.using(alias).create(nome=doacao.doador_nome)
        Doacao.objects.using(alias).filter(pk=doacao.pk).update(doador_id=doador.pk)


class Migration(migrations.Migration):
    dependencies = [("doacoes", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="Doador",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=120)),
                ("email", models.EmailField(blank=True, max_length=254, null=True, unique=True)),
                ("telefone", models.CharField(blank=True, max_length=20)),
                ("endereco", models.CharField(blank=True, max_length=200)),
            ],
            options={"verbose_name": "doador", "verbose_name_plural": "doadores", "ordering": ("nome", "id")},
        ),
        migrations.CreateModel(
            name="Beneficiario",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=120)),
                ("codigo", models.CharField(max_length=30, unique=True)),
                ("telefone", models.CharField(blank=True, max_length=20)),
                ("endereco", models.CharField(blank=True, max_length=200)),
            ],
            options={"verbose_name": "beneficiário", "verbose_name_plural": "beneficiários", "ordering": ("nome", "id")},
        ),
        migrations.AddField(
            model_name="doacao",
            name="doador",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="doacoes", to="doacoes.doador"),
        ),
        migrations.RunPython(vincular_doadores_legados, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="doacao",
            name="doador",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="doacoes", to="doacoes.doador"),
        ),
        migrations.CreateModel(
            name="Distribuicao",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("data_distribuicao", models.DateField()),
                ("quantidade", models.PositiveIntegerField(validators=[MinValueValidator(1)])),
                ("responsavel", models.CharField(max_length=120)),
                ("observacao", models.TextField(blank=True)),
                ("doacao", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="distribuicoes", to="doacoes.doacao")),
                ("beneficiario", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="distribuicoes", to="doacoes.beneficiario")),
            ],
            options={
                "verbose_name": "distribuição",
                "verbose_name_plural": "distribuições",
                "ordering": ("-data_distribuicao", "-id"),
                "constraints": [
                    models.CheckConstraint(condition=models.Q(quantidade__gt=0), name="distribuicao_quantidade_positiva"),
                ],
            },
        ),
    ]
