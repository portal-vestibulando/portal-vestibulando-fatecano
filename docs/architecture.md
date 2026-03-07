# Arquitetura do Banco de Dados

Este documento descreve as tabelas (entidades) construídas com o ORM do Django no app `core` e seus relacionamentos para gerenciar os dados do Vestibular das Fatecs. A normalização foi pensada para extrair entidades **independentes** e cruzar os seus dados em **métricas periódicas**.

## Diagrama Entidade-Relacionamento (ER)

Abaixo está o diagrama feito com **Mermaid.js** representando as tabelas do SQLite geradas com o Django ORM e suas restrições:

```mermaid
erDiagram
    FATEC ||--o{ DEMANDA : "tem as métricas"
    CURSO ||--o{ DEMANDA : "possui"
    FATEC ||--o{ NOTA_CORTE : "tem as classificações"
    CURSO ||--o{ NOTA_CORTE : "possui"

    FATEC {
        int id PK
        string nome "UNIQUE"
    }

    CURSO {
        int id PK
        string nome "UNIQUE"
    }

    DEMANDA {
        int id PK
        int fatec_id FK
        int curso_id FK
        int ano
        int semestre
        string periodo "Ex: Manhã, Tarde, Noite, Integral"
        int vagas
        int inscritos
        float demanda
    }

    NOTA_CORTE {
        int id PK
        int fatec_id FK
        int curso_id FK
        int ano
        int semestre
        string periodo
        int posicao "Posição do candidato na classificação"
        float nota
        string codigo_curso
        boolean acoes_afirmativas "Afrodescendente"
        boolean escola_publica "Ingressante de Escola Pública"
    }
```

## Descrição das Tabelas

### `core_fatec` (Model `Fatec`)
Armazena as Faculdades de Tecnologia de forma centralizada. Como o processo pode envolver mais de 70 unidades no estado, a normalização impede termos o nome da instituição duplicado milhares de vezes nos registros numéricos.
*   **nome**: O nome completo da Fatec (e.g., "São Paulo - Fatec Ipiranga - Pastor Enéas Tognini"). O campo é forçado no banco de dados a ser único para evitar conflitos na importação.

### `core_curso` (Model `Curso`)
Muitas Fatecs compartilham o mesmo portfólio de cursos (como "Análise e Desenvolvimento de Sistemas" ou "Gestão Comercial"). Ter uma tabela independente de Curso é crucial para:
*   Fazer consultas que mapeiam onde um curso específico é oferecido no estado inteiro.
*   Simplificar o preenchimento de *dropdowns* (filtros de pesquisa) para o usuário do portal.

### `core_demanda` (Model `Demanda`)
Esta é uma tabela fato (ou de relação N:N em alguns contextos) que capta a foto da concorrência de uma Fatec / Curso em um ano e semestre específicos. 
*   Esta tabela armazena a relação tripla única em um período: **Fatec X Curso X Periodo (Turno)** (Ex.: Fatec Itu, Gestão TI, Noite, 2026/1).
*   Guarda métricas vitais como a quantidade de `vagas` e o montante de `inscritos` para formular a verdadeira `demanda` candidato/vaga.

### `core_notacorte` (Model `NotaCorte`)
Esta é a tabela mais granular por natureza. Ela não guarda apenas "a nota de corte final", mas armazena a posição individual dos ingressantes em determinado período. Cada linha provém do histórico de notas dos classificados.
*   **acoes_afirmativas** / **escola_publica**: Campos booleanos baseados no sistema de cotas (bônus na nota) da banca do Centro Paula Souza.
*   Com todos os participantes salvos nesse modelo, é possível calcular em tempo de execução cruzamentos com a expectativa de nota do candidato.

## Como o ORM Lida com Isso

Dado que `Demanda` e `NotaCorte` apontam para `Fatec` via `ForeignKey`, o Django automaticamente constrói laços reversos injetados na classe `Fatec`. Assim, uma query como `Fatec.objects.get(id=1).demandas.all()` funciona em segundo plano como uma subconsulta `SELECT * FROM core_demanda WHERE fatec_id = 1`. 
O mesmo comportamento de filtro reverso (também conhecido como *Related Manager*) também é injetado sobre os cursos da base de dados.
