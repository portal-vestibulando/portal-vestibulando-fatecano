# Execução de scripts

## Converter PDF de Classificação para .CSV
Entrada: pdf de classificação oficial
Saida: CSV com as colunas 
- codigo_curso
- curso
- periodo
- posição
- nota
- ações afirmativas
- escola publica

### Executando
Inserir o pdf na pasta data/classificados_pdf

#### Sem docker
```bash
python scripts/classificados_pdf_para_csv.py
```

A saida estara em data/output_classificados

#### Com docker
```bash
docker compose run --rm web python scripts/classificados_pdf_para_csv.py
```

A saida estara em data/output_classificados

## Converter HTML de Demanda para .CSV (por Unidade)
Entrada: Páginas HTML de demanda (scraping) organizadas por pastas de semestre.
Saída: CSVs individuais por unidade contendo o histórico de demanda.

Colunas:
- ano
- semestre
- unidade_original
- curso
- periodo
- inscritos
- vagas
- demanda

### Executando
Os arquivos HTML devem estar na pasta `data/demanda_scraping/` em subpastas como `20241/`, `20242/`, etc.

#### Sem docker
```bash
python scripts/demanda_html_para_csv_por_unidade.py
```

A saída estará em `data/output_demanda/`

#### Com docker
```bash
docker compose run --rm web python scripts/demanda_html_para_csv_por_unidade.py
```

A saída estará em `data/output_demanda/`
