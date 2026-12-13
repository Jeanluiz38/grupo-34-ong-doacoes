from rest_framework import filters, status, viewsets

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.db.models import Count, ProtectedError, Q
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Beneficiario, Distribuicao, Doacao, Doador
from .serializers import (
    BeneficiarioSerializer,
    DistribuicaoSerializer,
    DoacaoSerializer,
    DoadorSerializer,
    FiltrosDoacaoSerializer,
)


class ProtecaoExclusaoMixin:
    """Converte ProtectedError na exclusão em resposta HTTP 409 Conflict."""

    mensagem_conflito = "Não é possível excluir este registro porque ele está em uso."

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {"detail": self.mensagem_conflito},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DoadorViewSet(ProtecaoExclusaoMixin, viewsets.ModelViewSet):
    queryset = Doador.objects.all()
    serializer_class = DoadorSerializer
    mensagem_conflito = "Não é possível excluir este doador pois existem doações vinculadas a ele."

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "email", "telefone"]
    ordering_fields = ["nome", "id"]


class BeneficiarioViewSet(ProtecaoExclusaoMixin, viewsets.ModelViewSet):
    queryset = Beneficiario.objects.all()
    serializer_class = BeneficiarioSerializer
    mensagem_conflito = "Não é possível excluir este beneficiário pois existem distribuições vinculadas a ele."

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "codigo", "telefone"]
    ordering_fields = ["nome", "codigo", "id"]


class DoacaoViewSet(ProtecaoExclusaoMixin, viewsets.ModelViewSet):
    queryset = Doacao.objects.select_related("doador").all()
    serializer_class = DoacaoSerializer
    mensagem_conflito = "Não é possível excluir esta doação pois existem distribuições vinculadas a ela."

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["doador__nome", "descricao"]
    ordering_fields = ["quantidade", "data_recebimento", "doador__nome"]

    def get_queryset(self):
        doacoes = super().get_queryset()
        if self.action == "list":
            filtros = FiltrosDoacaoSerializer(data=self.request.query_params.dict())
            filtros.is_valid(raise_exception=True)
            dados = filtros.validated_data.copy()
            doador_id = dados.pop("doador", None)
            if doador_id is not None:
                doacoes = doacoes.filter(doador_id=doador_id)
            doacoes = doacoes.filter(**dados)
        return doacoes

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def distribuir(self, request, pk=None):
        doacao = get_object_or_404(Doacao.objects.select_for_update(), pk=pk)
        if doacao.distribuida or doacao.distribuicoes.exists():
            motivo = ("Esta doação já foi distribuída." if doacao.distribuida else
                      "Lote parcialmente distribuído. Registre o saldo em /api/distribuicoes/.")
            return Response({"detail": motivo}, status=status.HTTP_409_CONFLICT)
        Doacao.objects.filter(pk=doacao.pk).update(distribuida=True)
        return Response({"id": doacao.pk, "distribuida": True})


class DistribuicaoViewSet(viewsets.ModelViewSet):
    queryset = Distribuicao.objects.select_related("doacao", "beneficiario").all()
    serializer_class = DistribuicaoSerializer

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["responsavel", "observacao", "beneficiario__nome", "beneficiario__codigo"]
    ordering_fields = ["data_distribuicao", "quantidade", "id"]


@api_view(["GET"])
def resumo(request):
    totais = Doacao.objects.aggregate(
        total=Count("pk"),
        distribuidas=Count("pk", filter=Q(distribuida=True)),
    )
    return Response({
        "total": totais["total"],
        "pendentes": totais["total"] - totais["distribuidas"],
        "distribuidas": totais["distribuidas"],
    })
