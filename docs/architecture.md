# Arquitetura do Banco de Dados

Este documento descreve as tabelas (entidades) construídas com o ORM do Django no app `core` e seus relacionamentos para gerenciar os dados do Vestibular das Fatecs. A normalização foi pensada para extrair entidades **independentes** e cruzar os seus dados em **métricas periódicas**.

## Diagrama Entidade-Relacionamento (ER)

Abaixo está o diagrama feito com **Mermaid.js** representando as tabelas do SQLite geradas com o Django ORM e suas restrições:

```mermaid
erDiagram
    FATEC ||--o{ CURSO_FATEC : "oferece"
    CURSO ||--o{ CURSO_FATEC : "é oferecido em"
    CURSO ||--o{ CURSO_ALIAS : "possui variações"
    CURSO_FATEC ||--o{ DEMANDA : "tem métricas"
    CURSO_FATEC ||--o{ NOTA_CORTE : "tem classificações"

    FATEC {
        int id PK
        string nome "UNIQUE"
        string codigo_unidade "UNIQUE, nullable"
        string cidade "nullable"
    }

    CURSO {
        int id PK
        string nome "UNIQUE — nome canônico atual"
    }

    CURSO_ALIAS {
        int id PK
        int curso_id FK
        string nome_original "UNIQUE — nome histórico ou variação tipográfica"
    }

    CURSO_FATEC {
        int id PK
        int fatec_id FK
        int curso_id FK
        string codigo_curso "UNIQUE, nullable — código do curso naquela unidade e período"
        string periodo "Ex: Manhã, Tarde, Noite, Integral, EaD"
        boolean ativo
    }

    DEMANDA {
        int id PK
        int curso_fatec_id FK
        int ano
        int semestre
        int vagas
        int inscritos
        float demanda
    }

    NOTA_CORTE {
        int id PK
        int curso_fatec_id FK
        int ano
        int semestre
        int posicao "Posição do candidato na classificação"
        string situacao "Classificado ou Suplente"
        float nota
        boolean afro "Afrodescendente"
        boolean escola_publica "Ingressante de Escola Pública"
    }
```

## Descrição das Tabelas

### `core_fatec` (Model `Fatec`)
Armazena as Faculdades de Tecnologia de forma centralizada. Como o processo pode envolver mais de 70 unidades no estado, a normalização impede termos o nome da instituição duplicado milhares de vezes nos registros numéricos.

- **nome**: Nome normalizado da Fatec (e.g., `"Fatec São Paulo"`). Único no banco.
- **codigo_unidade**: Código numérico da unidade extraído dos PDFs de classificação (e.g., `"71"` para Fatec Adamantina). Preenchido conforme os dados forem sendo importados.
- **cidade**: Cidade da unidade. Campo auxiliar para filtros geográficos futuros.

### `core_curso` (Model `Curso`)
Armazena o **nome canônico** de cada curso — ou seja, o nome oficial e atual. Muitas Fatecs compartilham o mesmo portfólio de cursos (como "Análise e Desenvolvimento de Sistemas" ou "Gestão Comercial"). Ter uma tabela independente de Curso é crucial para:

- Fazer consultas que mapeiam onde um curso específico é oferecido no estado inteiro.
- Simplificar o preenchimento de *dropdowns* (filtros de pesquisa) para o usuário do portal.

### `core_cursoalias` (Model `CursoAlias`)
Resolve o problema de nomes históricos e variações tipográficas. Um mesmo curso pode ter aparecido com nomes diferentes ao longo dos anos nos dados brutos (e.g., `"Processamento de Dados"` que em 2008 passou a se chamar `"Análise e Desenvolvimento de Sistemas"`).

Cada `CursoAlias` aponta para um `Curso` canônico. Durante a importação, se um nome bruto não for encontrado diretamente na tabela `Curso`, o sistema busca por um alias correspondente antes de criar um novo curso. Isso garante que o histórico de demanda desde 2007 seja unificado sob o mesmo curso, mesmo que o nome tenha mudado.

### `core_cursofatec` (Model `CursoFatec`)
Tabela pivot que resolve a relação **N:N** entre `Fatec` e `Curso`, mas com dados próprios da relação. Um mesmo curso (e.g., "Análise e Desenvolvimento de Sistemas") pode existir em várias unidades e em turnos diferentes — e cada combinação tem um **código de curso distinto**, conforme confirmado nos PDFs de classificação.

- **codigo_curso**: Código único do curso naquela unidade e período. Extraído dos PDFs de classificação, portanto pode ser `null` para registros históricos que vieram apenas da demanda. É preenchido automaticamente quando os dados de classificação são importados.
- **periodo**: Turno da oferta (Manhã, Tarde, Noite, Integral, EaD).
- **ativo**: Indica se o curso ainda é oferecido naquela unidade.

A restrição `unique_together = ("fatec", "curso", "periodo")` garante que não existam entradas duplicadas para a mesma combinação de unidade, curso e turno.

### `core_demanda` (Model `Demanda`)
Tabela fato que capta a foto da concorrência de um `CursoFatec` em um ano e semestre específicos. Os dados cobrem desde **2007 até o semestre atual**, permitindo análises de tendência histórica de demanda por curso e unidade.

- Guarda métricas vitais como a quantidade de `vagas` e o montante de `inscritos` para formular a verdadeira `demanda` candidato/vaga.
- A restrição `unique_together = ("curso_fatec", "ano", "semestre")` evita duplicatas ao reimportar semestres já existentes.

### `core_notacorte` (Model `NotaCorte`)
Tabela mais granular do sistema. Não guarda apenas "a nota de corte final", mas armazena a **posição individual de cada candidato** (classificado ou suplente) em determinado vestibular. Atualmente contempla os dados do **1º semestre de 2026**.

- **situacao**: Indica se o candidato foi `"Classificado"` ou `"Suplente"`. Extraído diretamente do PDF de classificação e preservado no CSV intermediário.
- **afro** / **escola_publica**: Booleanos independentes baseados no sistema de bônus do Centro Paula Souza. Um candidato pode ser afrodescendente E de escola pública simultaneamente — são flags que não se excluem.
- Com classificados e suplentes salvos, é possível calcular a nota mínima de aprovação, a nota do último suplente, a distribuição por cota e comparar com a expectativa do candidato.
- A restrição `unique_together = ("curso_fatec", "ano", "semestre", "posicao")` garante que a mesma posição não seja inserida duas vezes para o mesmo vestibular.

## Fluxo de Importação e Normalização

O sistema utiliza um módulo especializado em `core/normalization/` para garantir a integridade dos dados vindo de diferentes fontes (HTML, PDF, CSV). 

```
CSVs de Demanda (2007–2026)
    └─▶ normalization.fatecs.normalize_fatec_name()
    └─▶ normalization.cursos.normalize_curso_name()
    └─▶ resolver_curso()          # busca canônico → alias → cria novo
    └─▶ resolver_curso_fatec()    # busca ou cria CursoFatec (sem codigo_curso)
    └─▶ Demanda.update_or_create()

PDFs → CSVs de Classificados (2026/1)          # via scripts/classificados_pdf_para_csv.py
    └─▶ extrai classificados E suplentes (campo situacao preservado)
    └─▶ normalization.fatecs.normalize_fatec_name()
    └─▶ normalization.cursos.normalize_curso_name()
    └─▶ filtro: apenas Fatecs em data/metropolitana.txt
    └─▶ resolver_curso()          # mesmo fluxo
    └─▶ resolver_curso_fatec()    # preenche codigo_curso se ainda estava vazio
    └─▶ NotaCorte.update_or_create()  # salva situacao, nota, afro, escola_publica
```

## Como o ORM Lida com Isso

Como `Demanda` e `NotaCorte` apontam para `CursoFatec` via `ForeignKey`, e `CursoFatec` aponta para `Fatec` e `Curso`, o Django constrói laços reversos automaticamente. Exemplos de queries possíveis:

```python
# Toda a demanda histórica de uma Fatec
Fatec.objects.get(nome="Fatec São Paulo").cursos.all()  # CursoFatecs
# → a partir daqui: .demandas.all(), .notas_de_corte.all()

# Nota mínima de aprovação de um curso numa unidade em 2026/1
CursoFatec.objects.get(
    fatec__nome="Fatec São Paulo",
    curso__nome="Análise e Desenvolvimento de Sistemas",
    periodo="Noite"
).notas_de_corte.filter(ano=2026, semestre=1).order_by("-posicao").first().nota

# Todos os lugares onde ADS é oferecido no estado
Curso.objects.get(nome="Análise e Desenvolvimento de Sistemas").fatecs.filter(ativo=True)
```

## QuerySets Customizados

`Demanda` e `NotaCorte` possuem `QuerySet` customizados (`DemandaQuerySet` e `NotaCorteQuerySet`) que encapsulam as agregações usadas pelo dashboard.

### `DemandaQuerySet`

| Método | Descrição |
|---|---|
| `stats_por_ano()` | Agrupa por `ano`, somando vagas e inscritos e calculando a demanda média. Usado nos gráficos históricos. |
| `stats_ultimo_semestre()` | Retorna as estatísticas agregadas do período mais recente (`ano` + `semestre`). Usado nos cards de resumo do dashboard. |
| `top_cursos(ano, semestre, limit=10)` | Retorna os cursos mais concorridos em um período específico. |
| `top_fatecs(ano, semestre, limit=10)` | Retorna as Fatecs com maior demanda média em um período. |

```python
# Estatísticas anuais de uma Fatec para o gráfico
Demanda.objects.filter(curso_fatec__fatec=fatec).stats_por_ano()

# Dados do período mais recente para os cards
Demanda.objects.stats_ultimo_semestre()

# Top 10 cursos mais concorridos no último vestibular
Demanda.objects.top_cursos(ano=2026, semestre=1)
```

### `NotaCorteQuerySet`

| Método | Descrição |
|---|---|
| `comparacao_atual(ano, semestre, selected_fatec=None, limit=10)` | Retorna a nota média por curso (se fatec selecionada) ou por Fatec (visão geral), limitado a `limit` resultados. Usado no gráfico de notas de corte do dashboard. |

```python
# Notas médias por curso de uma Fatec em 2026/1
NotaCorte.objects.comparacao_atual(ano=2026, semestre=1, selected_fatec=fatec)

# Top 10 Fatecs por nota média em 2026/1 (visão geral)
NotaCorte.objects.comparacao_atual(ano=2026, semestre=1)
```

## Dashboard

A view `dashboard` em `core/views.py` consome os QuerySets customizados e passa os dados ao template em dois formatos:

- **`demanda_por_ano`** (lista de dicts) — serializado via tag `{{ demanda_por_ano|json_script:"data-demanda" }}` e consumido pelo `static/js/dashboard_charts.js` para renderizar os gráficos Chart.js.
- **`ultimo_periodo`** (dict) — dados do semestre mais recente, usado diretamente nos cards de resumo do template.

O template principal (`core/templates/core/dashboard.html`) é composto por includes em `core/templates/core/includes/`:

| Arquivo | Conteúdo |
|---|---|
| `_dashboard_header.html` | Formulário de filtro (Fatec + Curso) |
| `_dashboard_rankings.html` | Rankings de cursos e Fatecs (visão geral) |
| `_dashboard_stats_cards.html` | Cards com dados do último semestre |
| `_dashboard_charts.html` | Elementos `<canvas>` dos três gráficos |
| `_dashboard_course_details.html` | Tabelas de demanda e notas por curso |

## Testes

Todos os testes ficam em `tests/` e rodam via `pytest` (configurado em `pytest.ini`):

| Arquivo | Cobertura |
|---|---|
| `tests/test_models.py` | Models e QuerySets (`DemandaQuerySet`, `NotaCorteQuerySet`) |
| `tests/test_views.py` | Views HTTP, contexto e filtragem do dashboard |
| `tests/test_dashboard_filters.py` | Isolamento de dados por Fatec e curso |
| `tests/test_dashboard_logic.py` | Lógica de aggregação e rankings |
| `tests/test_calculadora.py` | Calculadora de aprovação |
| `tests/test_load_data.py` | Comando de importação de dados |
| `tests/test_classificados_pdf_para_csv.py` | Script de extração de PDFs |
| `tests/test_demanda_html_para_csv_por_unidade.py` | Script de extração de HTML |

Helpers compartilhados (criação de objetos de teste) ficam em `tests/conftest.py`.

```bash
# Rodar todos os testes
python -m pytest

# Rodar com output detalhado
python -m pytest -v
```