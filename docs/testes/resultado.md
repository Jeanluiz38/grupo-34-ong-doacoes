# Evidências dos testes da API de doações

No dia 02/12/2026, a coleção foi executada duas vezes pelo Newman 6.2.3 contra um servidor HTTP local com Python 3.12.16, Django 5.2.20, Django REST Framework 3.16.1 e SQLite.
A primeira execução começou com o banco vazio. A segunda começou com um lote de higiene já cadastrado. Esse lote conservou seus dados e sua quantidade após a execução.

## Resultado geral

| Condição inicial | Requisições concluídas | Verificações aprovadas | Falhas |
|---|---:|---:|---:|
| Banco vazio | 23 | 46 | 0 |
| Um lote de higiene já cadastrado | 23 | 46 | 0 |

## Respostas HTTP observadas

Os dois cenários retornaram os mesmos códigos para as 23 requisições. Cada requisição tem uma verificação do status e outra sobre os dados, a mensagem ou o corpo da resposta.

| Requisição da coleção | Método | HTTP esperado | HTTP obtido |
|---|---|---:|---:|
| Registrar o saldo inicial | `GET` | 200 | 200 |
| Cadastrar um lote de alimentos | `POST` | 201 | 201 |
| Cadastrar roupa no limite mínimo de descrição e quantidade | `POST` | 201 | 201 |
| Listar as doações | `GET` | 200 | 200 |
| Consultar o alimento pelo ID | `GET` | 200 | 200 |
| Substituir os dados do alimento | `PUT` | 200 | 200 |
| Alterar apenas a quantidade | `PATCH` | 200 | 200 |
| Filtrar apenas roupas | `GET` | 200 | 200 |
| Buscar o doador e ordenar por quantidade decrescente | `GET` | 200 | 200 |
| Conferir o estoque antes da distribuição | `GET` | 200 | 200 |
| Distribuir o lote de alimentos | `POST` | 200 | 200 |
| Tentar distribuir o mesmo lote pela segunda vez | `POST` | 409 | 409 |
| Listar somente as doações pendentes | `GET` | 200 | 200 |
| Combinar os filtros de tipo e distribuição | `GET` | 200 | 200 |
| Conferir o estoque depois da segunda tentativa | `GET` | 200 | 200 |
| Recusar descrição curta e quantidade zero | `POST` | 400 | 400 |
| Recusar substituição incompleta | `PUT` | 400 | 400 |
| Recusar tipo desconhecido no filtro | `GET` | 400 | 400 |
| Recusar POST na rota de detalhe | `POST` | 405 | 405 |
| Excluir o lote de alimentos | `DELETE` | 204 | 204 |
| Consultar a doação após sua exclusão | `GET` | 404 | 404 |
| Excluir o lote de roupas | `DELETE` | 204 | 204 |
| Confirmar que o estoque voltou ao saldo inicial | `GET` | 200 | 200 |

## Movimentação do estoque

Cada célula mostra, nesta ordem, o total de doações, as pendentes e as distribuídas. A segunda tentativa de distribuir o alimento devolveu `409` e o resumo contabilizou apenas uma distribuição.

| Condição inicial | Antes do cadastro | Depois de cadastrar os dois lotes | Depois da distribuição e da tentativa repetida | Depois de excluir os dois lotes |
|---|---|---|---|---|
| Banco vazio | 0 / 0 / 0 | 2 / 2 / 0 | 2 / 1 / 1 | 0 / 0 / 0 |
| Um lote de higiene já cadastrado | 1 / 1 / 0 | 3 / 3 / 0 | 3 / 2 / 1 | 1 / 1 / 0 |

## Mensagens devolvidas pela API

**Dados inválidos** · HTTP `400`

```json
{
  "descricao": [
    "A descrição deve ter pelo menos 5 caracteres."
  ],
  "quantidade": [
    "A quantidade deve ser maior que zero."
  ]
}
```

**Distribuição repetida** · HTTP `409`

```json
{
  "detail": "Esta doação já foi distribuída."
}
```

## Verificações complementares

Os sete testes do Django passaram. A verificação do projeto e a conferência das migrações também passaram. Um superusuário temporário entrou pelo formulário de login e acessou a listagem de doações no painel administrativo por HTTP.

[Instruções no README](../../README.md#verificação) · [Coleção utilizada](doacoes.postman_collection.json)
