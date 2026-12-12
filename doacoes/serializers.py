from django.shortcuts import get_object_or_404
from rest_framework import serializers

from .models import Beneficiario, Distribuicao, Doacao, Doador


class DoadorSerializer(serializers.ModelSerializer):
    """Serializa o modelo Doador."""

    class Meta:
        model = Doador
        fields = ("id", "nome", "email", "telefone", "endereco")
        read_only_fields = ("id",)


class BeneficiarioSerializer(serializers.ModelSerializer):
    """Serializa o modelo Beneficiario."""

    class Meta:
        model = Beneficiario
        fields = ("id", "nome", "codigo", "telefone", "endereco")
        read_only_fields = ("id",)


class DoacaoSerializer(serializers.ModelSerializer):
    """Serializa o modelo Doacao e aplica as regras de validação da API."""

    doador = serializers.PrimaryKeyRelatedField(
        queryset=Doador.objects.all(),
        error_messages={
            "does_not_exist": "O doador informado não existe.",
            "incorrect_type": "Informe um ID numérico válido para o doador.",
        },
    )
    descricao = serializers.CharField(
        min_length=5,
        error_messages={"min_length": "A descrição deve ter pelo menos 5 caracteres."},
    )

    class Meta:
        model = Doacao
        fields = (
            "id", "doador", "doador_nome", "tipo", "descricao",
            "quantidade", "data_recebimento", "distribuida",
        )
        read_only_fields = ("id", "doador_nome", "distribuida")
        extra_kwargs = {
            "quantidade": {
                "min_value": 1,
                "error_messages": {"min_value": "A quantidade deve ser maior que zero."},
            },
        }

    def create(self, validated_data):
        validated_data["doador_nome"] = validated_data["doador"].nome
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # Grava só os campos editáveis enviados, inclusive se a doação foi distribuída
        # entre a leitura do registro e este PUT ou PATCH.
        if "doador" in validated_data:
            validated_data["doador_nome"] = validated_data["doador"].nome
        doacao = Doacao.objects.filter(pk=instance.pk)
        if validated_data:
            doacao.update(**validated_data)
        return get_object_or_404(doacao)


class DistribuicaoSerializer(serializers.ModelSerializer):
    """Serializa o modelo Distribuicao e valida os vínculos de doação e beneficiário."""

    doacao = serializers.PrimaryKeyRelatedField(
        queryset=Doacao.objects.all(),
        error_messages={
            "does_not_exist": "A doação informada não existe.",
            "incorrect_type": "Informe um ID numérico válido para a doação.",
        },
    )
    beneficiario = serializers.PrimaryKeyRelatedField(
        queryset=Beneficiario.objects.all(),
        error_messages={
            "does_not_exist": "O beneficiário informado não existe.",
            "incorrect_type": "Informe um ID numérico válido para o beneficiário.",
        },
    )

    class Meta:
        model = Distribuicao
        fields = (
            "id", "doacao", "beneficiario", "data_distribuicao",
            "quantidade", "responsavel", "observacao",
        )
        read_only_fields = ("id",)
        extra_kwargs = {
            "quantidade": {
                "min_value": 1,
                "error_messages": {"min_value": "A quantidade deve ser maior que zero."},
            },
        }


class FiltrosDoacaoSerializer(serializers.Serializer):
    """Valida os parâmetros de filtro (doador, tipo e distribuida) na query string."""

    doador = serializers.IntegerField(
        min_value=1,
        required=False,
        error_messages={
            "invalid": "Informe um ID numérico válido para o filtro doador.",
            "min_value": "O ID do doador deve ser maior que zero.",
        },
    )
    tipo = serializers.ChoiceField(
        choices=Doacao.Tipo.choices,
        required=False,
        error_messages={"invalid_choice": "Escolha alimento, roupa, higiene ou outro."},
    )
    distribuida = serializers.BooleanField(
        required=False,
        error_messages={"invalid": "Informe true ou false para o filtro distribuida."},
    )