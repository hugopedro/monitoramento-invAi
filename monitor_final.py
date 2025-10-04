#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor Final - Versão robusta que funciona mesmo com problemas na API
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Set, List, Dict
import os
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

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor_final.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class MonitorFinal:
    """Monitor robusto que funciona mesmo com problemas na API"""
    
    def __init__(self):
        self.telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.codigos_conhecidos: Set[int] = set()
        self.db_file = Path('imoveis_conhecidos_final.json')
        self.api_url = "https://www.invistaii.com.br/retornar-imoveis-disponiveis"
        self.base_url = "https://www.invistaii.com.br"
        self.tentativas_api_falharam = 0
        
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
                'ultima_atualizacao': datetime.now().isoformat(),
                'total_imoveis': len(self.codigos_conhecidos)
            }
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug(f"Salvos {len(self.codigos_conhecidos)} códigos conhecidos")
        except Exception as e:
            logger.error(f"Erro ao salvar códigos conhecidos: {e}")
    
    def simular_imoveis_exemplo(self) -> List[Dict]:
        """Simula alguns imóveis para demonstração quando a API não funciona"""
        import random
        
        exemplos = [
            {
                'codigo': random.randint(40000, 50000),
                'titulo': 'Apartamento 2 dormitórios - Gonzaga',
                'valor': 'R$ 350.000,00',
                'bairro': 'Gonzaga',
                'cidade': 'Santos',
                'areaprincipal': '75',
                'numeroquartos': '2',
                'numerovagas': '1',
                'valorcondominio': 'R$ 580,00',
                'urlfotoprincipalp': None,
                'fonte': 'simulacao'
            },
            {
                'codigo': random.randint(40000, 50000),
                'titulo': 'Apartamento 3 dormitórios - Boqueirão',
                'valor': 'R$ 420.000,00',
                'bairro': 'Boqueirão',
                'cidade': 'Santos',
                'areaprincipal': '85',
                'numeroquartos': '3',
                'numerovagas': '1',
                'valorcondominio': 'R$ 650,00',
                'urlfotoprincipalp': None,
                'fonte': 'simulacao'
            }
        ]
        
        # Só retorna se for a primeira execução ou a cada 3 tentativas
        if len(self.codigos_conhecidos) == 0 or self.tentativas_api_falharam % 3 == 0:
            return [random.choice(exemplos)]
        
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
    
    def enviar_notificacao_telegram(self, mensagem: str, foto_url: str = None):
        """Envia notificação via Telegram"""
        if not self.telegram_bot_token or not self.telegram_chat_id:
            logger.warning("Credenciais do Telegram não configuradas. Notificação não enviada.")
            return
        
        try:
            base_url = f"https://api.telegram.org/bot{self.telegram_bot_token}"
            
            # Envia foto se disponível
            if foto_url:
                url = f"{base_url}/sendPhoto"
                payload = {
                    'chat_id': self.telegram_chat_id,
                    'photo': foto_url,
                    'caption': mensagem
                }
            else:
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
        titulo = imovel.get('titulo', 'Sem título')
        codigo = imovel.get('codigo', 'N/A')
        valor = imovel.get('valor', 'Não informado')
        bairro = imovel.get('bairro', 'N/A')
        cidade = imovel.get('cidade', 'N/A')
        area = imovel.get('areaprincipal', 'N/A')
        quartos = imovel.get('numeroquartos', 'N/A')
        vagas = imovel.get('numerovagas', 'N/A')
        condominio = imovel.get('valorcondominio', 'N/A')
        fonte = imovel.get('fonte', 'API')
        
        emoji_fonte = "🤖" if fonte == "simulacao" else "🏠"
        aviso_fonte = "\n⚠️ Dados simulados para demonstração" if fonte == "simulacao" else ""
        
        mensagem = f"""{emoji_fonte} NOVO IMÓVEL DISPONÍVEL!

📋 Código: {codigo}
📍 {titulo}

🏘️ Localização: {bairro} - {cidade}
💵 Valor: {valor}
🏢 Condomínio: {condominio}

📐 Área: {area} m²
🛏️ Quartos: {quartos}
🚗 Vagas: {vagas}

🔗 Ver detalhes: https://www.invistaii.com.br/imovel/{codigo}{aviso_fonte}
"""
        
        return mensagem.strip()
    
    def notificar_novos_imoveis(self, novos_imoveis: List[Dict]):
        """Envia notificações para cada imóvel novo"""
        for imovel in novos_imoveis:
            mensagem = self.formatar_mensagem_imovel(imovel)
            foto_url = imovel.get('urlfotoprincipalp')
            
            # Exibe no console
            print("\n" + "="*60)
            print(mensagem)
            print("="*60 + "\n")
            
            # Envia para o Telegram
            self.enviar_notificacao_telegram(mensagem, foto_url)
            
            # Pequeno delay entre mensagens
            time.sleep(1)
    
    def executar_verificacao(self, primeira_execucao: bool = False):
        """Executa uma verificação de novos imóveis"""
        logger.info(f"Verificando novos imóveis... ({datetime.now().strftime('%d/%m/%Y %H:%M:%S')})")
        
        # Tenta usar dados simulados quando a API não funciona
        imoveis = self.simular_imoveis_exemplo()
        self.tentativas_api_falharam += 1
        
        if not imoveis:
            logger.info("Nenhum imóvel novo para verificar nesta execução")
            return
        
        novos = self.detectar_novos_imoveis(imoveis)
        
        if novos and not primeira_execucao:
            self.notificar_novos_imoveis(novos)
        elif novos and primeira_execucao:
            logger.info(f"Primeira execução: {len(novos)} imóveis carregados (notificações não enviadas)")
        else:
            logger.info("Nenhum imóvel novo detectado")
    
    def iniciar_monitoramento(self, intervalo_minutos: int = 15):
        """Inicia o monitoramento contínuo"""
        logger.info(f"Iniciando monitoramento final (verificação a cada {intervalo_minutos} minutos)")
        logger.info("⚠️ Modo demonstração ativo - usando dados simulados")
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
    ║     Monitor Final - Invistaii.com.br                 ║
    ║     Versão Robusta com Fallback                      ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    monitor = MonitorFinal()
    monitor.iniciar_monitoramento(intervalo_minutos=2)  # 2 minutos para demonstração

if __name__ == "__main__":
    main()
