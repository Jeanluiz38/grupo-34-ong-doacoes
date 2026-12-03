# ONG de Doações · Grupo 34

Projeto final de back-end da Trilha de Django, Entrega 1.

A ONG recebe alimentos, roupas, itens de higiene e outros materiais. A API registra o que chegou, permite consultar o estoque e registra a distribuição de cada doação. Uma doação corresponde a um lote de um único tipo, distribuído de uma só vez.

## Equipe

* João Vitor Wessellenns Costa
* Jean Luiz Souza Maciel Gomes
* Victor Duarte Santos
* Marcello Vieira de Castro
* Miquéias Oliveira Carvalho

## Estrutura do projeto

```text
grupo-34-ong-doacoes/
├── .github/workflows/      # Automação de testes (CI) no GitHub Actions
├── config/                 # Configurações globais do Django (settings, urls raiz, wsgi/asgi)
├── doacoes/                # App principal do domínio de doações
│   ├── migrations/         # Histórico de migrações do banco de dados
│   ├── tests/              # Suíte de testes automatizados
│   │   └── test_fluxo.py   # Testes de CRUD, validações, filtros e regras de negócio
│   ├── admin.py            # Configuração do painel administrativo (/admin)
│   ├── apps.py             # Configuração interna da aplicação doacoes
│   ├── models.py           # Modelo Doacao, tipos (choices) e ordenação padrão
│   ├── serializers.py      # Serialização JSON e validações em português
│   ├── urls.py             # Rotas da API (/api/doacoes/ e /api/doacoes/resumo/)
│   └── views.py            # ModelViewSet, filtros por query string e ação distribuir
├── docs/testes/            # Coleção Postman para testes de ponta a ponta
├── manage.py               # Utilitário de linha de comando do Django
└── requirements.txt        # Dependências do projeto (Django e DRF)
```

## Como executar

Use Python 3.12 para reproduzir a configuração dos testes. O projeto utiliza Django 5.2, Django REST Framework 3.16 e SQLite. Os comandos abaixo usam o diretório raiz do repositório, onde fica `manage.py`.

```bash
git clone [https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git](https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git)
cd grupo-34-ong-doacoes
```

No Windows, crie e ative o ambiente no PowerShell.

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

No Linux ou macOS, use os comandos abaixo.

```bash
python3 -m venv venv
source venv/bin/activate
```

Com o ambiente virtual ativo, instale as dependências, prepare o banco e inicie o servidor.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Acesse a [lista de doações](http://127.0.0.1:8000/api/doacoes/). Para entrar no painel administrativo, use um superusuário local. Se precisar criar essa conta, execute `python manage.py createsuperuser` em outro terminal com o ambiente virtual ativo. [Abrir o painel administrativo](http://127.0.0.1:8000/admin/).

No PowerShell, se a ativação do ambiente estiver bloqueada, use `.\venv\Scripts\python.exe` no lugar de `python` nos comandos acima.

O banco é criado localmente pelas migrações. O servidor gera uma chave temporária de desenvolvimento a cada inicialização. Se quiser manter a sessão do admin depois de reiniciar o servidor, defina `DJANGO_SECRET_KEY` no seu ambiente.

## Dados da doação

| Campo | Regra |
| --- | --- |
| `id` | Identificador gerado pelo banco. Somente leitura. |
| `doador_nome` | Nome do doador, obrigatório, até 120 caracteres. |
| `tipo` | Uma entre as opções `alimento`, `roupa`, `higiene` e `outro`. |
| `descricao` | Pelo menos 5 caracteres após retirar os espaços das extremidades. |
| `quantidade` | Número inteiro maior que zero. |
| `data_recebimento` | Data no formato `AAAA-MM-DD`. |
| `distribuida` | Começa como `false`. A ação `distribuir` altera o valor para `true`. Somente leitura no cadastro e na edição. O controle é feito exclusivamente pela operação POST /api/doacoes/{id}/distribuir/ |

## Regras de negócio

O sistema considera cada doação como um lote de itens
de um único tipo, que pode ser distribuído integralmente.

- Toda doação deve possuir um doador, um tipo válido,
  uma descrição e uma quantidade positiva.
- A descrição deve conter pelo menos cinco caracteres,
  desconsiderando espaços em branco nas extremidades.
- Toda doação é cadastrada inicialmente com o estado
  `distribuida = false`.
- O campo `distribuida` não pode ser alterado diretamente
  durante o cadastro ou a edição pela API.
- A distribuição é realizada pela operação específica
  `POST /api/doacoes/{id}/distribuir/`.
- Uma doação já distribuída não pode ser distribuída
  novamente. Nesse caso, a API retorna HTTP 409 (Conflict).
- A exclusão de uma doação remove o respectivo lote
  do registro de estoque.
  
## Rotas

| Método | Rota | O que faz | Sucesso | Outros resultados |
| --- | --- | --- | --- | --- |
| GET | `/api/doacoes/` | Lista os registros, do recebimento mais recente para o mais antigo | 200 | 400 para filtro inválido |
| POST | `/api/doacoes/` | Cadastra uma doação | 201 | 400 para dados inválidos |
| GET | `/api/doacoes/{id}/` | Consulta um registro | 200 | 404 para ID inexistente |
| PUT | `/api/doacoes/{id}/` | Substitui os cinco campos editáveis | 200 | 400 ou 404 |
| PATCH | `/api/doacoes/{id}/` | Altera os campos enviados | 200 | 400 ou 404 |
| DELETE | `/api/doacoes/{id}/` | Exclui um registro | 204, sem corpo | 404 |
| POST | `/api/doacoes/{id}/distribuir/` | Registra a distribuição do lote | 200 | 404 ou 409 se já distribuído |
| GET | `/api/doacoes/resumo/` | Conta os registros totais, pendentes e distribuídos | 200 | 405 para POST |

Um método incompatível com a rota recebe `405`. Por exemplo, `POST /api/doacoes/1/`. As rotas usam uma barra final.

## Exemplos de requisição e resposta

Os exemplos usam um banco inicialmente vazio e o ID `1`. Em cada execução, use o ID que o cadastro devolver. Nos envios com corpo, escolha JSON e o cabeçalho `Content-Type: application/json`.

### Cadastrar com POST

Envie para `/api/doacoes/`.

```json
{
  "doador_nome": "Campanha do Bairro",
  "tipo": "alimento",
  "descricao": "Pacotes de arroz",
  "quantidade": 10,
  "data_recebimento": "2026-11-29"
}
```

A resposta tem status `201`.

```json
{"id":1,"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de arroz","quantidade":10,"data_recebimento":"2026-11-29","distribuida":false}
```

### Listar e consultar com GET

`GET /api/doacoes/?tipo=alimento&distribuida=false` devolve `200` e uma lista. Cada filtro também pode ser usado individualmente. Uma consulta sem correspondências devolve `[]`.

```json
[
  {"id":1,"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de arroz","quantidade":10,"data_recebimento":"2026-11-29","distribuida":false}
]
```

Também é possível pesquisar por texto em `doador_nome` e `descricao` usando `?search=` e ordenar os resultados por `quantidade`, `data_recebimento` ou `doador_nome` usando `?ordering=` (prefixe com `-` para ordem decrescente). Exemplo: `GET /api/doacoes/?search=arroz&ordering=-quantidade`

`GET /api/doacoes/1/` devolve `200` e um único objeto.

```json
{"id":1,"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de arroz","quantidade":10,"data_recebimento":"2026-11-29","distribuida":false}
```

### Substituir com PUT

Envie os cinco campos editáveis em `PUT /api/doacoes/1/`.

```json
{"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de feijão","quantidade":12,"data_recebimento":"2026-11-29"}
```

A resposta tem status `200`.

```json
{"id":1,"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de feijão","quantidade":12,"data_recebimento":"2026-11-29","distribuida":false}
```

### Alterar um campo com PATCH

Envie para `PATCH /api/doacoes/1/`.

```json
{"quantidade":8}
```

A resposta tem status `200` e preserva os outros dados.

```json
{"id":1,"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"Pacotes de feijão","quantidade":8,"data_recebimento":"2026-11-29","distribuida":false}
```

### Distribuir e conferir o estoque

Envie `POST /api/doacoes/1/distribuir/` com o corpo vazio. A resposta tem status `200`.

```json
{"id":1,"distribuida":true}
```

Se repetir a requisição para esse lote, o status será `409`.

```json
{"detail":"Esta doação já foi distribuída."}
```

`GET /api/doacoes/resumo/` devolve `200`. Os valores contam registros de doação. O lote do exemplo contém oito pacotes e conta como uma doação distribuída.

```json
{"total":1,"pendentes":0,"distribuidas":1}
```

### Excluir com DELETE

`DELETE /api/doacoes/1/` recebe uma requisição sem corpo e responde com `204` e corpo vazio. Uma consulta posterior a `GET /api/doacoes/1/` retorna `404`.

### Conferir uma entrada inválida

Envie `POST /api/doacoes/` com uma descrição curta e quantidade zero.

```json
{"doador_nome":"Campanha do Bairro","tipo":"alimento","descricao":"abc","quantidade":0,"data_recebimento":"2026-11-29"}
```

A resposta tem status `400` e identifica os dois campos.

```json
{
  "descricao": ["A descrição deve ter pelo menos 5 caracteres."],
  "quantidade": ["A quantidade deve ser maior que zero."]
}
```

## Verificação

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 2
```

Os testes do Django usam um banco temporário e verificam o CRUD, as validações, a busca, a ordenação, os filtros, a distribuição, o resumo e o acesso ao painel administrativo.

### Executar a coleção do Postman

A coleção percorre a API em 23 requisições HTTP. Ela cria dois lotes fictícios, usa os IDs devolvidos pela API e exclui esses lotes ao final. As 46 verificações conferem os códigos de resposta, os dados devolvidos e a movimentação do estoque. [Coleção do Postman em JSON](docs/testes/doacoes.postman_collection.json) · [Resultados das execuções](docs/testes/).

1. Inicie a API local com `python manage.py runserver`.
2. No Postman, importe `docs/testes/doacoes.postman_collection.json`. A variável da coleção `base_url` aponta para `http://127.0.0.1:8000`.
3. Execute a coleção inteira no **Collection Runner**, com uma iteração e as pastas na ordem apresentada. A primeira requisição guarda o saldo inicial. A última confere que o estoque voltou a esse saldo.

Com Node.js instalado, também é possível executar a mesma coleção pelo terminal, na raiz do projeto e com a API em funcionamento.

```bash
npx --yes newman@6.2.3 run docs/testes/doacoes.postman_collection.json
```

O GitHub Actions executa os testes do Django e a coleção a cada atualização da `main` ou pull request para essa branch. [Histórico de verificações](https://github.com/Jeanluiz38/grupo-34-ong-doacoes/actions).

## Próxima entrega

A Entrega 2 prevê os cadastros de `Doador`, `Beneficiario` e `Distribuicao`. Nesta etapa, a doação identifica o doador pelo campo `doador_nome`.
