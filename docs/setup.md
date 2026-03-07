# Executando o projeto

## Pré-requisitos

- Python 3.12+
- pip
- Git

## Configuração inicial (todos os ambientes)
> [!IMPORTANT]
> Antes de rodar o projeto pela primeira vez, copie o arquivo de variáveis de ambiente:

```bash
cp .env.example .env
```

---

## Com Linux / macOS

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Iniciar o servidor
python manage.py runserver
```

Acesse: http://localhost:8000

---

## Com Windows
> [!CAUTION]
> NÃO TESTEI AINDA

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Iniciar o servidor
python manage.py runserver
```

Acesse: http://localhost:8000

---

## Com Docker

### Buildar a imagem

```bash
docker build -t portal-vestibulando-fatecano .
```

### Rodar o container

```bash
docker run -p 8000:8000 --env-file .env portal-vestibulando-fatecano
```

Acesse: http://localhost:8000

---

## Com Docker Compose

### Buildar e subir os containers

```bash
docker compose up --build
```

### Subir sem rebuildar

```bash
docker compose up
```
Acesse: http://localhost:8000

### Rodar em background

```bash
docker compose up -d
```

Acesse: http://localhost:8000

### Derrubar os containers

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
