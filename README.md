# Monitor de Imóveis - Invistaii.com.br

Sistema de monitoramento automático que detecta novos imóveis no site invistaii.com.br e envia notificações via Telegram.

## 🎯 Funcionalidades

- ✅ Monitora automaticamente a API do invistaii.com.br
- ✅ Detecta imóveis novos comparando códigos
- ✅ Envia notificações com fotos via Telegram
- ✅ Configuração flexível de filtros de busca
- ✅ Log de todas as operações
- ✅ Armazena histórico de imóveis já vistos

## 📋 Pré-requisitos

- Python 3.7 ou superior
- Conta no Telegram
- Bot do Telegram (criado via @BotFather)

## 🚀 Instalação

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Criar seu bot no Telegram

1. Abra o Telegram e procure por **@BotFather**
2. Envie o comando `/newbot`
3. Siga as instruções para criar seu bot
4. Guarde o **token** fornecido

### 3. Obter seu Chat ID

1. Envie uma mensagem qualquer para o bot que você criou
2. Acesse esta URL no navegador (substituindo SEU_TOKEN):
   ```
   https://api.telegram.org/botSEU_TOKEN/getUpdates
   ```
3. Procure por `"chat":{"id":123456789` e guarde esse número

### 4. Configurar variáveis de ambiente

Crie um arquivo `.env` (copie do .env.example):

```bash
cp .env.example .env
```

Edite o arquivo `.env` e coloque suas credenciais:

```
TELEGRAM_BOT_TOKEN=8408428417:AAGtuJRDytRtuziEhryJssmYxF5QTuXm9W0
TELEGRAM_CHAT_ID=1461115155
```

Ou exporte diretamente no terminal:

```bash
export TELEGRAM_BOT_TOKEN="seu_token_aqui"
export TELEGRAM_CHAT_ID="seu_chat_id_aqui"
```

## ⚙️ Configuração

Edite o arquivo `config.py` para ajustar os filtros de busca:

```python
FILTROS_BUSCA = {
    "finalidade": ["venda"],  # ou "locacao"
    "tipos": ["apartamento"],  # tipo de imóvel
    "cidades": ["santos"],    # cidades de interesse
    "bairros": [
        "aparecida",
        "boqueirao",
        "embare",
        "gonzaga"
    ],
    "param": ["2-quartos"],   # filtros adicionais
    "area": ["70", 0],        # área mínima e máxima
    "valor": [0, "380.000,00"]  # faixa de preço
}

# Intervalo de verificação em minutos
INTERVALO_VERIFICACAO = 15
```

## 🏃 Executando

### Modo normal (foreground)

```bash
python3 monitor_imoveis.py
```

### Modo background (Linux)

```bash
nohup python3 monitor_imoveis.py > output.log 2>&1 &
```

Para parar:
```bash
pkill -f monitor_imoveis.py
```

## 📱 Exemplo de Notificação

Quando um novo imóvel for detectado, você receberá uma mensagem assim:

```
🏠 NOVO IMÓVEL DISPONÍVEL!

📋 Código: 36262
📍 Apartamento à venda no bairro Embaré

🏘️ Localização: Embaré - Santos
💵 Valor: R$ 349.000,00
💰 Valor anterior: R$ 405.000,00
🏢 Condomínio: R$ 640,00

📐 Área: 79,00 m²
🛏️ Quartos: 2
🚗 Vagas: 1

🔗 Ver detalhes: https://www.invistaii.com.br/imovel/36262
```

## 📝 Arquivos Gerados

- `imoveis_conhecidos.json` - Histórico de códigos de imóveis já vistos
- `monitor_imoveis.log` - Log de todas as operações
- `output.log` - Saída do programa (se executado em background)

## 🔧 Troubleshooting

### Erro: "Credenciais do Telegram não configuradas"

Verifique se você configurou corretamente as variáveis de ambiente `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID`.

### Não está recebendo notificações

1. Teste se o bot funciona enviando uma mensagem diretamente:
   ```bash
   curl -X POST "https://api.telegram.org/bot<SEU_TOKEN>/sendMessage" \
        -d "chat_id=<SEU_CHAT_ID>&text=Teste"
   ```

2. Verifique os logs em `monitor_imoveis.log`

### Como resetar o histórico

Para começar do zero e ser notificado de todos os imóveis novamente:

```bash
rm imoveis_conhecidos.json
```

## 📊 Logs

O sistema registra todas as operações:

```bash
# Ver logs em tempo real
tail -f monitor_imoveis.log

# Ver últimas 50 linhas
tail -n 50 monitor_imoveis.log
```

## 🎯 Tipos de Imóveis Disponíveis

Segundo a API, você pode filtrar por:

- Apartamento, Casa, Kitnet, Flat, Loft
- Cobertura, Sobrado, Studio
- Terreno, Loja, Sala Comercial
- E muitos outros (veja a API `retornar-parametros-gerais`)

## 🌟 Dicas

1. **Primeira execução**: Na primeira vez, o sistema carrega todos os imóveis existentes sem enviar notificações. Isso evita spam.

2. **Intervalo de verificação**: Não coloque um intervalo muito curto (menos de 5 minutos) para não sobrecarregar a API.

3. **Múltiplos filtros**: Você pode executar múltiplas instâncias do monitor com filtros diferentes.

4. **WhatsApp**: Se preferir WhatsApp ao invés de Telegram, você pode adaptar o código para usar a API do Twilio ou similar.

## 📜 Licença

Este projeto é fornecido como está, para uso pessoal.

## 🤝 Contribuições

Sugestões e melhorias são bem-vindas!

## 📧 Suporte

Em caso de dúvidas, verifique:
1. Os logs do sistema
2. Se as credenciais do Telegram estão corretas
3. Se os filtros de busca estão adequados

---

**Desenvolvido para monitorar imóveis de forma automatizada e eficiente! 🏠📱**
