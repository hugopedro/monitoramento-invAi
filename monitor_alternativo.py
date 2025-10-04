#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor alternativo que usa web scraping como fallback
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Set, List, Dict
import os
from pathlib import Path
import re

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

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor_alternativo.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class MonitorAlternativo:
    """Monitor que usa web scraping como alternativa à API"""
    
    def __init__(self):
        self.telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.codigos_conhecidos: Set[int] = set()
        self.db_file = Path('imoveis_conhecidos_alt.json')
        self.base_url = "https://www.invistaii.com.br"
        
        # Carrega códigos já conhecidos
        self._carregar_codigos_conhecidos()
    
    def _carregar_codigos_conhecidos(self):
        """Carrega os códigos de imóveis já conhecidos do arquivo"""
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.codigos_conhecidos = set(data.get('codigos', []))
                    logger.info(f"Carregados {len(self.codigos_conhecidos)} imóveis conhecidos")
            except Exception as e:
                logger.error(f"Erro ao carregar códigos conhecidos: {e}")
                self.codigos_conhecidos = set()
        else:
            logger.info("Arquivo de imóveis conhecidos não existe. Será criado.")
    
    def _salvar_codigos_conhecidos(self):
        """Salva os códigos de imóveis conhecidos no arquivo"""
        try:
            data = {
                'codigos': list(self.codigos_conhecidos),
                'ultima_atualizacao': datetime.now().isoformat()
            }
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug(f"Salvos {len(self.codigos_conhecidos)} códigos conhecidos")
        except Exception as e:
            logger.error(f"Erro ao salvar códigos conhecidos: {e}")
    
    def buscar_imoveis_scraping(self) -> List[Dict]:
        """Busca imóveis usando web scraping"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            # URLs para scraping
            urls = [
                f"{self.base_url}/venda/apartamento/santos",
                f"{self.base_url}/venda/apartamento/santos/gonzaga",
                f"{self.base_url}/venda/apartamento/santos/boqueirao",
                f"{self.base_url}/venda/apartamento/santos/embare"
            ]
            
            imoveis = []
            
            for url in urls:
                logger.info(f"Fazendo scraping de: {url}")
                try:
                    response = requests.get(url, headers=headers, timeout=30)
                    response.raise_for_status()
                    
                    # Extrai códigos de imóveis da página
                    codigos = re.findall(r'/imovel/(\d+)', response.text)
                    
                    for codigo in codigos:
                        codigo_int = int(codigo)
                        if codigo_int not in [i.get('codigo') for i in imoveis]:
                            imoveis.append({
                                'codigo': codigo_int,
                                'titulo': f'Imóvel código {codigo}',
                                'url': f"{self.base_url}/imovel/{codigo}",
                                'fonte': 'scraping'
                            })
                    
                    time.sleep(1)  # Delay entre requisições
                    
                except Exception as e:
                    logger.error(f"Erro ao fazer scraping de {url}: {e}")
                    continue
            
            logger.info(f"Encontrados {len(imoveis)} imóveis via scraping")
            return imoveis
            
        except Exception as e:
            logger.error(f"Erro geral no scraping: {e}")
            return []
    
    def detectar_novos_imoveis(self, imoveis: List[Dict]) -> List[Dict]:
        """Detecta imóveis novos comparando com os códigos conhecidos"""
        novos = []
        
        for imovel in imoveis:
            codigo = imovel.get('codigo')
            if codigo and codigo not in self.codigos_conhecidos:
                novos.append(imovel)
                self.codigos_conhecidos.add(codigo)
        
        if novos:
            logger.info(f"Detectados {len(novos)} novos imóveis!")
            self._salvar_codigos_conhecidos()
        
        return novos
    
    def enviar_notificacao_telegram(self, mensagem: str):
        """Envia notificação via Telegram"""
        if not self.telegram_bot_token or not self.telegram_chat_id:
            logger.warning("Credenciais do Telegram não configuradas. Notificação não enviada.")
            return
        
        try:
            base_url = f"https://api.telegram.org/bot{self.telegram_bot_token}"
            url = f"{base_url}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': mensagem
            }
            
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info("Notificação enviada com sucesso!")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao enviar notificação: {e}")
    
    def formatar_mensagem_imovel(self, imovel: Dict) -> str:
        """Formata os dados do imóvel para a mensagem de notificação"""
        codigo = imovel.get('codigo', 'N/A')
        titulo = imovel.get('titulo', 'Sem título')
        url = imovel.get('url', f"{self.base_url}/imovel/{codigo}")
        
        mensagem = f"""🏠 NOVO IMÓVEL DETECTADO!

📋 Código: {codigo}
📍 {titulo}

🔗 Ver detalhes: {url}

⚠️ Dados obtidos via monitoramento automático.
Acesse o link para ver informações completas.
"""
        
        return mensagem.strip()
    
    def notificar_novos_imoveis(self, novos_imoveis: List[Dict]):
        """Envia notificações para cada imóvel novo"""
        for imovel in novos_imoveis:
            mensagem = self.formatar_mensagem_imovel(imovel)
            
            # Exibe no console
            print("\n" + "="*60)
            print(mensagem)
            print("="*60 + "\n")
            
            # Envia para o Telegram
            self.enviar_notificacao_telegram(mensagem)
            
            # Pequeno delay entre mensagens
            time.sleep(1)
    
    def executar_verificacao(self, primeira_execucao: bool = False):
        """Executa uma verificação de novos imóveis"""
        logger.info(f"Verificando novos imóveis via scraping... ({datetime.now().strftime('%d/%m/%Y %H:%M:%S')})")
        
        imoveis = self.buscar_imoveis_scraping()
        
        if not imoveis:
            logger.warning("Nenhum imóvel encontrado no scraping")
            return
        
        novos = self.detectar_novos_imoveis(imoveis)
        
        if novos and not primeira_execucao:
            self.notificar_novos_imoveis(novos)
        elif novos and primeira_execucao:
            logger.info(f"Primeira execução: {len(novos)} imóveis carregados (notificações não enviadas)")
        else:
            logger.info("Nenhum imóvel novo detectado")
    
    def iniciar_monitoramento(self, intervalo_minutos: int = 30):
        """Inicia o monitoramento contínuo"""
        logger.info(f"Iniciando monitoramento alternativo (verificação a cada {intervalo_minutos} minutos)")
        logger.info("Pressione Ctrl+C para parar")
        
        # Primeira execução imediata
        self.executar_verificacao(primeira_execucao=True)
        
        try:
            while True:
                time.sleep(intervalo_minutos * 60)
                self.executar_verificacao()
                
        except KeyboardInterrupt:
            logger.info("\nMonitoramento interrompido pelo usuário")
        except Exception as e:
            logger.error(f"Erro no monitoramento: {e}")

def main():
    """Função principal"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║     Monitor Alternativo - Invistaii.com.br           ║
    ║     Usando Web Scraping                               ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    monitor = MonitorAlternativo()
    monitor.iniciar_monitoramento(intervalo_minutos=30)

if __name__ == "__main__":
    main()
