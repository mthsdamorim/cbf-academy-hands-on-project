# Configuração dos Dados - StatsBomb Open Data

## 1. Estrutura de Pastas

Este projeto utiliza dados abertos da **StatsBomb** para análises de futebol. A estrutura esperada dentro da pasta `data` é:

```
data/
├── raw/                     # Dados brutos da StatsBomb
│   ├── competitions.json    # Lista de competições disponíveis
│   ├── matches/             # Informações de partidas organizadas por competição
│   ├── lineups/             # Escalações de cada partida
│   ├── events/              # Eventos detalhados de cada partida
│   └── three-sixty/         # Dados de rastreamento 360
├── database/                # Banco de dados processado
└── README.md               # Este arquivo
```

## 2. Obtendo os Dados

A pasta `raw` deve conter o conteúdo completo do repositório [StatsBomb Open Data](https://github.com/statsbomb/open-data).

### 2.1 Opção 1: Clone sem histórico Git (Recomendado)

Esta é a forma mais limpa de obter os dados sem interferir no controle de versão do projeto principal:

```bash
# Navegar até a pasta data
cd data

# Clonar apenas os arquivos, sem histórico Git
git clone --depth 1 --no-checkout https://github.com/statsbomb/open-data.git temp_statsbomb
cd temp_statsbomb
git sparse-checkout init --cone
git sparse-checkout set data
git checkout

# Mover o conteúdo para a pasta raw
mv data ../raw

# Limpar arquivos temporários
cd ..
rm -rf temp_statsbomb
```

### 2.2 Opção 2: Download e Extração Manual

Se preferir não usar Git:

```bash
# Baixar o arquivo ZIP do repositório
curl -L https://github.com/statsbomb/open-data/archive/refs/heads/master.zip -o statsbomb-data.zip

# Extrair apenas a pasta de dados
unzip statsbomb-data.zip "open-data-master/data/*"

# Mover para a pasta raw
mv open-data-master/data raw

# Limpar arquivos temporários
rm -rf open-data-master statsbomb-data.zip
```

### 2.3 Opção 3: Clone Simples e Cópia Seletiva

Método mais direto, mas baixa o histórico Git completo:

```bash
# Navegar até a pasta data
cd data

# Clonar o repositório em uma pasta temporária
git clone https://github.com/statsbomb/open-data.git temp_statsbomb

# Copiar apenas a pasta de dados
cp -r temp_statsbomb/data raw

# Remover a pasta temporária (incluindo .git)
rm -rf temp_statsbomb
```

## 3. Verificação

Após executar um dos métodos acima, verifique se a estrutura está correta:

```bash
# Verificar se os arquivos principais existem
ls -la data/raw/

# Deve mostrar:
# - competitions.json
# - events/
# - lineups/
# - matches/
# - three-sixty/
```

## 4. Links Úteis

- [Repositório StatsBomb Open Data](https://github.com/statsbomb/open-data)
- [Documentação da API StatsBomb](https://statsbomb.com/open-data/)
- [Especificação dos Dados](https://github.com/statsbomb/open-data/tree/master/doc)

## 5. Problemas Comuns

### Erro: "Comando git não encontrado"
Instale o Git através de: https://git-scm.com/downloads

### Erro: "Comando curl não encontrado"
- **macOS**: curl já vem instalado
- **Linux**: `sudo apt install curl` (Debian/Ubuntu) ou `sudo yum install curl` (RedHat/CentOS)
- **Windows**: use Git Bash ou WSL

### Pasta raw está vazia
Verifique se você executou todos os comandos na ordem correta e se há conexão com a internet.

---

**Última atualização**: Novembro 2025

