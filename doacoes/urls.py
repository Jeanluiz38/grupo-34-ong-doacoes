from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import DoacaoViewSet, resumo

router = DefaultRouter()
router.register("doacoes", DoacaoViewSet, basename="doacao")

urlpatterns = [
    path("doacoes/resumo/", resumo, name="doacao-resumo"),
    *router.urls,
]
