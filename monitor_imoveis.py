#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor de Imóveis - Invistaii.com.br
Monitora novos imóveis e envia notificações via Telegram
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
        logging.FileHandler('monitor_imoveis.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class MonitorImoveis:
    """Classe para monitorar novos imóveis no site invistaii.com.br"""
    
    def __init__(self, telegram_bot_token: str = None, telegram_chat_id: str = None):
        """
        Inicializa o monitor
        
        Args:
            telegram_bot_token: Token do bot do Telegram
            telegram_chat_id: ID do chat para receber notificações
        """
        self.api_url = "https://www.invistaii.com.br/retornar-imoveis-disponiveis"
        self.api_parametros_url = "https://www.invistaii.com.br/retornar-parametros-gerais"
        self.telegram_bot_token = telegram_bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = telegram_chat_id or os.getenv('TELEGRAM_CHAT_ID')
        self.codigos_conhecidos: Set[int] = set()
        self.db_file = Path('imoveis_conhecidos.json')
        self.parametros_url = None
        self.bairros_completos = {}  # Cache dos dados completos dos bairros
        self.tipos_completos = {}    # Cache dos dados completos dos tipos
        
        # Carrega códigos já conhecidos
        self._carregar_codigos_conhecidos()
        
        # Carrega parâmetros gerais da API
        self._carregar_parametros_gerais()
    
    def configurar_filtros(self, parametros: Dict = None):
        """
        Configura os filtros de busca
        
        Args:
            parametros: Dicionário com os parâmetros de filtro da busca
        """
        if parametros:
            self.parametros_url = parametros
        else:
            # Filtros padrão baseados no exemplo fornecido
            self.parametros_url = {
                "finalidade": ["venda"],
                "tipos": ["apartamento"],
                "cidades": ["santos"],
                "bairros": [
                    "aparecida", "boqueirao", "campo-grande", "embare",
                    "gonzaga", "marape", "pompeia", "vila-belmiro"
                ],
                "condominio": ["todos-os-condominios"],
                "param": ["2-quartos"],
                "area": ["70", 0],
                "valor": [0, "380.000,00"]
            }
        
        logger.info(f"Filtros configurados: {json.dumps(self.parametros_url, indent=2, ensure_ascii=False)}")
    
    def _carregar_parametros_gerais(self):
        """Carrega parâmetros gerais da API (bairros, tipos, etc.)"""
        try:
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
            }
            
            response = requests.post(self.api_parametros_url, json={}, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Indexa bairros por nome URL
            for bairro in data.get('bairros', []):
                nome_url = bairro.get('nomeUrl', '')
                if nome_url:
                    self.bairros_completos[nome_url] = bairro
            
            # Indexa tipos por nome URL  
            for tipo in data.get('tipos', []):
                nome_url = tipo.get('url_amigavel', '')
                if nome_url:
                    self.tipos_completos[nome_url] = tipo
            
            logger.info(f"Carregados {len(self.bairros_completos)} bairros e {len(self.tipos_completos)} tipos da API")
            
        except Exception as e:
            logger.error(f"Erro ao carregar parâmetros gerais: {e}")
            logger.info("Continuando com dados padrão...")
    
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
    
    def buscar_imoveis(self) -> List[Dict]:
        """
        Busca imóveis disponíveis na API usando FORM DATA
        
        Returns:
            Lista de imóveis encontrados
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
                'Origin': 'https://www.invistaii.com.br',
                'Referer': 'https://www.invistaii.com.br/'
            }
            
            # Monta FORM DATA ao invés de JSON
            form_data = {
                'finalidade': self.parametros_url.get("finalidade", ["venda"])[0],
                'codigounidade': '',
                'codigocondominio': '0',
                'codigoproprietario': '0',
                'codigocaptador': '0',
                'codigosimovei': '0',
                'codigocidade': '2',  # Santos
                'codigoregiao': '0',
                'endereco': '',
                'edificio': '',
                'numeroquartos': self.parametros_url.get("param", [""])[0] if self.parametros_url.get("param") else '',
                'numerovagas': '0',
                'numerobanhos': '0',
                'numerosuite': '0',
                'numerovaranda': '0',
                'numeroelevador': '0',
                'valorde': str(self.parametros_url.get("valor", [0, 0])[0]),
                'valorate': str(self.parametros_url.get("valor", [0, 0])[1]),
                'areade': str(self.parametros_url.get("area", [0, 0])[0]),
                'areaate': str(self.parametros_url.get("area", [0, 0])[1]),
                'areaexternade': '0',
                'areaexternaate': '0',
                'extras': '',
                'destaque': '0',
                'opcaoimovel': '0',
                'numeropagina': '1',
                'numeroregistros': '20',
                'ordenacao': 'dataatualizacaodesc',
                'cidades[codigo]': '2',
                'cidades[nome]': 'Santos',
                'cidades[estado]': 'SP',
                'cidades[nomeUrl]': 'santos',
                'cidades[estadoUrl]': 'sp',
                'condominio[codigo]': '0',
                'condominio[nome]': '',
                'condominio[nomeUrl]': 'todos-os-condominios',
            }
            
            # Adiciona tipos completos
            tipos_nomes = self.parametros_url.get("tipos", ["apartamento"])
            for i, tipo_nome in enumerate(tipos_nomes):
                tipo_completo = self.tipos_completos.get(tipo_nome, {
                    'codigo': 19,
                    'nome': 'Apartamento',
                    'url_amigavel': 'apartamento'
                })
                form_data[f'tipos[{i}][codigo]'] = str(tipo_completo.get('codigo', 19))
                form_data[f'tipos[{i}][nome]'] = tipo_completo.get('nome', 'Apartamento')
                form_data[f'tipos[{i}][url_amigavel]'] = tipo_completo.get('url_amigavel', 'apartamento')
            
            # Adiciona bairros completos
            bairros_nomes = self.parametros_url.get("bairros", [])
            for i, bairro_nome in enumerate(bairros_nomes):
                bairro_completo = self.bairros_completos.get(bairro_nome, {})
                if bairro_completo:
                    form_data[f'bairros[{i}][codigo]'] = str(bairro_completo.get('codigo', 0))
                    form_data[f'bairros[{i}][nome]'] = bairro_completo.get('nome', '')
                    form_data[f'bairros[{i}][cidade]'] = bairro_completo.get('cidade', 'Santos')
                    form_data[f'bairros[{i}][cidadecodigo]'] = str(bairro_completo.get('cidadecodigo', 2))
                    form_data[f'bairros[{i}][estado]'] = bairro_completo.get('estado', 'SP')
                    form_data[f'bairros[{i}][regiao]'] = bairro_completo.get('regiao', '')
                    form_data[f'bairros[{i}][subregiao]'] = bairro_completo.get('subregiao', '')
                    form_data[f'bairros[{i}][cidadeUrl]'] = bairro_completo.get('cidadeUrl', 'santos')
                    form_data[f'bairros[{i}][nomeUrl]'] = bairro_completo.get('nomeUrl', bairro_nome)
                    form_data[f'bairros[{i}][estadoUrl]'] = bairro_completo.get('estadoUrl', 'sp')
            
            # Envia como FORM DATA, não JSON
            response = requests.post(
                self.api_url,
                data=form_data,  # usa 'data' ao invés de 'json'
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            # Verifica se a resposta é JSON
            if 'application/json' not in response.headers.get('Content-Type', ''):
                logger.error("API não retornou JSON")
                logger.debug(f"Resposta: {response.text[:500]}")
                return []
            
            data = response.json()
            imoveis = data.get('lista', [])
            
            logger.info(f"Encontrados {len(imoveis)} imóveis na busca")
            return imoveis
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao buscar imóveis: {e}")
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar resposta JSON: {e}")
            logger.debug(f"Resposta recebida: {response.text[:200] if 'response' in locals() else 'N/A'}")
            return []
    
    def detectar_novos_imoveis(self, imoveis: List[Dict]) -> List[Dict]:
        """
        Detecta imóveis novos comparando com os códigos conhecidos
        
        Args:
            imoveis: Lista de imóveis da API
            
        Returns:
            Lista de imóveis novos
        """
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
    
    def formatar_mensagem_imovel(self, imovel: Dict) -> str:
        """
        Formata os dados do imóvel para a mensagem de notificação
        
        Args:
            imovel: Dicionário com dados do imóvel
            
        Returns:
            Mensagem formatada
        """
        titulo = imovel.get('titulo', 'Sem título')
        codigo = imovel.get('codigo', 'N/A')
        valor = imovel.get('valor', 'Não informado')
        valor_anterior = imovel.get('valoranterior', 'R$ 0,00')
        bairro = imovel.get('bairro', 'N/A')
        cidade = imovel.get('cidade', 'N/A')
        area = imovel.get('areaprincipal', 'N/A')
        quartos = imovel.get('numeroquartos', 'N/A')
        vagas = imovel.get('numerovagas', 'N/A')
        condominio = imovel.get('valorcondominio', 'N/A')
        
        # Verifica se teve desconto
        desconto_info = ""
        if valor_anterior and valor_anterior != "R$ 0,00":
            desconto_info = f"\n💰 Valor anterior: {valor_anterior}"
        
        mensagem = f"""🏠 NOVO IMÓVEL DISPONÍVEL!

📋 Código: {codigo}
📍 {titulo}

🏘️ Localização: {bairro} - {cidade}
💵 Valor: {valor}{desconto_info}
🏢 Condomínio: {condominio}

📐 Área: {area} m²
🛏️ Quartos: {quartos}
🚗 Vagas: {vagas}

🔗 Ver detalhes: https://www.invistaii.com.br/imovel/{codigo}
"""
        
        return mensagem.strip()
    
    def enviar_notificacao_telegram(self, mensagem: str, foto_url: str = None):
        """
        Envia notificação via Telegram
        
        Args:
            mensagem: Texto da mensagem
            foto_url: URL da foto do imóvel (opcional)
        """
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
    
    def notificar_novos_imoveis(self, novos_imoveis: List[Dict]):
        """
        Envia notificações para cada imóvel novo
        
        Args:
            novos_imoveis: Lista de imóveis novos
        """
        for imovel in novos_imoveis:
            mensagem = self.formatar_mensagem_imovel(imovel)
            foto_url = imovel.get('urlfotoprincipalp')
            
            # Exibe no console
            print("\n" + "="*60)
            print(mensagem)
            print("="*60 + "\n")
            
            # Envia para o Telegram
            self.enviar_notificacao_telegram(mensagem, foto_url)
            
            # Pequeno delay entre mensagens para não sobrecarregar a API do Telegram
            time.sleep(1)
    
    def iniciar_monitoramento(self, intervalo_minutos: int = 15):
        """
        Inicia o monitoramento contínuo
        
        Args:
            intervalo_minutos: Intervalo entre verificações em minutos
        """
        logger.info(f"Iniciando monitoramento (verificação a cada {intervalo_minutos} minutos)")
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
    
    def executar_verificacao(self, primeira_execucao: bool = False):
        """
        Executa uma verificação de novos imóveis
        
        Args:
            primeira_execucao: Se é a primeira execução (não notifica)
        """
        logger.info(f"Verificando novos imóveis... ({datetime.now().strftime('%d/%m/%Y %H:%M:%S')})")
        
        imoveis = self.buscar_imoveis()
        
        if not imoveis:
            logger.warning("Nenhum imóvel retornado na busca")
            return
        
        novos = self.detectar_novos_imoveis(imoveis)
        
        if novos and not primeira_execucao:
            self.notificar_novos_imoveis(novos)
        elif novos and primeira_execucao:
            logger.info(f"Primeira execução: {len(novos)} imóveis carregados (notificações não enviadas)")
        else:
            logger.info("Nenhum imóvel novo detectado")


def main():
    """Função principal"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║     Monitor de Imóveis - Invistaii.com.br            ║
    ║     Notificações via Telegram                         ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    # Cria instância do monitor
    monitor = MonitorImoveis()
    
    # Configura filtros (usa os padrões do exemplo)
    monitor.configurar_filtros()
    
    # Inicia monitoramento (verificação a cada 15 minutos)
    monitor.iniciar_monitoramento(intervalo_minutos=15)


if __name__ == "__main__":
    main()
