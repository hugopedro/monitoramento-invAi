#!/bin/bash

# Script para iniciar o monitor de imóveis

echo "╔═══════════════════════════════════════════════════════╗"
echo "║     Monitor de Imóveis - Invistaii.com.br            ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Verifica se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale o Python 3."
    exit 1
fi

# Verifica se as dependências estão instaladas
if ! python3 -c "import requests" 2>/dev/null; then
    echo "📦 Instalando dependências..."
    pip3 install -r requirements.txt
fi

# Carrega variáveis do arquivo .env se existir
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Verifica se as variáveis de ambiente estão configuradas
if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$TELEGRAM_CHAT_ID" ]; then
    echo "⚠️  Variáveis de ambiente não configuradas!"
    echo ""
    echo "Configure com:"
    echo "  export TELEGRAM_BOT_TOKEN='seu_token'"
    echo "  export TELEGRAM_CHAT_ID='seu_chat_id'"
    echo ""
    echo "Ou crie um arquivo .env com as credenciais."
    echo ""
    read -p "Deseja continuar mesmo assim? (s/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        exit 1
    fi
fi

# Pergunta se deseja executar em background
echo ""
read -p "Executar em background? (s/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Ss]$ ]]; then
    echo "🚀 Iniciando monitor em background..."
    nohup python3 monitor_imoveis.py > output.log 2>&1 &
    PID=$!
    echo "✅ Monitor iniciado com PID: $PID"
    echo ""
    echo "Para ver os logs:"
    echo "  tail -f monitor_imoveis.log"
    echo ""
    echo "Para parar:"
    echo "  kill $PID"
    echo "  ou: pkill -f monitor_imoveis.py"
else
    echo "🚀 Iniciando monitor..."
    python3 monitor_imoveis.py
fi
