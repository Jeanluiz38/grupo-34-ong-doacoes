from rest_framework import filters, status, viewsets

from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Doacao
from .serializers import DoacaoSerializer, FiltrosDoacaoSerializer


class DoacaoViewSet(viewsets.ModelViewSet):
    queryset = Doacao.objects.all()
    serializer_class = DoacaoSerializer

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["doador_nome", "descricao"]
    ordering_fields = ["quantidade", "data_recebimento", "doador_nome"]

    def get_queryset(self):
        doacoes = super().get_queryset()
        if self.action == "list":
            filtros = FiltrosDoacaoSerializer(data=self.request.query_params.dict())
            filtros.is_valid(raise_exception=True)
            doacoes = doacoes.filter(**filtros.validated_data)
        return doacoes

    @action(detail=True, methods=["post"])
    def distribuir(self, request, pk=None):
        doacao = self.get_object()
        # A condição e a atualização ocorrem na mesma instrução SQL.
        alteradas = Doacao.objects.filter(pk=doacao.pk, distribuida=False).update(distribuida=True)
        if alteradas:
            return Response({"id": doacao.pk, "distribuida": True})

        self.get_object()  # Devolve 404 se o registro foi excluído durante a requisição.
        return Response(
            {"detail": "Esta doação já foi distribuída."},
            status=status.HTTP_409_CONFLICT,
        )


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
