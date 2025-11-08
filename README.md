# CBF Academy - Hands-On Project

Projeto prático da CBF Academy para o curso **Fundamentos da Inteligência Artificial no Futebol** ministrado em Outubro de 2025.

## Sobre o Projeto

Este projeto demonstra a aplicação de técnicas de ciência de dados e inteligência artificial na análise de dados de futebol, utilizando dados abertos da [StatsBomb](https://github.com/statsbomb/open-data). O foco está em três pilares principais:

1. **Análise Exploratória**: Compreensão dos dados de eventos, competições e partidas
2. **Machine Learning**: Clusterização de jogadores e classificação de eventos
3. **LangChain & SQL Agents**: Consultas em linguagem natural sobre dados estruturados

## Setup Inicial

### Pré-requisitos

- Python 3.13+
- Poetry (gerenciador de dependências)

### Instalação

1. Clone o repositório:

```bash
git clone https://github.com/mthsdamorim/cbf-academy-hands-on-project.git
cd cbf-academy-hands-on-project
```

2. Instale as dependências com Poetry:

```bash
poetry install
```

3. Ative o ambiente virtual:

```bash
poetry shell
```

### Configuração da API OpenAI

Para usar o LangChain com agentes SQL, configure sua chave da OpenAI:

```bash
# Crie um arquivo .env na raiz do projeto
echo "OPENAI_API_KEY=sk-sua-chave-aqui" > .env
```

Consulte a [documentação completa de variáveis de ambiente](docs/ENV_SETUP.md) para mais opções.

### Obtendo os Dados

#### Opção 1: Download do Banco de Dados (Recomendado)

Baixe o banco SQLite pré-populado:

[Download football.db (Google Drive)](https://drive.google.com/file/d/1i92E8uemjP0rdnqx7-c6La4_GiH6CS4C/view?usp=sharing)

```bash
# Mover para o local correto
mv ~/Downloads/football.db data/database/football.db
```

#### Opção 2: Criar do Zero

1. Baixe os dados brutos da StatsBomb seguindo as [instruções na pasta data](data/README.md)
2. Execute os scripts de ETL:

```bash
# Carregar competições e partidas
python scripts/load_competitions_and_matches.py

# Carregar eventos de uma competição específica
python scripts/load_events_from_competition.py --competition_id 11 --season_id 90
```

Consulte a [documentação do banco de dados](data/database/README.md) para mais detalhes.

## Estrutura do Projeto

```
cbf-academy-hands-on-project/
├── data/                          # Dados brutos e processados
│   ├── raw/                       # Dados JSON da StatsBomb
│   ├── database/                  # Banco SQLite
│   └── README.md                  # Guia de configuração dos dados
├── docs/                          # Documentação adicional
│   ├── ENV_SETUP.md              # Configuração de variáveis de ambiente
│   └── external/                  # Especificações da StatsBomb (PDFs)
├── notebooks/                     # Jupyter Notebooks
│   ├── 1_analise_exploratoria.ipynb
│   ├── 2_clusterizacao.ipynb
│   ├── 3_classifcacao.ipynb
│   ├── EXTRA_langchain_sql_agent.ipynb
│   └── validation/                # Notebooks de validação
├── scripts/                       # Scripts Python
│   ├── load_competitions_and_matches.py
│   ├── load_events_from_competition.py
│   ├── ask_database.py
│   └── database/                  # Utilitários de conversão
├── sql/                          # Definições SQL (DDL)
├── src/                          # Código-fonte do pacote
│   └── cbf_academy_hands_on_project/
│       ├── models/               # Modelos Pydantic
│       ├── db/                   # Camada de acesso a dados
│       ├── event_loader.py       # Carregador de eventos
│       └── sql_agent.py          # Agente LangChain SQL
├── tests/                        # Testes unitários
├── pyproject.toml                # Configuração do Poetry
└── README.md                     # Este arquivo
```

## Notebooks

### 1. Análise Exploratória

**Arquivo**: `notebooks/1_analise_exploratoria.ipynb`

Introdução aos dados da StatsBomb com análises estatísticas e visualizações sobre:
- Competições e temporadas disponíveis
- Distribuição de eventos por tipo
- Análise de partidas e resultados

### 2. Clusterização

**Arquivo**: `notebooks/2_clusterizacao.ipynb`

Aplicação de algoritmos de aprendizado não supervisionado para:
- Agrupamento de jogadores por características de jogo
- Identificação de perfis táticos
- Análise de padrões de eventos

### 3. Classificação

**Arquivo**: `notebooks/3_classifcacao.ipynb`

Desenvolvimento de modelos preditivos com:
- Classificação de eventos (passes bem-sucedidos, chutes a gol, etc.)
- Feature engineering sobre dados de eventos
- Avaliação de modelos (XGBoost, Random Forest, etc.)
- Interpretabilidade com SHAP

### 4. EXTRA: LangChain SQL Agent

**Arquivo**: `notebooks/EXTRA_langchain_sql_agent.ipynb`

Demonstração de agentes conversacionais que:
- Interpretam perguntas em linguagem natural
- Geram queries SQL automaticamente
- Consultam o banco de dados SQLite
- Retornam respostas contextualizadas

**Exemplo de uso**:
```python
resposta = agent.run("Quantos gols foram marcados na Premier League?")
```

## Scripts Principais

### ask_database.py

Utilitário de linha de comando para fazer perguntas ao banco usando LangChain:

```bash
python scripts/ask_database.py "Quais são as 5 competições com mais partidas?"
```

### load_competitions_and_matches.py

Pipeline ETL para criar o banco e carregar competições e partidas:

```bash
python scripts/load_competitions_and_matches.py
```

### load_events_from_competition.py

Carrega eventos de uma competição/temporada específica:

```bash
python scripts/load_events_from_competition.py \
  --competition_id 11 \
  --season_id 90 \
  --clean_all
```

## Uso do Pacote Python

O projeto pode ser usado como biblioteca Python:

```python
from cbf_academy_hands_on_project.db.database import LocalDatabase
from cbf_academy_hands_on_project.models import Competition, Match, Event
from cbf_academy_hands_on_project.sql_agent import create_sql_agent

# Conectar ao banco
db = LocalDatabase("data/database/football.db")

# Carregar dados
competitions = db.fetch_all("SELECT * FROM competition LIMIT 5")

# Usar SQL Agent
agent = create_sql_agent(db)
response = agent.run("Quantas partidas temos no banco?")
```

## Tecnologias Utilizadas

**Análise de Dados**:
- Pandas, NumPy
- Matplotlib, Seaborn
- Scipy

**Machine Learning**:
- Scikit-learn
- XGBoost
- SHAP (interpretabilidade)

**Dados e ETL**:
- SQLite
- Pydantic (validação de dados)
- JSON

**LLMs e Agentes**:
- LangChain
- OpenAI API

**Desenvolvimento**:
- Poetry (gerenciamento de dependências)
- Jupyter Notebooks
- Black, isort (formatação de código)

## Documentação Adicional

- [Configuração dos Dados](data/README.md) - Como obter dados da StatsBomb
- [Banco de Dados](data/database/README.md) - Estrutura e uso do SQLite
- [Variáveis de Ambiente](docs/ENV_SETUP.md) - Configuração da API OpenAI
- [Especificações StatsBomb](docs/external/) - Documentação oficial dos dados (PDFs)

## Licença

Este projeto é para fins educacionais. Os dados da StatsBomb estão sujeitos à [licença própria](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf).

---
