# 🎓 Portal do Vestibulando FATECANO

**Sistema Web para Simulação e Análise de Notas de Corte**

Projeto Integrador I, desenvolvido para a **Univesp (Universidade Virtual do Estado de São Paulo)**. Transforma os dados brutos do vestibular da Fatec — historicamente dispersos em PDFs e páginas de demanda — em um portal interativo que estima chances de aprovação e visualiza a evolução da concorrência.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-5.2-092E20)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC)
![Lint](https://img.shields.io/badge/lint-ruff-FCC21B)

---

## 🎯 O Problema

O candidato do vestibular da Fatec enfrenta grande dificuldade para entender suas chances reais de aprovação. Os dados históricos de classificação e demanda ficam dispersos em arquivos PDF não estruturados. Essa fragmentação gera insegurança e impede que o aluno tome uma decisão estratégica sobre qual curso, unidade ou período (Manhã, Tarde ou Noite) escolher de forma embasada.

## 💡 A Solução

Um sistema web que consolida os dados oficiais do vestibular (a partir de 2007) em um banco normalizado e os entrega em interfaces acessíveis. O usuário pode:

- Inserir sua nota (ou expectativa) e simular aprovação por curso, unidade e período aplicando as regras oficiais de desempate dos editais.
- Visualizar a evolução da concorrência em gráficos interativos (Chart.js).
- Explorar rankings de cursos e unidades mais concorridos no painel analítico.
- Consultar dicas e informações sobre o processo seletivo.

---

## ✨ Funcionalidades

**Páginas**

- `/inicio/` — Página inicial com estatísticas gerais (unidades, cursos, ofertas).
- `/calculadora/` — Simulador de aprovação a partir da nota do candidato.
- `/dashboard/` — Painel analítico filtrável por Fatec e curso (gráficos de demanda histórica, rankings, comparativos de notas de corte).
- `/dicas/` — Orientações para o vestibulando.
- `/sobre/` — Informações sobre o projeto.
- `/admin/` — Painel administrativo do Django (CRUD completo de todas as entidades).

---

## 🛠️ Stack

| Camada         | Ferramentas                                               |
| -------------- | --------------------------------------------------------- |
| **Backend**    | Django 5.2, Python 3.12, python-decouple                  |
| **Banco**      | SQLite (dump versionado em `data/core_dump.json`)         |
| **Frontend**   | HTML5, CSS3, JavaScript, Chart.js (server-side rendering) |
| **ETL**        | Python, pdfplumber (PDF → CSV; HTML → CSV)                |
| **Servidor**   | Gunicorn + WhiteNoise (produção)                          |
| **Qualidade**  | pytest, pytest-django, ruff, bandit, pip-audit            |
| **Containers** | Docker, docker-compose                                    |
| **Deploy**     | GitHub Actions (CI + CD), Oracle Cloud (SSH + GHCR)       |

---

## 📂 Estrutura do repositório

```
core/        App Django principal (models, views, calculadora, normalization, templates)
config/      Settings (base/development/production), URLs, WSGI/ASGI
scripts/     Pipeline de ETL: PDFs e HTMLs do vestibular → CSVs normalizados
data/        Dump JSON do banco, CSVs auxiliares e diretórios de entrada/saída do ETL
tests/       Suite pytest (calculadora, views, models, dashboard, ETL, load_data)
static/      CSS, JS e imagens
docs/        Documentação técnica detalhada
.github/     Workflows de CI (django_ci.yml) e deploy (deploy.yml)
```

---

## 🚀 Quick start

Requer Python 3.12+.

Também temos um `Makefile` com comandos mais usados.

```bash
git clone https://github.com/dre-decoder-bi/portal-vestibulando-fatecano.git
cd portal-vestibulando-fatecano

make install        # cria venv e instala requirements-dev.txt
make setup-env      # copia .env.example para .env
make migrate        # aplica migrações
make import-dump    # carrega o snapshot atual do banco (data/core_dump.json)
make run            # sobe o servidor em http://localhost:8000
```

Para criar um superusuário do admin: `make createsuperuser`.
Detalhes (Linux, Windows, Docker, troubleshooting) em **[docs/setup.md](docs/setup.md)**.

### 🐳 Docker

```bash
docker compose up --build
```

A aplicação fica disponível em `http://localhost:8000`. O arquivo `docker-compose.yml` monta o código e a pasta `data/` como volumes.

---

## 🧪 Testes & qualidade

```bash
make test           # pytest tests/ -v
make lint           # ruff check .
make format         # ruff format .
make sast           # bandit + pip-audit
```

A suíte cobre cálculos da calculadora, views (HTTP + contexto), models (agregações), filtros do dashboard, scripts de ETL e o management command `load_data`.

O workflow **`.github/workflows/django_ci.yml`** roda lint, checagem de migrações, pytest e SAST a cada push e pull request.

---

## 🔄 Pipeline de dados (ETL)

Os scripts em `scripts/` convertem os artefatos oficiais (PDFs de classificação e HTMLs de demanda) em CSVs prontos para serem importados pelo management command `load_data`.

```bash
make etl            # roda os dois scripts em sequência
make load-data      # importa os CSVs normalizados para o banco
```

Detalhes de entrada/saída e formato dos CSVs em **[docs/scripts.md](docs/scripts.md)**.

---

## 🗄️ Modelo de dados

Seis entidades capturam o histórico do vestibular:

```
Fatec ──< CursoFatec >── Curso ──< CursoAlias
              │
              ├──< Demanda      (vagas, inscritos, demanda por ano/semestre)
              └──< NotaCorte    (posição, nota, situação, ações afirmativas)
```

`CursoAlias` mantém a rastreabilidade de nomes históricos de cursos que mudaram com o tempo. ER completo, queries customizadas e justificativas de design em **[docs/architecture.md](docs/architecture.md)**.

---

## ☁️ Deploy

- **Oracle Cloud (OCI)** — `.github/workflows/deploy.yml` constrói a imagem Docker, publica no GHCR e faz deploy via SSH na VM (`docker run --restart unless-stopped`) após o CI passar.
- **Container local** — `docker compose up` reproduz a stack de produção.

Configurações sensíveis vêm de variáveis de ambiente (ver `.env.example`) lidas via `python-decouple`.

---

## 👥 Papéis e Responsabilidades da Equipe

- **Banco de Dados & Back-end:** Andressa Bortolace e Patrick Gomes
- **Extração de Dados (ETL):** Patrick Gomes e Andressa Bortolace
- **Front-end e QA:** Rodrigo Kojima, Patrick Gomes e Andressa Bortolace
- **Documentação e Pesquisa:** Mariana Fraga, Nathallya Ribeiro e João Matos
- **Audiovisual:** Leandro Matias, João Matos e Mayra Alencar

---

## 🤝 Contribuindo

- Commits pequenos e objetivos seguindo [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
- Pull Requests para mudanças que precisem de revisão do time.
- Issues para registrar tarefas e bugs.
- Antes de abrir o PR: `make lint` e `make test`.

---

## 📚 Documentação

| Documento                                        | Conteúdo                                                         |
| ------------------------------------------------ | ---------------------------------------------------------------- |
| **[docs/setup.md](docs/setup.md)**               | Setup detalhado (Linux, Windows, Docker, comandos do Makefile)   |
| **[docs/architecture.md](docs/architecture.md)** | Modelo de dados, ER, querysets customizadas, fluxos do dashboard |
| **[docs/scripts.md](docs/scripts.md)**           | Documentação do ETL (PDF/HTML → CSV)                             |
