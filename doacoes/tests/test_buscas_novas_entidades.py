from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doacoes.models import Beneficiario, Distribuicao, Doacao, Doador


class BuscasOrdenacoesNovasEntidadesTest(APITestCase):
    def setUp(self):
        self.doador_a = Doador.objects.create(nome="Alpha Comercio", email="alpha@ong.org")
        self.doador_b = Doador.objects.create(nome="Beta Alimentos", email="beta@ong.org")

        self.ben_a = Beneficiario.objects.create(nome="Zuleica Lima", codigo="BEN-010")
        self.ben_b = Beneficiario.objects.create(nome="Amanda Costa", codigo="BEN-005")

        self.doacao = Doacao.objects.create(
            doador=self.doador_b,
            doador_nome=self.doador_b.nome,
            tipo="alimento",
            descricao="Fardos de acucar",
            quantidade=30,
            data_recebimento="2026-12-10",
        )
        Distribuicao.objects.create(
            doacao=self.doacao,
            beneficiario=self.ben_a,
            data_distribuicao="2026-12-11",
            quantidade=10,
            responsavel="Equipe Norte",
        )
        Distribuicao.objects.create(
            doacao=self.doacao,
            beneficiario=self.ben_b,
            data_distribuicao="2026-12-12",
            quantidade=20,
            responsavel="Equipe Sul",
        )

    def test_busca_e_ordenacao_doadores(self):
        url = reverse("doador-list")
        busca = self.client.get(url, {"search": "Beta"})
        self.assertEqual(busca.status_code, status.HTTP_200_OK)
        self.assertEqual([item["nome"] for item in busca.data], ["Beta Alimentos"])

        ordenados = self.client.get(url, {"ordering": "-nome"})
        self.assertEqual([item["nome"] for item in ordenados.data], ["Beta Alimentos", "Alpha Comercio"])

    def test_busca_e_ordenacao_beneficiarios(self):
        url = reverse("beneficiario-list")
        busca = self.client.get(url, {"search": "BEN-005"})
        self.assertEqual(busca.status_code, status.HTTP_200_OK)
        self.assertEqual([item["nome"] for item in busca.data], ["Amanda Costa"])

        ordenados = self.client.get(url, {"ordering": "codigo"})
        self.assertEqual([item["codigo"] for item in ordenados.data], ["BEN-005", "BEN-010"])

    def test_busca_e_ordenacao_distribuicoes_e_doacoes_por_doador(self):
        url_dist = reverse("distribuicao-list")
        busca_dist = self.client.get(url_dist, {"search": "BEN-005"})
        self.assertEqual(busca_dist.status_code, status.HTTP_200_OK)
        self.assertEqual(len(busca_dist.data), 1)
        self.assertEqual(busca_dist.data[0]["responsavel"], "Equipe Sul")

        busca_doacao = self.client.get(reverse("doacao-list"), {"search": "Beta Alimentos"})
        self.assertEqual(busca_doacao.status_code, status.HTTP_200_OK)
        self.assertEqual(len(busca_doacao.data), 1)

    def test_detalhe_inexistente_novas_entidades_retorna_404(self):
        for rota in ("doador-detail", "beneficiario-detail", "distribuicao-detail"):
            resposta = self.client.get(reverse(rota, args=[99999]))
            self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)