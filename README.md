# ONG de Doações · Grupo 34

Projeto final de back-end da Trilha de Django, Entrega 1.

A ONG recebe alimentos, roupas, itens de higiene e outros materiais. A API registra o que chegou, permite consultar o estoque e registra a distribuição de cada doação. Uma doação corresponde a um lote de um único tipo, distribuído de uma só vez.

## Equipe

Relação inicial informada para o Grupo 34:

- Joao Vitor Wessellenns Costa
- Jean Luiz Souza Maciel Gomes
- Victor Duarte Santos
- Marcello Vieira de Castro
- Miquéias Oliveira Carvalho

## Como executar

O projeto usa Python 3.10 ou superior compatível com Django 5.2, Django REST Framework e SQLite. Os comandos abaixo usam o diretório raiz do repositório, onde fica `manage.py`.

```bash
git clone https://github.com/Jeanluiz38/grupo-34-ong-doacoes.git
cd grupo-34-ong-doacoes
```

No Windows, pelo PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Com o ambiente virtual ativo, execute:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Acesse a [lista de doações](http://127.0.0.1:8000/api/doacoes/) ou entre no [painel administrativo](http://127.0.0.1:8000/admin/) com o superusuário criado na sua máquina. No PowerShell, se a ativação do ambiente estiver bloqueada, use `.\venv\Scripts\python.exe` no lugar de `python` nos comandos acima.
