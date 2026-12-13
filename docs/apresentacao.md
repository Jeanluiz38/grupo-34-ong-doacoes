# Roteiro de Apresentação · Entrega 2 (ONG de Doações — Grupo 34)

Um integrante apresenta em 5 minutos e responde às perguntas por mais 5 minutos.

| Tempo | Demonstração |
|---|---|
| 0–1 min | Explicar o estoque da ONG com o diagrama das quatro tabelas no README. |
| 1–2 min | Mostrar docker-compose.yml, .env.example, DATABASES e o estado healthy em `docker compose ps`. Nunca exibir o .env. |
| 2–3min30 | Abrir models.py e as migrações 0002 e 0003. Explicar como a FK substituiu o texto, como PROTECT preserva o histórico e como `doador.doacoes.all()` consulta os lotes. |
| 3min30–5 min | Mostrar tabelas e FKs no DBeaver. Cadastrar uma doação com doador existente, filtrar por esse ID e tentar excluir o doador para demonstrar o 409. |


**Objetivo:** Demonstrar a evolução da API de gestão de doações da Entrega 1 para uma arquitetura relacional completa com integridade referencial, ambiente containerizado, testes automatizados e documentação técnica.

---

## 1. Preparação da equipe

| Ordem | Integrante                       | Papel no Projeto            | Conteúdo para revisão                                                                                                                  |
| :---- | :------------------------------- | :-------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1** | **Victor Duarte Santos**         | Líder / Integrador          | Contexto do problema, visão geral da arquitetura, configuração com Docker/MySQL e fluxo de integração no Git.                                            |
| **2** | **Jean Luiz Souza Maciel Gomes** | Modelagem e Banco           | Evolução do domínio da Entrega 1 para 4 entidades (`Doador`, `Beneficiario`, `Doacao`, `Distribuicao`), relacionamentos e painel `/admin`.               |
| **3** | **Marcello Vieira de Castro**    | API e Regras de Negócio     | Endpoints RESTful (`/api/doadores/`, `/api/beneficiarios/`, `/api/distribuicoes/`), filtros (`?doador=`) e proteção contra exclusão em uso (`HTTP 409`). |
| **4** | **Miquéias Oliveira Carvalho**   | Qualidade e Testes          | Suíte de testes automatizados (`test_fluxo.py`), validação dos status codes (`200`, `201`, `204`, `400`, `404`, `409`) e verificação em clone limpo.     |
| **5** | **João Vitor Wessellenns Costa** | Documentação e Banco Visual | Demonstração prática pelo `README.md`, exemplos de requisição/resposta e inspeção do Diagrama ER e das tabelas populadas no DBeaver.                     |

---

## 2. Material de apoio por assunto

### Etapa 1: Abertura e Infraestrutura (Victor)

- **O que apresentar:**
  - Problema resolvido: controle de entradas (doações) e saídas (distribuições) de uma ONG, evitando perda de rastreabilidade.
  - Infraestrutura: execução padronizada via Docker (`docker-compose.yml`), variáveis de ambiente isoladas em `.env.example` e banco de dados MySQL.
  - Fluxo de trabalho da equipe: branches por responsabilidade (`feat/entrega-2-modelagem`, `feat/entrega-2-api`, `docs/entrega-2-documentacao`), revisão por Pull Request e automação de testes no GitHub Actions.

### Etapa 2: Modelagem Relacional e Painel Administrativo (Jean)

- **O que apresentar:**
  - Diferença entre etapas: na Entrega 1, havia apenas a tabela `Doacao` com `doador_nome` em texto livre; na Entrega 2, o domínio foi normalizado em **4 tabelas** (`Doador`, `Beneficiario`, `Doacao` e `Distribuicao`).
  - Chaves estrangeiras e integridade: `Doacao` referencia `Doador` (`ForeignKey`), enquanto `Distribuicao` conecta `Doacao` e `Beneficiario` registrando `data_distribuicao`, `quantidade`, `responsavel` e `observacao`.
  - Restrições no banco: `CheckConstraint` garantindo `quantidade > 0`, unicidade em `Doador.email` e `Beneficiario.codigo`, e `on_delete=models.PROTECT` para impedir exclusões que deixem registros órfãos.

### Etapa 3: Endpoints, Validações e Proteção contra Exclusão (Marcello)

- **O que apresentar:**
  - Rotas criadas via `DefaultRouter`: `/api/doadores/`, `/api/beneficiarios/`, `/api/distribuicoes/` e a evolução de `/api/doacoes/`.
  - Compatibilidade retroativa e automação: no cadastro de uma doação (`POST /api/doacoes/`), o cliente envia o ID do `doador` e o `DoacaoSerializer` preenche automaticamente o campo somente leitura `doador_nome`.
  - Filtros e validações: filtragem combinada em `/api/doacoes/?doador=1&tipo=alimento&distribuida=false` validada por `FiltrosDoacaoSerializer`, retornando `400 Bad Request` para IDs ou parâmetros inválidos.
  - Tratamento de exclusão em uso: tentativa de `DELETE` em um `Doador` com doações ou em uma `Doacao`/`Beneficiario` vinculados a uma distribuição captura a proteção referencial e retorna `HTTP 409 Conflict`.

### Etapa 4: Qualidade e Validação Automatizada (Miquéias)

- **O que apresentar:**
  - Cobertura da suíte `doacoes/tests/test_fluxo.py` testando o fluxo completo de ponta a ponta.
  - Cenários validados: criação e listagem das novas entidades, bloqueio de ID inexistente (`400`), bloqueio de exclusão de registro em uso (`409`), manutenção da trava atômica em `POST /api/doacoes/{id}/distribuir/` e execução limpa em ambiente novo.

### Etapa 5: Demonstração Prática, Documentação e DBeaver (João Vitor)

- **O que apresentar:**
  - Mostrar o `README.md` estruturado como guia completo para qualquer desenvolvedor subir o projeto, consultar regras de negócio e testar exemplos reais de JSON.
  - **Demonstração ao vivo no DBeaver:**
    1. Exibir o **Diagrama ER** (`docs/modelagem-entrega-2.md` ou direto no DBeaver) apontando as ligações de chave estrangeira entre `doacoes_doador`, `doacoes_doacao`, `doacoes_distribuicao` e `doacoes_beneficiario`.
    2. Abrir as tabelas populadas (`doacoes_doador`, `doacoes_beneficiario`, `doacoes_doacao` e `doacoes_distribuicao`) mostrando os dados reais gravados após as requisições na API.

---

## 3. Roteiro de Demonstração Ao Vivo (Passo a Passo Rápido)

Use os IDs devolvidos pela API no lugar de 1. Caso a banca peça uma demonstração funcional durante a apresentação, execute esta sequência:

1. **Cadastrar Doador:** `POST /api/doadores/` → retorna `201 Created` (`id: 1`).
2. **Cadastrar Beneficiário:** `POST /api/beneficiarios/` → retorna `201 Created` (`id: 1`, `codigo: "BEN-001"`).
3. **Cadastrar Doação:** `POST /api/doacoes/` com `"doador": 1` → retorna `201 Created` com `"doador_nome"` preenchido automaticamente.
4. **Filtrar Estoque:** `GET /api/doacoes/?doador=1&tipo=alimento` → retorna `200 OK`.
5. **Registrar Distribuição:** `POST /api/distribuicoes/` vinculando `doacao: 1` e `beneficiario: 1` → retorna `201 Created`.
6. **Testar Proteção Referencial:** `DELETE /api/doadores/1/` → retorna `409 Conflict`, provando que o histórico da ONG está protegido.

---

## 4. Perguntas Prováveis da Banca e Respostas Diretas

- **De onde vem o nome do doador na resposta?**
  O serializer lê `doador.nome` pela chave estrangeira. A migração 0003 removeu o texto duplicado.
- **Por que retornar `409 Conflict` e não `400 Bad Request` ou `500` ao tentar excluir um doador com doações?**  
  Sem tratamento, o `models.PROTECT` lançaria uma exceção `ProtectedError` (gerando erro `500`). Ao tratar essa exceção e devolver `409 Conflict`, informamos ao cliente que a requisição é sintaticamente válida, mas entra em conflito com o estado relacional atual do registro no banco.
- **Qual a diferença entre `POST /api/doacoes/{id}/distribuir/` e `POST /api/distribuicoes/`?**  
  A rota `/api/doacoes/{id}/distribuir/` marca o lote inteiro como encerrado/distribuído de forma atômica (herdada da Entrega 1). Já `/api/distribuicoes/` registra formalmente a entrega de uma quantidade específica para um `Beneficiario` cadastrado, informando data, responsável e observações.


- **O que uma ForeignKey cria no MySQL?** Uma coluna com o ID relacionado, um índice e uma restrição de integridade referencial.
- **Por que usar PROTECT?** A ONG precisa preservar os vínculos das entregas. CASCADE excluiria os registros dependentes.
- **Como adicionar um campo?** Alterar o modelo, gerar a migração com `makemigrations`, revisar como preencher registros antigos e aplicar com `migrate`.
- **Por que evitar root?** O usuário da aplicação precisa de acesso apenas à base da ONG e à base de testes.
