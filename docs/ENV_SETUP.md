# Configuração de Variáveis de Ambiente

## Chave de API da OpenAI

Para usar o LangChain, você precisa configurar a chave de API da OpenAI.

### Obter a Chave de API

1. Acesse: https://platform.openai.com/api-keys
2. Faça login ou crie uma conta
3. Clique em "Create new secret key"
4. Copie a chave gerada (você não poderá vê-la novamente!)

### Configurar a Variável de Ambiente

#### Opção 1: Arquivo .env (Recomendado)

Crie um arquivo `.env` na raiz do projeto:

```bash
OPENAI_API_KEY=sk-...sua-chave-aqui...
```

**Importante:** O arquivo `.env` está no `.gitignore` e não será commitado.

#### Opção 2: Exportar no Terminal

```bash
export OPENAI_API_KEY="sk-...sua-chave-aqui..."
```

Para tornar permanente, adicione ao seu `~/.bashrc` ou `~/.zshrc`:

```bash
echo 'export OPENAI_API_KEY="sk-...sua-chave-aqui..."' >> ~/.zshrc
source ~/.zshrc
```

#### Opção 3: Configurar no Código (Não Recomendado)

```python
import os
os.environ["OPENAI_API_KEY"] = "sk-...sua-chave-aqui..."
```

**Atenção:** Nunca commite código com chaves de API hardcoded!

## Verificar a Configuração

Para verificar se a chave está configurada:

```bash
echo $OPENAI_API_KEY
```

Ou em Python:

```python
import os
print(os.getenv("OPENAI_API_KEY"))
```

## Variáveis Opcionais

### Organização da OpenAI

Se você faz parte de uma organização:

```bash
OPENAI_ORGANIZATION=org-...sua-organizacao...
```

### Modelo Padrão

Você pode definir um modelo padrão:

```bash
OPENAI_MODEL=gpt-4
```

## Segurança

**NUNCA:**
- Commite chaves de API no Git
- Compartilhe suas chaves publicamente
- Use a mesma chave em múltiplos projetos sem controle

**SEMPRE:**
- Use variáveis de ambiente
- Mantenha `.env` no `.gitignore`
- Rotacione chaves periodicamente
- Use diferentes chaves para desenvolvimento e produção

