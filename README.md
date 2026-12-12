# ONG de Doações · Grupo 34

Projeto final de back-end da Trilha de Django, Entrega 2.

A ONG recebe alimentos, roupas, itens de higiene e outros materiais. A API gerencia o cadastro de doadores e beneficiários, registra as doações recebidas no estoque e controla as distribuições realizadas.

## Equipe

- João Vitor Wessellenns Costa
- Jean Luiz Souza Maciel Gomes
- Victor Duarte Santos
- Marcello Vieira de Castro
- Miquéias Oliveira Carvalho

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
│   ├── models.py           # Modelos Doador, Beneficiario, Doacao e Distribuicao
│   ├── serializers.py      # Serialização JSON e validações em português
│   ├── urls.py             # Rotas da API (/api/doacoes/, /api/doadores/, /api/beneficiarios/, /api/distribuicoes/)
│   └── views.py            # ViewSets, filtros por query string e regras de integridade
├── docs/
│   ├── imagens/            # Prints do DBeaver (tabelas e diagrama ER)
│   └── testes/             # Coleção Postman para testes de ponta a ponta
├── manage.py               # Utilitário de linha de comando do Django
└── requirements.txt        # Dependências do projeto (Django e DRF)
```

## Como executar

Use Python 3.12 para reproduzir a configuração dos testes. O projeto utiliza Django 5.2 e Django REST Framework 3.16. Os comandos abaixo usam o diretório raiz do repositório, onde fica `manage.py`.

```bash
git clone [https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git](https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git)
cd grupo-34-ong-doacoes
```

No Windows, crie e ative o ambiente no PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

No Linux ou macOS, use os comandos abaixo:

```bash
python3 -m venv venv
source venv/bin/activate
```

Com o ambiente virtual ativo, instale as dependências, prepare o banco e inicie o servidor:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Acesse a lista de doações. Para entrar no painel administrativo, use um superusuário local. Se precisar criar essa conta, execute `python manage.py createsuperuser` em outro terminal com o ambiente virtual ativo.

## Modelagem e Entidades (Entrega 2)

O sistema organiza o domínio em quatro entidades relacionais protegidas por `on_delete=models.PROTECT` para impedir exclusões que comprometam o histórico de movimentações:

| Entidade         | Tabela                 | Campos principais                                                                                   | Regras                                                                                                                                                             |
| :--------------- | :--------------------- | :-------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Doador**       | `doacoes_doador`       | `id`, `nome`, `email`, `telefone`, `endereco`                                                       | `nome` obrigatório (até 120 caracteres); `email` único quando informado.                                                                                           |
| **Beneficiario** | `doacoes_beneficiario` | `id`, `nome`, `codigo`, `telefone`, `endereco`                                                      | `nome` obrigatório (até 120 caracteres); `codigo` único (até 30 caracteres).                                                                                       |
| **Doacao**       | `doacoes_doacao`       | `id`, `doador`, `doador_nome`, `tipo`, `descricao`, `quantidade`, `data_recebimento`, `distribuida` | `doador` obrigatório (ID válido); `doador_nome` preenchido automaticamente (somente leitura); `descricao` com no mínimo 5 caracteres; `quantidade` maior que zero. |
| **Distribuicao** | `doacoes_distribuicao` | `id`, `doacao`, `beneficiario`, `data_distribuicao`, `quantidade`, `responsavel`, `observacao`      | Vincula uma doação a um beneficiário; `quantidade` inteira maior que zero; `observacao` opcional.                                                                  |

## Regras de negócio

- Toda doação deve estar vinculada a um `Doador` cadastrado, possuir um tipo válido (`alimento`, `roupa`, `higiene`, `outro`), uma descrição com pelo menos 5 caracteres e quantidade maior que zero.
- Toda doação é cadastrada inicialmente com o estado `distribuida = false`, que não pode ser alterado diretamente no cadastro ou edição.
- A marcação integral de um lote como distribuído continua disponível pela operação `POST /api/doacoes/{id}/distribuir/` (retornando `HTTP 409 Conflict` se já estiver distribuída).
- Os registros de `Distribuicao` vinculam lotes de `Doacao` aos respectivos `Beneficiarios` atendidos, registrando data, quantidade e responsável.
- Registros que possuem vínculos ativos no banco (por exemplo, um doador com doações ou uma doação com distribuições) não podem ser excluídos, retornando `HTTP 409 Conflict`.

## Rotas

| Método                             | Rota                            | O que faz                                                                                          | Sucesso   | Outros resultados                                   |
| :--------------------------------- | :------------------------------ | :------------------------------------------------------------------------------------------------- | :-------- | :-------------------------------------------------- |
| `GET` / `POST`                     | `/api/doadores/`                | Lista ou cadastra um doador                                                                        | 200 / 201 | 400 para dados inválidos ou e-mail duplicado        |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/doadores/{id}/`           | Consulta, atualiza ou exclui um doador                                                             | 200 / 204 | 404 se não existir; 409 se possuir doações          |
| `GET` / `POST`                     | `/api/beneficiarios/`           | Lista ou cadastra um beneficiário                                                                  | 200 / 201 | 400 para dados inválidos ou código duplicado        |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/beneficiarios/{id}/`      | Consulta, atualiza ou exclui um beneficiário                                                       | 200 / 204 | 404 se não existir; 409 se possuir distribuições    |
| `GET` / `POST`                     | `/api/doacoes/`                 | Lista (filtros `?doador=`, `?tipo=`, `?distribuida=`, `?search=`, `?ordering=`) ou cadastra doação | 200 / 201 | 400 para filtro ou dados inválidos                  |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/doacoes/{id}/`            | Consulta, atualiza ou exclui uma doação                                                            | 200 / 204 | 400 ou 404; 409 se estiver vinculada a distribuição |
| `POST`                             | `/api/doacoes/{id}/distribuir/` | Marca o lote de doação como distribuído                                                            | 200       | 404 ou 409 se já distribuído                        |
| `GET`                              | `/api/doacoes/resumo/`          | Conta os registros totais, pendentes e distribuídos                                                | 200       | 405 para POST                                       |
| `GET` / `POST`                     | `/api/distribuicoes/`           | Lista ou registra uma entrega a beneficiário                                                       | 200 / 201 | 400 se doacao ou beneficiario não existirem         |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/distribuicoes/{id}/`      | Consulta, atualiza ou exclui uma distribuição                                                      | 200 / 204 | 404 se não existir                                  |

_Um método incompatível com a rota recebe `405`. As rotas usam uma barra final._

## Exemplos de requisição e resposta

Nos envios com corpo, utilize JSON e o cabeçalho `Content-Type: application/json`.

### 1. Cadastrar Doador (`POST /api/doadores/`)

```json
{
  "nome": "Campanha do Bairro",
  "email": "contato@campanhabairro.org",
  "telefone": "(99) 99999-0000",
  "endereco": "Rua Principal, 100"
}
```

**Resposta `201 Created`:**

```json
{
  "id": 1,
  "nome": "Campanha do Bairro",
  "email": "contato@campanhabairro.org",
  "telefone": "(99) 99999-0000",
  "endereco": "Rua Principal, 100"
}
```

### 2. Cadastrar Beneficiário (`POST /api/beneficiarios/`)

```json
{
  "nome": "Família Silva",
  "codigo": "BEN-001",
  "telefone": "(99) 98888-1111",
  "endereco": "Bairro Centro, 45"
}
```

**Resposta `201 Created`:**

```json
{
  "id": 1,
  "nome": "Família Silva",
  "codigo": "BEN-001",
  "telefone": "(99) 98888-1111",
  "endereco": "Bairro Centro, 45"
}
```

### 3. Cadastrar Doação (`POST /api/doacoes/`)

```json
{
  "doador": 1,
  "tipo": "alimento",
  "descricao": "Pacotes de arroz",
  "quantidade": 10,
  "data_recebimento": "2026-12-08"
}
```

**Resposta `201 Created` (`doador_nome` é preenchido automaticamente):**

```json
{
  "id": 1,
  "doador": 1,
  "doador_nome": "Campanha do Bairro",
  "tipo": "alimento",
  "descricao": "Pacotes de arroz",
  "quantidade": 10,
  "data_recebimento": "2026-12-08",
  "distribuida": false
}
```

### 4. Registrar Distribuição (`POST /api/distribuicoes/`)

```json
{
  "doacao": 1,
  "beneficiario": 1,
  "data_distribuicao": "2026-12-09",
  "quantidade": 5,
  "responsavel": "João Vitor",
  "observacao": "Entrega mensal confirmada"
}
```

**Resposta `201 Created`:**

```json
{
  "id": 1,
  "doacao": 1,
  "beneficiario": 1,
  "data_distribuicao": "2026-12-09",
  "quantidade": 5,
  "responsavel": "João Vitor",
  "observacao": "Entrega mensal confirmada"
}
```

### 5. Filtrar e validar erros

- **Filtrar doações por doador e tipo:** `GET /api/doacoes/?doador=1&tipo=alimento` retorna `200` com a lista filtrada.
- **Cadastrar com ID inexistente:** enviar `"doador": 999` em `POST /api/doacoes/` retorna `400 Bad Request` (`{"doador": ["O doador informado não existe."]}`).
- **Excluir registro em uso:** enviar `DELETE /api/doadores/1/` enquanto houver doações vinculadas retorna `409 Conflict`.

## Verificação

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 2
```

Os testes do Django usam um banco temporário e verificam o CRUD, as validações, a busca, a ordenação, os filtros, a distribuição, o resumo e o acesso ao painel administrativo.

## Executar a coleção do Postman

A coleção percorre a API em 23 requisições HTTP. Ela cria dois lotes fictícios, usa os IDs devolvidos pela API e exclui esses lotes ao final. As 46 verificações conferem os códigos de resposta, os dados devolvidos e a movimentação do estoque.

1. Inicie a API local com `python manage.py runserver`.
2. No Postman, importe `docs/testes/doacoes.postman_collection.json`. A variável da coleção `base_url` aponta para `http://127.0.0.1:8000`.
3. Execute a coleção inteira no Collection Runner, com uma iteração e as pastas na ordem apresentada. A primeira requisição guarda o saldo inicial. A última confere que o estoque voltou a esse saldo.

Com Node.js instalado, também é possível executar a mesma coleção pelo terminal, na raiz do projeto e com a API em funcionamento:

```bash
npx --yes newman@6.2.3 run docs/testes/doacoes.postman_collection.json
```

O GitHub Actions executa os testes do Django e a coleção a cada atualização da `main` ou _pull request_ para essa branch.

## Banco de Dados e Diagrama ER (DBeaver)

### Diagrama Entidade-Relacionamento

![Diagrama ER](docs/prints/dbeaver-er-diagram.png)

### Tabelas Populadas

![Tabela Doador](docs/prints/tabela-doador.png)
![Tabela Beneficiário](docs/prints/tabela-beneficiario.png)
![Tabela Doação](docs/prints/tabela-doacao.png)
![Tabela Distribuição](docs/prints/tabela-distribuicao.png)
