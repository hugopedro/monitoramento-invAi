#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste com a estrutura EXATA que o navegador usa
"""

import requests
import json

def testar_estrutura_exata():
    """Testa com a estrutura EXATA do navegador"""
    
    api_url = "https://www.invistaii.com.br/retornar-imoveis-disponiveis"
    
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        'Origin': 'https://www.invistaii.com.br',
        'Referer': 'https://www.invistaii.com.br/venda/apartamento/santos/aparecida+boqueirao+campo-grande+embare+gonzaga+marape+pompeia+vila-belmiro/todos-os-condominios/2-quartos?valor_max=380.000,00&area_min=70&pagina=1'
    }
    
    # Estrutura EXATA que retornar-parametros-url retornou
    parametros = {
        "finalidade": ["venda"],
        "tipos": ["apartamento"],
        "cidades": ["santos"],
        "bairros": ["aparecida", "boqueirao", "campo-grande", "embare", "gonzaga", "marape", "pompeia", "vila-belmiro"],
        "condominio": ["todos-os-condominios"],
        "param": ["2-quartos"],
        "area": ["70", 0],
        "valor": [0, "380.000,00"]
    }
    
    print("🎯 TESTE COM ESTRUTURA EXATA DO NAVEGADOR")
    print("=" * 60)
    print(f"Parâmetros: {json.dumps(parametros, indent=2, ensure_ascii=False)}")
    print("=" * 60)
    
    try:
        response = requests.post(api_url, json=parametros, headers=headers, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
        print(f"Tamanho: {len(response.text)} caracteres")
        
        if 'application/json' in response.headers.get('Content-Type', ''):
            print("🎉🎉🎉 SUCESSO! É JSON! 🎉🎉🎉")
            try:
                data = response.json()
                
                if isinstance(data, dict):
                    print(f"Chaves: {list(data.keys())}")
                    
                    if 'lista' in data:
                        imoveis = data['lista']
                        quantidade = data.get('quantidade', len(imoveis))
                        
                        print(f"📊 Quantidade total: {quantidade}")
                        print(f"📊 Imóveis retornados: {len(imoveis)}")
                        
                        if imoveis:
                            print(f"\n📋 Primeiros 5 imóveis:")
                            for i, imovel in enumerate(imoveis[:5]):
                                codigo = imovel.get('codigo', 'N/A')
                                titulo = imovel.get('titulo', 'Sem título')[:50]
                                valor = imovel.get('valor', 'N/A')
                                bairro = imovel.get('bairro', 'N/A')
                                print(f"   {i+1}. [{codigo}] {titulo}... - {valor} - {bairro}")
                        
                        # Salva a resposta de sucesso
                        with open('api_funcionando_final.json', 'w', encoding='utf-8') as f:
                            json.dump(data, f, indent=2, ensure_ascii=False)
                        print(f"\n💾 Resposta completa salva em 'api_funcionando_final.json'")
                        
                        return True, parametros
                else:
                    print(f"Estrutura inesperada: {type(data)}")
                    
            except json.JSONDecodeError as e:
                print(f"❌ Erro ao decodificar JSON: {e}")
        else:
            print("❌ Ainda HTML com erros")
            print(f"Primeiros 500 chars: {response.text[:500]}")
        
        return False, None
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False, None

if __name__ == "__main__":
    sucesso, parametros = testar_estrutura_exata()
    
    if sucesso:
        print("\n" + "="*60)
        print("🎉🎉🎉 API FUNCIONANDO PERFEITAMENTE! 🎉🎉🎉")
        print("="*60)
        print("\nAgora vamos atualizar o monitor principal com essa estrutura!")
    else:
        print("\n❌ Ainda com problemas...")
