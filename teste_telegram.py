#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para verificar se o Telegram está configurado corretamente
"""

import os
import requests
import sys
from pathlib import Path

def load_env_file():
    """Carrega variáveis de ambiente do arquivo .env"""
    env_file = Path('.env')
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

# Carrega variáveis de ambiente do arquivo .env
load_env_file()

def testar_telegram():
    """Testa a conexão com o Telegram"""
    
    # Obtém credenciais
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN não configurado!")
        print("Configure com: export TELEGRAM_BOT_TOKEN='seu_token'")
        return False
    
    if not chat_id:
        print("❌ TELEGRAM_CHAT_ID não configurado!")
        print("Configure com: export TELEGRAM_CHAT_ID='seu_chat_id'")
        return False
    
    print(f"✅ Token encontrado: {token[:10]}...")
    print(f"✅ Chat ID encontrado: {chat_id}")
    print("\n🔄 Enviando mensagem de teste...")
    
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': '🎉 Teste de conexão bem-sucedido!\n\n✅ O monitor de imóveis está configurado corretamente e pronto para enviar notificações!'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        
        print("✅ Mensagem enviada com sucesso!")
        print("📱 Verifique seu Telegram para confirmar o recebimento.")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao enviar mensagem: {e}")
        print("\nVerifique:")
        print("1. Se o token está correto")
        print("2. Se o chat_id está correto")
        print("3. Se você já enviou ao menos uma mensagem para o bot")
        return False

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║     Teste de Configuração do Telegram                ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    sucesso = testar_telegram()
    sys.exit(0 if sucesso else 1)
