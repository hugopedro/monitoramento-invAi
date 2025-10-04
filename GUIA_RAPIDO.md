# 🚀 Guia Rápido de Configuração

## Passo 1: Executar o Script de Configuração

Execute este comando para instalar tudo automaticamente:

```bash
./configurar.sh
```

Este script irá:
- ✅ Instalar o pip (se necessário)
- ✅ Instalar as dependências Python
- ✅ Criar o arquivo `.env` com template

---

## Passo 2: Configurar as Credenciais do Telegram

### 2.1 - Criar um Bot no Telegram

1. Abra o Telegram
2. Procure por **@BotFather**
3. Envie o comando `/newbot`
4. Escolha um nome para seu bot (ex: "Monitor de Imóveis")
5. Escolha um username (ex: "meu_monitor_imoveis_bot")
6. **Guarde o TOKEN que o BotFather enviar** (algo como: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2.2 - Obter o Chat ID

1. Envie uma mensagem qualquer para o bot que você acabou de criar
2. Abra este link no navegador (substitua `<SEU_TOKEN>` pelo token que você recebeu):
   ```
   https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
   ```
3. Procure por algo como: `"chat":{"id":123456789`
4. **Guarde esse número** (seu Chat ID)

### 2.3 - Editar o arquivo .env

Abra o arquivo `.env` para editar:

```bash
nano .env
```

Substitua `seu_token_aqui` e `seu_chat_id_aqui` pelos valores reais:

```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

Salve e feche:
- Pressione `Ctrl+O` para salvar
- Pressione `Enter` para confirmar
- Pressione `Ctrl+X` para sair

---

## Passo 3: Testar a Configuração

Execute o teste:

```bash
python3 teste_telegram.py
```

Se tudo estiver correto, você receberá uma mensagem no Telegram! 🎉

---

## Passo 4: Iniciar o Monitor

```bash
./iniciar_monitor.sh
```

Quando perguntado se deseja executar em background, escolha:
- **s** - Para rodar em segundo plano (você pode fechar o terminal)
- **n** - Para rodar no terminal (você verá os logs em tempo real)

---

## 🔧 Resolução de Problemas

### Erro: "pip3 não encontrado"

Execute:
```bash
sudo apt update
sudo apt install python3-pip
```

### Erro: "Credenciais do Telegram não configuradas"

Verifique se o arquivo `.env` existe e contém os valores corretos:
```bash
cat .env
```

### Não recebo notificações

1. Certifique-se de ter enviado pelo menos UMA mensagem para o bot antes
2. Teste com: `python3 teste_telegram.py`
3. Verifique os logs: `tail -f monitor_imoveis.log`

---

## 📝 Ajustar Filtros de Busca

Edite o arquivo `config.py` para mudar:
- Cidades e bairros
- Número de quartos
- Faixa de preço
- Área mínima/máxima

---

## ✅ Pronto!

Agora seu monitor está rodando e você receberá notificações via Telegram sempre que um novo imóvel for encontrado! 🏠📱

