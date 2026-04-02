# 🎓 Portal do Vestibulando FATECANO
**Sistema Web para Simulação e Análise de Notas de Corte**

Este repositório contém o código-fonte e a documentação do Projeto Integrador desenvolvido para a **Univesp (Universidade Virtual do Estado de São Paulo)**.

---

## 🎯 O Problema
Atualmente, o candidato do vestibular da Fatec enfrenta grande dificuldade para entender suas chances reais de aprovação. Os dados históricos de classificação e demanda ficam dispersos em arquivos PDF não estruturados. Essa fragmentação gera insegurança e impede que o aluno tome uma decisão estratégica sobre qual curso, unidade ou período (Manhã, Tarde ou Noite) escolher de forma embasada.

---

## 💡 A Solução
Desenvolver um sistema web que transforma os dados brutos do vestibular em informações acessíveis. Foco inicialmente para as unidades da Fatec na capital de São Paulo, o portal permite que o usuário:
- Insira a sua nota obtida (ou expectativa de nota) no sistema.
- Cruze essa informação com o histórico de notas de corte de diferentes cursos e turnos.
- Receba uma análise da probabilidade de aprovação baseada nas regras oficiais de desempate dos editais anteriores.
- Visualize a evolução da concorrência através de gráficos interativos.

---

## 🛠️ Tecnologias e Arquitetura
O projeto foi estruturado utilizando as seguintes tecnologias:
* **Framework Web:** Django
* **Extração de Dados (ETL):** Python
* **Banco de Dados:** SQLite
* **Front-end:** HTML5, CSS3, Chart.js (gráficos interativos)
* **Testes:** pytest + pytest-django
* **Controle de Versão:** Git e GitHub

---

## 📂 Estrutura de Pastas
* `/scripts` - Scripts em Python para Web Scraping, limpeza e padronização dos dados (ETL).
* `/data` - Armazenamento do banco de dados SQLite contendo o histórico consolidado.
* `/web` - Arquivos da interface de usuário e conexão com o Back-end.

---

## 👥 Papéis e Responsabilidades da Equipe
* **Banco de Dados & Back-end:** Andressa Bortolace e Patrick Gomes
* **Extração de Dados (ETL):** Patrick Gomes e Andressa Bortolace
* **Front-end e QA:** Rodrigo Kojima, Patrick Gomes e Andressa Bortolace
* **Documentação e Pesquisa:** Mariana Fraga, Nathallya Ribeiro e João Matos
* **Audiovisual:** Leandro Matias, João Matos e Mayra Alencar

---
## 🔥 Executando o projeto localmente
[Docs/setup.md](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/blob/main/docs/setup.md)

## ✍️ Boas praticas
Commits pequenos e objetivos
https://www.conventionalcommits.org/en/v1.0.0/ para descrição de commits
PullRequests se necessitar de revisão do time
Issues para criação dos cards

## 🧑‍💻 Documentações Tecnicas
Arquitetura do Sistema em: [Docs/architeture.md](https://github.com/dre-decoder-bi/portal-vestibulando-fatecano/blob/main/docs/architecture.md)

## 🚀 Funções Atuais
- **Início (`/`)**: Página inicial do portal.
- **Calculadora (`/calculadora/`)**: Simulação de aprovação com base na nota do candidato.
- **Dashboard (`/dashboard/`)**: Painel analítico com gráficos interativos de demanda histórica por ano, ranking de cursos e Fatecs mais concorridos, cards com dados do período mais recente e detalhamento por curso e unidade. Filtrável por Fatec e curso.
- **Dicas (`/dicas/`)**: Orientações para o vestibulando.
- **Sobre (`/sobre/`)**: Informações sobre o projeto.
- **Painel Admin (`/admin`)**: Interface completa para gerenciamento manual de todas as entidades.