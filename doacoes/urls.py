from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    BeneficiarioViewSet,
    DistribuicaoViewSet,
    DoacaoViewSet,
    DoadorViewSet,
    resumo,
)

router = DefaultRouter()
router.register("doacoes", DoacaoViewSet, basename="doacao")
router.register("doadores", DoadorViewSet, basename="doador")
router.register("beneficiarios", BeneficiarioViewSet, basename="beneficiario")
router.register("distribuicoes", DistribuicaoViewSet, basename="distribuicao")

urlpatterns = [
    path("doacoes/resumo/", resumo, name="doacao-resumo"),
    *router.urls,
]