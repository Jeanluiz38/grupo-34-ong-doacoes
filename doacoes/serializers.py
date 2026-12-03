from django.shortcuts import get_object_or_404
from rest_framework import serializers

from .models import Doacao


class DoacaoSerializer(serializers.ModelSerializer):
    """Serializa o modelo Doacao e aplica as regras de validação da API."""
    
    descricao = serializers.CharField(
        min_length=5,
        error_messages={"min_length": "A descrição deve ter pelo menos 5 caracteres."},
    )

    class Meta:
        model = Doacao
        fields = (
            "id", "doador_nome", "tipo", "descricao",
            "quantidade", "data_recebimento", "distribuida",
        )
        read_only_fields = ("id", "distribuida")
        extra_kwargs = {
            "quantidade": {
                "min_value": 1,
                "error_messages": {"min_value": "A quantidade deve ser maior que zero."},
            },
        }

    def update(self, instance, validated_data):
        # Grava só os campos editáveis enviados, inclusive se a doação foi distribuída
        # entre a leitura do registro e este PUT ou PATCH.
        doacao = Doacao.objects.filter(pk=instance.pk)
        if validated_data:
            doacao.update(**validated_data)
        return get_object_or_404(doacao)


class FiltrosDoacaoSerializer(serializers.Serializer):
    """Valida os parâmetros de filtro (tipo e distribuida) na query string."""

    tipo = serializers.ChoiceField(
        choices=Doacao.Tipo.choices,
        required=False,
        error_messages={"invalid_choice": "Escolha alimento, roupa, higiene ou outro."},
    )
    distribuida = serializers.BooleanField(
        required=False,
        error_messages={"invalid": "Informe true ou false para o filtro distribuida."},
    )
