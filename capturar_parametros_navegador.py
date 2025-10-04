#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Replica exatamente a chamada que o navegador faz
"""

import requests
import json
from datetime import datetime

def testar_com_parametros_navegador():
    """Testa usando os mesmos parâmetros que o navegador envia"""
    
    api_url = "https://www.invistaii.com.br/retornar-imoveis-disponiveis"
    
    # Headers exatos do navegador
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        'Content-Type': 'application/json',
        'Origin': 'https://www.invistaii.com.br',
        'Referer': 'https://www.invistaii.com.br/venda/apartamento/santos/aparecida+boqueirao+campo-grande+embare+gonzaga+marape+pompeia+vila-belmiro/todos-os-condominios/2-quartos?valor_max=380.000,00&area_min=70&pagina=1',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Linux"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin'
    }
    
    # Vamos testar diferentes estruturas baseadas na URL do navegador
    # A URL sugere: santos/aparecida+boqueirao+...+vila-belmiro/todos-os-condominios/2-quartos
    
    # Teste 1: Estrutura baseada na URL
    parametros_v1 = {
        "finalidade": ["venda"],
        "tipos": ["apartamento"], 
        "cidades": ["santos"],
        "bairros": ["aparecida", "boqueirao", "campo-grande", "embare", "gonzaga", "marape", "pompeia", "vila-belmiro"],
        "condominio": ["todos-os-condominios"],
        "param": ["2-quartos"],
        "valor_max": "380.000,00",
        "area_min": "70",
        "pagina": 1
    }
    
    # Teste 2: Estrutura mais completa
    parametros_v2 = {
        "finalidade": ["venda"],
        "tipos": ["apartamento"],
        "cidades": ["santos"],
        "bairros": ["aparecida", "boqueirao", "campo-grande", "embare", "gonzaga", "marape", "pompeia", "vila-belmiro"],
        "codigocidade": ["santos"],
        "endereco": "",
        "numerobanhos": "",
        "numeroquartos": "",
        "numerovagas": "",
        "numerosuite": "",
        "valorde": "",
        "valorate": "380000",  # Sem pontos/vírgulas
        "areade": "70",
        "areaate": "",
        "numeropagina": 1,
        "numeroregistros": 20,
        "ordenacao": "codigo",
        "codigocondominio": "",
        "opcaoimovel": "",
        "condominio": ["todos-os-condominios"],
        "param": ["2-quartos"],
        "area": ["70", 0],
        "valor": [0, "380000"]  # Formato numérico
    }
    
    # Teste 3: Formato mais simples baseado na URL
    parametros_v3 = {
        "finalidade": "venda",  # String simples
        "tipos": "apartamento",
        "cidades": "santos", 
        "bairros": "aparecida+boqueirao+campo-grande+embare+gonzaga+marape+pompeia+vila-belmiro",  # String concatenada
        "condominio": "todos-os-condominios",
        "param": "2-quartos",
        "valor_max": "380.000,00",
        "area_min": "70",
        "pagina": 1
    }
    
    testes = [
        ("Baseado na URL v1", parametros_v1),
        ("Estrutura completa v2", parametros_v2), 
        ("Formato simples v3", parametros_v3)
    ]
    
    for nome, parametros in testes:
        print(f"\n🧪 {nome}")
        print("=" * 50)
        
        try:
            response = requests.post(api_url, json=parametros, headers=headers, timeout=30)
            
            print(f"Status: {response.status_code}")
            print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
            print(f"Tamanho: {len(response.text)} chars")
            
            if 'application/json' in response.headers.get('Content-Type', ''):
                print("🎉 SUCESSO! É JSON!")
                try:
                    data = response.json()
                    if isinstance(data, dict):
                        print(f"   Chaves: {list(data.keys())}")
                        if 'lista' in data:
                            imoveis = data['lista']
                            print(f"   📊 Imóveis encontrados: {len(imoveis)}")
                            
                            if imoveis:
                                primeiro = imoveis[0]
                                print(f"   📋 Primeiro imóvel: [{primeiro.get('codigo')}] {primeiro.get('titulo', '')[:50]}...")
                            
                            # Salva a resposta de sucesso
                            filename = f"api_sucesso_{nome.lower().replace(' ', '_')}.json"
                            with open(filename, 'w', encoding='utf-8') as f:
                                json.dump(data, f, indent=2, ensure_ascii=False)
                            print(f"   💾 Salvo em: {filename}")
                            
                            return True, parametros
                        else:
                            print(f"   Estrutura: {data}")
                    else:
                        print(f"   Lista com {len(data)} itens")
                        
                except json.JSONDecodeError as e:
                    print(f"   ❌ Erro JSON: {e}")
            else:
                print("❌ Ainda HTML com erros")
                if 'Fatal error' in response.text:
                    print("   💀 Erro Fatal detectado")
                elif 'Warning' in response.text:
                    print("   ⚠️ Warnings detectados")
                    
        except Exception as e:
            print(f"❌ Erro: {e}")
    
    return False, None

if __name__ == "__main__":
    print("🎯 Testando com parâmetros baseados na URL do navegador...")
    
    sucesso, parametros_corretos = testar_com_parametros_navegador()
    
    if sucesso:
        print("\n🎉 ENCONTRAMOS A ESTRUTURA CORRETA!")
        print("Agora podemos atualizar o monitor principal.")
        print(f"Parâmetros que funcionam: {json.dumps(parametros_corretos, indent=2, ensure_ascii=False)}")
    else:
        print("\n🤔 Ainda não encontramos a estrutura exata...")
        print("Vamos precisar inspecionar mais detalhadamente a requisição do navegador.")
