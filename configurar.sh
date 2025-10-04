#!/bin/bash

echo "╔═══════════════════════════════════════════════════════╗"
echo "║     Configuração do Monitor de Imóveis                ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# 1. Instalar pip se necessário
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null 2>&1; then
    echo "📦 Instalando pip..."
    sudo apt update
    sudo apt install -y python3-pip
fi

# 2. Instalar dependências
echo "📦 Instalando dependências Python..."
pip3 install -r requirements.txt || python3 -m pip install -r requirements.txt

# 3. Criar arquivo .env se não existir
if [ ! -f .env ]; then
    echo ""
    echo "📝 Criando arquivo de configuração .env..."
    cat > .env << 'EOF'
# Configurações do Bot do Telegram
TELEGRAM_BOT_TOKEN=8408428417:AAGtuJRDytRtuziEhryJssmYxF5QTuXm9W0
TELEGRAM_CHAT_ID=1461115155
EOF
    echo "✅ Arquivo .env criado!"
    echo ""
    echo "⚠️  IMPORTANTE: Edite o arquivo .env e adicione suas credenciais:"
    echo "   nano .env"
    echo ""
    echo "Como obter as credenciais:"
    echo "  1. Token do Bot:"
    echo "     - Abra o Telegram e procure @BotFather"
    echo "     - Envie /newbot e siga as instruções"
    echo "     - Copie o token fornecido"
    echo ""
    echo "  2. Chat ID:"
    echo "     - Envie uma mensagem ao seu bot"
    echo "     - Acesse: https://api.telegram.org/bot<SEU_TOKEN>/getUpdates"
    echo "     - Procure por \"chat\":{\"id\":123456789"
    echo "     - Use esse número como TELEGRAM_CHAT_ID"
    echo ""
else
    echo "✅ Arquivo .env já existe"
fi

echo ""
echo "╔═══════════════════════════════════════════════════════╗"
echo "║  Configuração concluída!                              ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo "Próximos passos:"
echo "  1. Edite o arquivo .env com suas credenciais:"
echo "     nano .env"
echo ""
echo "  2. Teste o bot do Telegram:"
echo "     python3 teste_telegram.py"
echo ""
echo "  3. Inicie o monitor:"
echo "     ./iniciar_monitor.sh"
echo ""

