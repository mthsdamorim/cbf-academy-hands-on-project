# Banco de Dados SQLite

## 1. Visão Geral

Este banco de dados SQLite (`football.db`) é o **coração do projeto de análise de dados de futebol**. Ele armazena todos os dados estruturados extraídos dos arquivos JSON da StatsBomb, organizados em tabelas relacionais otimizadas para consultas analíticas.

## 2. Importância no Projeto

### 2.1. Integração com LangChain

O banco de dados é essencial para demonstrar o uso do **LangChain** na criação de agentes conversacionais que interagem com dados estruturados:

- **SQL Agents**: Permite que modelos de linguagem (LLMs) gerem queries SQL automaticamente a partir de perguntas em linguagem natural
- **Consultas Inteligentes**: Agentes podem explorar o schema, entender relacionamentos entre tabelas e responder perguntas complexas sobre futebol
- **Análise Conversacional**: Usuários podem fazer perguntas como "Quantos gols foram marcados na Premier League em 2020?" e receber respostas baseadas em dados reais

### 2.2. Simulação de Ambiente de Produção

Este projeto simula um **ambiente de produção real** de engenharia de dados, onde normalmente utilizaríamos:

- **Cloud Data Warehouses**: BigQuery (Google Cloud), Redshift (AWS), Snowflake, Azure Synapse
- **Data Lakes**: S3, Google Cloud Storage, Azure Data Lake
- **Pipelines ETL**: Airflow, dbt, Dataflow

Aqui, usamos **SQLite** como uma alternativa local que mantém os mesmos conceitos:
- Schema estruturado e normalizado
- Queries SQL padrão
- Modelagem dimensional (fatos e dimensões)
- Otimização de consultas

## 3. Estrutura do Banco

O banco contém três tabelas principais:

```
football.db
├── competition      # Competições (Premier League, La Liga, etc.)
├── match           # Informações de cada partida
└── event           # Eventos detalhados durante as partidas
```

### Tabela: `competition`
Informações sobre competições de futebol (ligas, copas, etc.)

### Tabela: `match`
Dados de cada partida: times, placar, estádio, árbitros, etc.

### Tabela: `event`
Eventos granulares: passes, chutes, faltas, gols, substituições, etc.
*Esta é a tabela mais volumosa, contendo milhares de eventos por partida.*

## 4. Como Criar o Banco de Dados

### Pré-requisitos

1. **Dados brutos da StatsBomb**: A pasta `raw` deve estar populada com os dados JSON
   - 📖 Consulte o [README principal da pasta data](../README.md) para instruções de como obter os dados

2. **Ambiente Python configurado**: Certifique-se de ter todas as dependências instaladas

### Passo a Passo

#### 4.1 Carregar Competições e Partidas

Este script cria o banco de dados, as tabelas e carrega competições e partidas:

```bash
# A partir da raiz do projeto
python scripts/load_competitions_and_matches.py
```

**O que este script faz:**
- Remove banco existente (se houver)
- Cria estrutura de tabelas (`competition`, `match`, `event`)
- Carrega dados de competições (`competitions.json`)
- Carrega dados de partidas (arquivos em `matches/`)
- Gera arquivos SQL DDL na pasta `sql/`

#### 4.2 Carregar Eventos de uma Competição

Devido ao grande volume de eventos, carregamos por competição/temporada:

```bash
# Exemplo: Carregar eventos da Premier League 2020/21
python scripts/load_events_from_competition.py --competition_id 11 --season_id 90

# Para limpar eventos existentes antes de carregar
python scripts/load_events_from_competition.py --competition_id 11 --season_id 90 --clean_all
```

**Parâmetros:**
- `--competition_id`: ID da competição (encontrado na tabela `competition`)
- `--season_id`: ID da temporada
- `--clean_all`: (Opcional) Remove todos os eventos antes de inserir novos

**O que este script faz:**
- Busca partidas da competição/temporada especificada
- Carrega eventos de cada partida (arquivos em `events/`)
- Processa e insere eventos no banco
- Exibe estatísticas sobre os dados carregados

### 4.3 Tempo Estimado

- **Competições e Partidas**: ~30 segundos
- **Eventos (por competição/temporada)**: 5-15 minutos (depende do número de partidas)

## 5. Download Direto (Recomendado)

### Opção Rápida: Banco Pré-Populado

Caso prefira **economizar tempo** e não precise popular a pasta `raw` nem executar os scripts ETL, você pode baixar diretamente o arquivo de banco de dados já processado e pronto para uso:

🔗 **[Download football.db (Google Drive)](https://drive.google.com/file/d/1i92E8uemjP0rdnqx7-c6La4_GiH6CS4C/view?usp=sharing)**

Este arquivo contém exatamente os mesmos dados utilizados na aula, com todas as competições, partidas e eventos já carregados.

### Como usar o arquivo baixado:

```bash
# 1. Baixar o arquivo do Google Drive
# 2. Mover para a pasta correta
mv ~/Downloads/football.db data/database/football.db

# 3. Verificar a integridade
sqlite3 data/database/football.db "SELECT COUNT(*) FROM competition;"
```

## 6. Verificação

Após criar ou baixar o banco, verifique se está funcionando:

```bash
# Verificar estrutura
sqlite3 data/database/football.db ".tables"

# Contar registros
sqlite3 data/database/football.db "SELECT 'Competições: ' || COUNT(*) FROM competition;"
sqlite3 data/database/football.db "SELECT 'Partidas: ' || COUNT(*) FROM match;"
sqlite3 data/database/football.db "SELECT 'Eventos: ' || COUNT(*) FROM event;"
```

## 7. Exemplos de Consultas

```sql
-- Top 10 competições por número de partidas
SELECT 
    competition_name,
    COUNT(*) as total_partidas
FROM match
GROUP BY competition_name
ORDER BY total_partidas DESC
LIMIT 10;

-- Tipos de eventos mais comuns
SELECT 
    type_name,
    COUNT(*) as quantidade
FROM event
GROUP BY type_name
ORDER BY quantidade DESC
LIMIT 10;

-- Eventos de uma partida específica
SELECT 
    minute,
    second,
    type_name,
    team_name,
    player_name
FROM event
WHERE match_id = 3794687
ORDER BY minute, second;
```

## 8. Ferramentas Recomendadas

Para explorar o banco de dados visualmente:

- **[DB Browser for SQLite](https://sqlitebrowser.org/)** - GUI gratuita e multiplataforma
- **[DBeaver](https://dbeaver.io/)** - Cliente universal de banco de dados
- **VS Code Extension**: SQLite Viewer
- **Linha de comando**: `sqlite3 data/database/football.db`


## 9. Links Relacionados

- [README Principal - Dados Raw](../README.md)
- [Script: load_competitions_and_matches.py](../../scripts/load_competitions_and_matches.py)
- [Script: load_events_from_competition.py](../../scripts/load_events_from_competition.py)
- [Notebook: Agente SQL com LangChain](../../notebooks/EXTRA_langchain_sql_agent.ipynb)

## 10. Problemas Comuns

### Erro: "No such table: competition"
O banco não foi criado corretamente. Execute `load_competitions_and_matches.py` primeiro.

### Erro: "Database is locked"
Outro processo está usando o banco. Feche todas as conexões e tente novamente.

### Banco muito lento
- Verifique se há índices criados nas colunas mais consultadas
- Considere usar `ANALYZE` para atualizar estatísticas
- Para datasets muito grandes, migre para PostgreSQL

### Arquivo corrompido
Delete o arquivo `.db` e recrie usando os scripts ETL.

---

**Última atualização**: Novembro 2025
