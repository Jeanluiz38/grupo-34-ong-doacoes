from rest_framework.test import APITestCase

from doacoes.models import Doacao


class EstoqueTest(APITestCase):
    def criar(self, recurso, **dados):
        resposta = self.client.post(f"/api/{recurso}/", dados, format="json")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        return resposta.data["id"]

    def setUp(self):
        self.doador = self.criar("doadores", nome="Mercado")
        self.ben = self.criar("beneficiarios", nome="Ana", codigo="B01")
        self.dados = dict(doador=self.doador, tipo="roupa", descricao="Camisas",
                          quantidade=5, data_recebimento="2026-12-01")
        self.lote = self.criar("doacoes", **self.dados)
        self.url = f"/api/doacoes/{self.lote}/"
        self.entrega = dict(doacao=self.lote, beneficiario=self.ben, quantidade=3,
                            data_distribuicao="2026-12-02", responsavel="Equipe A")

    def test_filtro_e_nome_atual_do_doador(self):
        outro = self.criar("doadores", nome="Loja")
        self.criar("doacoes", **{**self.dados, "doador": outro})
        self.client.patch(f"/api/doadores/{self.doador}/", {"nome": "Feira"})
        itens = self.client.get("/api/doacoes/", {"doador": self.doador, "tipo": "roupa"}).data
        self.assertEqual([(d["id"], d["doador_nome"]) for d in itens], [(self.lote, "Feira")])
        self.assertEqual(self.client.get("/api/doacoes/?doador=abc").status_code, 400)

    def test_referencias_invalidas(self):
        for rota, dados, campo in [("doacoes", self.dados, "doador"),
                                   ("distribuicoes", self.entrega, "beneficiario"),
                                   ("distribuicoes", self.entrega, "doacao")]:
            resposta = self.client.post(f"/api/{rota}/", {**dados, campo: 99999})
            self.assertEqual(resposta.status_code, 400)
            self.assertIn(campo, resposta.data)

    def test_protecao_das_tres_chaves(self):
        self.criar("distribuicoes", **self.entrega)
        for url in (self.url, f"/api/doadores/{self.doador}/", f"/api/beneficiarios/{self.ben}/"):
            resposta = self.client.delete(url)
            self.assertEqual(resposta.status_code, 409)
            self.assertIn("detail", resposta.data)

    def test_saldo_parcial_edicao_e_exclusao(self):
        self.criar("distribuicoes", **self.entrega)
        self.assertEqual(self.client.post(self.url + "distribuir/").status_code, 409)
        self.assertEqual(self.client.post("/api/distribuicoes/", self.entrega).status_code, 400)
        self.assertEqual(self.client.patch(self.url, {"quantidade": 2}).status_code, 400)
        segunda = self.criar("distribuicoes", **{**self.entrega, "quantidade": 2})
        url = f"/api/distribuicoes/{segunda}/"
        self.assertTrue(self.client.get(self.url).data["distribuida"])
        self.assertEqual(self.client.patch(url, {"quantidade": 1}).status_code, 200)
        self.assertFalse(self.client.get(self.url).data["distribuida"])
        self.assertTrue(self.client.patch(self.url, {"quantidade": 4}).data["distribuida"])
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Doacao.objects.get(pk=self.lote).distribuida)

    def test_lote_encerrado_nao_permite_nova_retirada(self):
        self.assertEqual(self.client.post(self.url + "distribuir/").status_code, 200)
        self.assertEqual(self.client.post("/api/distribuicoes/", self.entrega).status_code, 400)
