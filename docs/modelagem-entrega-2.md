# Modelagem — Entrega 2

A modelagem amplia o recurso Doacao da Entrega 1 com Doador, Beneficiario e Distribuicao. Os três relacionamentos usam ForeignKey com PROTECT e related_name.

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
        string doador_nome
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

## Entidades e campos

| Entidade | Campos próprios | Unicidade e integridade | Ordenação |
|---|---|---|---|
| Doador | nome, email, telefone, endereco | email único quando informado; ausente representado por NULL | nome, id |
| Beneficiario | nome, codigo, telefone, endereco | codigo único | nome, id |
| Doacao | doador_nome (legado), tipo, descricao, quantidade, data_recebimento, distribuida | quantidade positiva | data_recebimento e id decrescentes |
| Distribuicao | data_distribuicao, quantidade, responsavel, observacao | quantidade positiva | data_distribuicao e id decrescentes |

| Chave estrangeira | Cardinalidade | related_name | on_delete | Justificativa |
|---|---|---|---|---|
| Doacao.doador | 1:N | doacoes | PROTECT | Não apagar doador com doações registradas. |
| Distribuicao.doacao | 1:N | distribuicoes | PROTECT | Preservar a origem da distribuição. |
| Distribuicao.beneficiario | 1:N | distribuicoes | PROTECT | Preservar o histórico de beneficiários atendidos. |

## Migração

A migração 0002 cria as novas entidades, adiciona temporariamente a FK doador como anulável, cria um doador por registro legado (não presume que nomes iguais identificam a mesma pessoa), vincula as doações e torna a FK obrigatória. O campo doador_nome permanece como legado até a integração da API; os dados de contato desconhecidos não são inventados. Faça backup antes de migrar dados reais.

## Admin

As quatro entidades são registradas. As listas permitem pesquisar e filtrar; os inlines exibem os registros relacionados e direcionam às páginas de edição. Os inlines são somente consulta para evitar edições paralelas não intencionais.

## Integração e validação

A branch contém apenas modelagem, migração, admin e DER. A API antiga ainda envia doador_nome e não fornece doador_id; precisa ser atualizada antes da integração à main, assim como os testes. A regra de distribuição, incluindo compatibilidade com a ação anterior e controle de quantidade, deve ser alinhada com a equipe responsável pela API. O campo legado deverá ser revisto nessa integração.

Com o ambiente e banco configurados pela equipe, execute:

```bash
python manage.py check
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py test
```

A migração foi escrita para preservar os registros existentes; sua aplicação e os testes no MySQL ainda precisam ser confirmados. Não faça merge antes da integração e validação.
