# ONG de Doações · Grupo 34

Projeto final de back-end da Trilha de Django, Entrega 2.

A ONG recebe alimentos, roupas, itens de higiene e outros materiais. A API gerencia o cadastro de doadores e beneficiários, registra as doações recebidas no estoque e controla as distribuições realizadas.

## Equipe e Divisão de responsabilidades

-**Victor Duarte Santos – Líder:** Responsável pela organização das atividades da equipe, desenvolvimento do `docker-compose.yml`, integração das branches e gerenciamento dos Pull Requests e merges no Git. Também realizou revisões e melhorias na documentação, incluindo a reorganização da estrutura de diretórios no README, tradução de termos e ajustes textuais para facilitar o entendimento das configurações do Docker e das etapas necessárias para criação do arquivo `.env`. Responsável pela consolidação e envio da entrega final.

-**Jean Luiz Souza Maciel Gomes – Modelagem e Integração do Banco de Dados:** Responsável pela implementação dos modelos de Doador, Beneficiário e Distribuição, definição dos relacionamentos e chaves estrangeiras com proteção contra exclusões indevidas (`PROTECT`), criação das migrations e configuração dos registros no painel administrativo do Django. Também elaborou a documentação das entidades e do diagrama entidade-relacionamento (ER), desenvolveu o arquivo `.env.example` e atuou na integração e validação do MySQL, incluindo a normalização dos doadores, a validação do estoque e ajustes na verificação de saúde do banco de dados.

-**Marcello Vieira de Castro – Desenvolvimento da API:** Responsável pela implementação dos serializers, viewsets e rotas das novas entidades (Doador, Beneficiário e Distribuição), além da integração do relacionamento entre doadores e doações. Também implementou os filtros necessários e o tratamento de erros para impedir a exclusão de registros que estejam sendo utilizados por outras entidades, retornando o código HTTP 409 em situações de conflito.

-**Miquéias Oliveira Carvalho – Testes e Qualidade:** Responsável pela ampliação dos testes automatizados das novas entidades, incluindo testes de busca, ordenação dos registros e verificação de respostas HTTP 404 para recursos não encontrados. Sua contribuição teve como objetivo verificar o comportamento das novas funcionalidades da API e aumentar a confiabilidade do sistema.

-**João Vitor Wessellenns Costa – Documentação e Apresentação:** Responsável pela atualização do README, documentação das entidades, relacionamentos, rotas e exemplos de requisições da API. Também organizou os registros visuais do projeto, incluindo os prints das tabelas e do diagrama ER obtidos no DBeaver, além de elaborar o roteiro estruturado para a apresentação da Entrega 2.

## Estrutura do projeto

```text
grupo-34-ong-doacoes/
├── .github/
│   └── workflows/              # Automação de testes (CI) no GitHub Actions
├── config/                     # Configurações globais do Django
├── doacoes/                    # Aplicação principal do domínio de doações
│   ├── migrations/             # Histórico de migrações do banco de dados
│   ├── tests/                  # Suíte de testes automatizados
│   │   └── test_fluxo.py       # Testes de CRUD, validações, filtros e regras de negócio
│   ├── admin.py                # Configuração do painel administrativo (/admin)
│   ├── apps.py                 # Configuração interna da aplicação
│   ├── models.py               # Modelos Doador, Beneficiario, Doacao e Distribuicao
│   ├── serializers.py          # Serialização JSON e validações
│   ├── urls.py                 # Rotas da API
│   └── views.py                # ViewSets, filtros e regras de integridade
├── docker/
│   └── init/                   # Scripts de inicialização do MySQL
├── docs/                       # Documentação e materiais da Entrega 2
│   ├── prints/                 # Capturas das tabelas e do diagrama ER no DBeaver
│   ├── testes/                 # Coleção Postman para testes da API
│   ├── apresentacao.md         # Roteiro de apresentação do projeto
│   └── modelagem-entrega-2.md  # Documentação da modelagem da Entrega 2
├── .env.example                # Modelo de variáveis de ambiente
├── .gitignore                  # Arquivos e pastas ignorados pelo Git
├── README.md                   # Documentação geral do projeto
├── docker-compose.yml          # Configuração do ambiente MySQL com Docker
├── manage.py                   # Utilitário de linha de comando do Django
└── requirements.txt            # Dependências do projeto
```

## Como executar

Use Git, Docker com Compose v2 e Python 3.12. No Ubuntu, instale também
`sudo apt install python3-dev python3-venv default-libmysqlclient-dev build-essential pkg-config`.

```bash
git clone https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git
cd grupo-34-ong-doacoes
cp .env.example .env
```

No PowerShell, use `Copy-Item .env.example .env` para copiar o arquivo.
Preencha `MYSQL_ROOT_PASSWORD` e `MYSQL_PASSWORD` com senhas locais distintas.
O Django usa `MYSQL_USER`. Use letras, números e sublinhados no nome do usuário e do banco.
Se a porta 3306 estiver ocupada, altere `MYSQL_PORT`. Mantenha o arquivo .env fora do Git.

```bash
docker compose up -d --wait
docker compose ps
python3 -m venv .venv
source .venv/bin/activate
```

Confirme o estado `healthy`. No Windows, substitua os dois comandos do Python por
`py -3.12 -m venv .venv` e `.\.venv\Scripts\Activate.ps1`.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abra [a API](http://127.0.0.1:8000/api/) ou [o admin](http://127.0.0.1:8000/admin/).
O volume conserva os dados após `docker compose down`. Credenciais e permissões
são inicializadas apenas no primeiro uso do volume. Para conceder acesso ao banco
de testes em um volume anterior, execute `docker compose exec db sh /docker-entrypoint-initdb.d/01-testes.sh`.
Use apenas dados fictícios neste ambiente de desenvolvimento.

## Modelagem e Entidades (Entrega 2)

O sistema organiza o domínio em quatro entidades relacionais protegidas por `on_delete=models.PROTECT` para impedir exclusões que comprometam o histórico de movimentações:

| Entidade         | Tabela                 | Campos principais                                                                                   | Regras                                                                                                                                                             |
| :--------------- | :--------------------- | :-------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Doador**       | `doacoes_doador`       | `id`, `nome`, `email`, `telefone`, `endereco`                                                       | `nome` obrigatório (até 120 caracteres); `email` único quando informado.                                                                                           |
| **Beneficiario** | `doacoes_beneficiario` | `id`, `nome`, `codigo`, `telefone`, `endereco`                                                      | `nome` obrigatório (até 120 caracteres); `codigo` único (até 30 caracteres).                                                                                       |
| **Doacao**       | `doacoes_doacao`       | `id`, `doador`, `tipo`, `descricao`, `quantidade`, `data_recebimento`, `distribuida` | `doador` obrigatório (ID válido); `doador_nome` preenchido automaticamente (somente leitura); `descricao` com no mínimo 5 caracteres; `quantidade` maior que zero. |
| **Distribuicao** | `doacoes_distribuicao` | `id`, `doacao`, `beneficiario`, `data_distribuicao`, `quantidade`, `responsavel`, `observacao`      | Vincula uma doação a um beneficiário; `quantidade` inteira maior que zero; `observacao` opcional.                                                                  |

### Diagrama ER

```mermaid
erDiagram
    DOADOR ||--o{ DOACAO : realiza
    DOACAO ||--o{ DISTRIBUICAO : registra
    BENEFICIARIO ||--o{ DISTRIBUICAO : recebe
    DOADOR {
        bigint id PK
        string nome
        string email UK
        string telefone
        string endereco
    }
    BENEFICIARIO {
        bigint id PK
        string nome
        string codigo UK
        string telefone
        string endereco
    }
    DOACAO {
        bigint id PK
        bigint doador_id FK
        string tipo
        text descricao
        int quantidade
        date data_recebimento
        boolean distribuida
    }
    DISTRIBUICAO {
        bigint id PK
        bigint doacao_id FK
        bigint beneficiario_id FK
        date data_distribuicao
        int quantidade
        string responsavel
        text observacao
    }
```

[Detalhes das chaves e migrações](docs/modelagem-entrega-2.md)

| Relação | Exclusão | Motivo |
|---|---|---|
| Doacao → Doador | PROTECT | Preserva a origem do lote. |
| Distribuicao → Doacao | PROTECT | Mantém o vínculo com o estoque recebido. |
| Distribuicao → Beneficiario | PROTECT | Mantém a identificação de quem recebeu o material. |

## Regras de negócio

- A API calcula `doador_nome` pelo vínculo. Envie apenas o ID em `doador`.
- Entregas parciais mantêm o lote pendente até esgotar o saldo. A ação integral retorna 409 se houver entregas. Edições e exclusões de entregas recalculam o estado do lote. Para trocar o lote, exclua e recrie a entrega. Quantidades acima do saldo retornam 400.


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

[Roteiro de apresentação e perguntas](docs/apresentacao.md)

## Verificação

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 2
```

Os testes do Django usam um banco temporário e verificam o CRUD, as validações, a busca, a ordenação, os filtros, a distribuição, o resumo e o acesso ao painel administrativo.

## Executar a coleção do Postman

A coleção percorre a API em 31 requisições HTTP. Ela cria dois lotes fictícios, usa os IDs devolvidos pela API e exclui esses lotes ao final. As 54 verificações conferem os códigos de resposta, os dados devolvidos e a movimentação do estoque.

1. Inicie a API local com `python manage.py runserver`.
2. No Postman, importe `docs/testes/doacoes.postman_collection.json`. A variável da coleção `base_url` aponta para `http://127.0.0.1:8000`.
3. Execute a coleção inteira no Collection Runner, com uma iteração e as pastas na ordem apresentada. A primeira requisição guarda o saldo inicial. A última confere que o estoque voltou a esse saldo.

Com Node.js instalado, também é possível executar a mesma coleção pelo terminal, na raiz do projeto e com a API em funcionamento:

```bash
npx --yes newman@6.2.3 run docs/testes/doacoes.postman_collection.json
```

O GitHub Actions executa os testes do Django e a coleção a cada atualização da `main` ou _pull request_ para essa branch.

## Banco de Dados e Diagrama ER (DBeaver)

No DBeaver, crie uma conexão MySQL com host, porta, banco, usuário e senha do .env.
Teste a conexão, abra as tabelas após as migrações e selecione as quatro tabelas
`doacoes_*` em **View Diagram**. Use os IDs reais dos exemplos ao cadastrar dados.

### Histórico da modelagem em SQLite

As capturas abaixo registram a fase anterior à migração 0003. A coluna
`doador_nome` já foi removida. Para a estrutura vigente, consulte o diagrama Mermaid acima.

![Diagrama ER](docs/prints/dbeaver-er-diagram.png)

### Tabelas Populadas

![Tabela Doador](docs/prints/tabela-doador.png)
![Tabela Beneficiário](docs/prints/tabela-beneficiario.png)
![Tabela Doação](docs/prints/tabela-doacao.png)
![Tabela Distribuição](docs/prints/tabela-distribuicao.png)
