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