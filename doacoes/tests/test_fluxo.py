from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doacoes.models import Doacao, Doador
from doacoes.serializers import DoacaoSerializer


class FluxoDoacoesTest(APITestCase):
    def setUp(self):
        self.lista = reverse("doacao-list")
        doador = Doador.objects.create(nome="Campanha do Bairro")
        self.lote = {
            "doador": doador.pk,
            "tipo": "alimento",
            "descricao": "Pacotes de arroz",
            "quantidade": 10,
            "data_recebimento": "2026-11-29",
        }
        self.lote_orm = {**self.lote, "doador": doador}


    def test_crud_do_recebimento_ate_a_exclusao(self):
        resposta = self.client.post(self.lista, self.lote, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertIs(resposta.data["distribuida"], False)
        detalhe = reverse("doacao-detail", args=[resposta.data["id"]])

        self.assertEqual(len(self.client.get(self.lista).data), 1)
        self.assertEqual(self.client.get(detalhe).data["descricao"], "Pacotes de arroz")

        substituta = {**self.lote, "descricao": "Pacotes de feijão", "quantidade": 12}
        resposta = self.client.put(detalhe, substituta, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["descricao"], "Pacotes de feijão")

        resposta = self.client.patch(detalhe, {"quantidade": 8}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["quantidade"], 8)

        self.assertEqual(self.client.delete(detalhe).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(detalhe).status_code, status.HTTP_404_NOT_FOUND)


    def test_descricao_curta_e_quantidade_zero(self):
        dados = {**self.lote, "descricao": "abc", "quantidade": 0}
        resposta = self.client.post(self.lista, dados, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(resposta.data["quantidade"], ["A quantidade deve ser maior que zero."])
        self.assertEqual(resposta.data["descricao"], ["A descrição deve ter pelo menos 5 caracteres."])
        self.assertFalse(Doacao.objects.exists())


    def test_dois_lotes_com_distribuicao_filtro_e_resumo(self):
        resumo = reverse("doacao-resumo")
        self.assertEqual(self.client.get(resumo).data, {"total": 0, "pendentes": 0, "distribuidas": 0})

        arroz = Doacao.objects.create(**self.lote_orm)
        Doacao.objects.create(**{**self.lote_orm, "tipo": "roupa", "descricao": "Casacos infantis"})
        distribuir = reverse("doacao-distribuir", args=[arroz.pk])
        resposta = self.client.post(distribuir)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data, {"id": arroz.pk, "distribuida": True})
        self.assertEqual(self.client.post(distribuir).status_code, status.HTTP_409_CONFLICT)

        saidas = self.client.get(self.lista, {"tipo": "alimento", "distribuida": "true"})
        self.assertEqual([item["id"] for item in saidas.data], [arroz.pk])
        self.assertEqual(self.client.get(resumo).data, {"total": 2, "pendentes": 1, "distribuidas": 1})


    def test_edicao_iniciada_antes_da_distribuicao_preserva_o_estado(self):
        doacao = Doacao.objects.create(**self.lote_orm)
        edicao = DoacaoSerializer(doacao, data={"quantidade": 3}, partial=True)
        self.assertTrue(edicao.is_valid(), edicao.errors)
        self.client.post(reverse("doacao-distribuir", args=[doacao.pk]))
        atualizada = edicao.save()
        self.assertTrue(atualizada.distribuida)
        self.assertEqual(atualizada.quantidade, 3)


    def test_admin_lista_doacoes_para_o_superusuario_de_teste(self):
        usuario = get_user_model().objects.create_superuser(username="gestor-teste", password=None)
        self.client.force_login(usuario)
        Doacao.objects.create(**self.lote_orm)
        resposta = self.client.get(reverse("admin:doacoes_doacao_changelist"))
        self.assertContains(resposta, "Campanha do Bairro")


    def test_busca_e_ordenacao_das_doacoes(self):
        Doacao.objects.create(**{**self.lote_orm, "descricao": "Cesta basica", "quantidade": 5})
        Doacao.objects.create(**{**self.lote_orm, "descricao": "Agasalhos de inverno", "quantidade": 20})

        busca = self.client.get(self.lista, {"search": "Agasalhos"})
        self.assertEqual(busca.status_code, status.HTTP_200_OK)
        self.assertEqual(len(busca.data), 1)
        self.assertEqual(busca.data[0]["descricao"], "Agasalhos de inverno")

        ordenacao = self.client.get(self.lista, {"ordering": "-quantidade"})
        self.assertEqual(ordenacao.status_code, status.HTTP_200_OK)
        self.assertEqual([item["quantidade"] for item in ordenacao.data], [20, 5])

    def test_filtro_invalido_e_metodo_nao_permitido(self):
        filtro_invalido = self.client.get(self.lista, {"tipo": "inexistente"})
        self.assertEqual(filtro_invalido.status_code, status.HTTP_400_BAD_REQUEST)

        doacao = Doacao.objects.create(**self.lote_orm)
        detalhe = reverse("doacao-detail", args=[doacao.pk])
        metodo_invalido = self.client.post(detalhe)
        self.assertEqual(metodo_invalido.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_rejeita_descricao_apenas_com_espacos(self):
        dados = {**self.lote, "descricao": "     "}
        resposta = self.client.post(self.lista, dados, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("descricao", resposta.data)

    def test_rejeita_quantidade_negativa(self):
        dados = {**self.lote, "quantidade": -3}
        resposta = self.client.post(self.lista, dados, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("quantidade", resposta.data)

    def test_rota_resumo_nao_aceita_post(self):
        resumo = reverse("doacao-resumo")
        resposta = self.client.post(resumo, {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    #Métodos para testar filtros
    def test_distribuir_doacao_inexistente_retorna_404(self):
        resposta = self.client.post(reverse("doacao-distribuir", args=[9999]))
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_filtro_distribuida_invalido_retorna_400(self):
        resposta = self.client.get(self.lista, {"distribuida": "talvez"})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_campo_distribuida_ignorado_no_cadastro_e_edicao(self):
        criacao = self.client.post(
            self.lista,
            {**self.lote, "distribuida": True},
            format="json",
        )
        self.assertEqual(criacao.status_code, status.HTTP_201_CREATED)
        self.assertIs(criacao.data["distribuida"], False)

        detalhe = reverse("doacao-detail", args=[criacao.data["id"]])
        edicao = self.client.patch(detalhe, {"distribuida": True}, format="json")
        self.assertEqual(edicao.status_code, status.HTTP_200_OK)
        self.assertIs(edicao.data["distribuida"], False)
