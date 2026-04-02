# Executando o projeto
- [Setup](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#setup-inicial-todos-os-ambientes)
- [Setup Linux/Mac](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#com-linux--macos)
- [Setup Windows](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#com-windows)
- [Setup Docker](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#com-docker)
- [Setup Docker Compose](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#com-docker-compose)
- [Variaveis de ambiente](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#vari%C3%A1veis-de-ambiente)
- [Acessando o sistema](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#acessando-o-sistema)
- [Manipulando o Banco de Dados](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/edit/main/docs/setup.md#%EF%B8%8F-manipula%C3%A7%C3%A3o-do-banco-de-dados)
## Pré-requisitos

- Python 3.12+
- pip
- Git
- Make (opcional, mas recomendado)

## Atalhos Rápidos via (Makefile)

Se você estiver em um ambiente Linux ou macOS, pode usar o `Makefile` para facilitar os comandos:

| Comando | Descrição |
|---|---|
| `make install` | Cria o ambiente virtual e instala todas as dependências. |
| `make migrate` | Executa as migrações do banco de dados. |
| `make import-dump` | Popula o banco com o arquivo `core_dump.json` (Recomendado). |
| `make load-data` | Popula o banco a partir dos CSVs nativos (Normalizado). |
| `make run` | Inicia o servidor de desenvolvimento em http://localhost:8000. |
| `make test` | Executa os testes automatizados. |
| `make lint` | Verifica erros de estilo no código. |
| `make reset-db` | Apaga o banco atual e recria tudo do zero. |
| `make createsuperuser` | Cria um usuário administrador para o `/admin`. |

## Setup inicial (todos os ambientes)
> [!IMPORTANT]
> Antes de rodar o projeto pela primeira vez, copie o arquivo de variáveis de ambiente:

```bash
cp .env.example .env
```

---

### Com Linux / macOS

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar Banco de Dados
python manage.py migrate

# 4. Carregar os dados a partir do dump predefinido (Rápido)
python manage.py loaddata data/core_dump.json

# 5. Iniciar o servidor
python manage.py runserver
```

Acesse: http://localhost:8000

---

### Com Windows

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar Banco de Dados
python manage.py migrate

# 4. Carregar os dados a partir do dump predefinido (Rápido)
python manage.py loaddata data/core_dump.json

# 5. Iniciar o servidor
python manage.py runserver
```

Acesse: http://localhost:8000

---

### Com Docker

#### Buildar a imagem

```bash
docker build -t portal-vestibulando-fatecano .
```

#### Rodar o container

```bash
docker run -p 8000:8000 --env-file .env portal-vestibulando-fatecano
```

Acesse: http://localhost:8000

---

### Com Docker Compose

#### Buildar e subir os containers

```bash
docker compose up --build
```

#### Subir sem rebuildar

```bash
docker compose up
```
Acesse: http://localhost:8000

#### Rodar em background

```bash
docker compose up -d
```

Acesse: http://localhost:8000

#### Derrubar os containers

```bash
docker compose down
```

---

## Variáveis de ambiente

| Variável | Descrição | Exemplo |
|---|---|---|
| `SECRET_KEY` | Chave secreta do Django | `django-insecure-xxx...` |
| `DEBUG` | Modo de depuração | `True` ou `False` |
| `ALLOWED_HOSTS` | Hosts permitidos | `localhost,127.0.0.1` |

---

## Acessando o Sistema

Após iniciar o servidor, a raiz (`/`) redireciona para a página de início:

| Rota | Descrição |
|---|---|
| http://localhost:8000/ | Redireciona para o Início. |
| http://localhost:8000/inicio/ | Página inicial do portal. |
| http://localhost:8000/dashboard/ | Dashboard com gráficos de demanda histórica e rankings. |
| http://localhost:8000/calculadora/ | Calculadora de probabilidade de aprovação. |
| http://localhost:8000/dicas/ | Dicas para o vestibulando. |
| http://localhost:8000/sobre/ | Sobre o projeto. |
| http://localhost:8000/admin | Painel de Admin do Django para gerenciar registros do banco de dados. |

### Configurando o Acesso ao Admin
Para acessar o painel admin (`/admin`), você precisa criar um usuário mestre (superuser):

```bash
python manage.py createsuperuser
```
Siga as instruções no terminal para definir nome de usuário, e-mail e senha.

---

## 🗄️ Manipulação do Banco de Dados

Caso precise reconstruir ou realizar manutenção no banco de dados SQLite (`db.sqlite3`):

### Gerar um novo Dump (Exportar os dados atuais)
Se você adicionou, alterou ou excluiu dados via Painel Admin e quer criar um novo arquivo de dump:
```bash
python manage.py dumpdata core --indent 2 > data/core_dump.json
```

### Carregar um Dump (Importar dados de um arquivo .json)
Se você já possui um arquivo de dump e quer restaurar os dados para o banco:
```bash
python manage.py loaddata data/core_dump.json
```

### Dropar (Apagar) o Banco de Dados Atual
Se algo deu errado e você precisa limpar todo o banco para recomeçar do zero.
No Linux/macOS:
```bash
rm db.sqlite3
```
No Windows:
```bash
del db.sqlite3
```

### Popular a base lendo todos os arquivos CSV nativos (Normalizado)
Dados brutos: https://drive.google.com/drive/u/0/folders/1IuPJAUQUnkdIjmvsqWC0furwWp5soP1B

Em vez de usar `loaddata data/core_dump.json`, que é um atalho para a base já trabalhada, você pode invocar o script criado para ler, parsear os CSVs e popular todas as informações aplicando automaticamente as regras de normalização para evitar duplicatas de unidades e cursos:
```bash
python manage.py load_data --ano-classificados=2026 --semestre-classificados=1
```
