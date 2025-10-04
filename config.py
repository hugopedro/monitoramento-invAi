# -*- coding: utf-8 -*-
"""
Arquivo de configuração do monitor de imóveis
Você pode editar este arquivo para ajustar os filtros de busca
"""

# Filtros de busca de imóveis
FILTROS_BUSCA = {
    "finalidade": ["venda"],  # Opções: "venda", "locacao"
    "tipos": ["apartamento"],  # ver tipos disponíveis na API retornar-parametros-gerais
    "cidades": ["santos"],  # Cidades onde deseja buscar
    "bairros": [
        "aparecida",
        "boqueirao",
        "campo-grande",
        "embare",
        "gonzaga",
        "marape",
        "pompeia",
        "vila-belmiro"
    ],
    "condominio": ["todos-os-condominios"],  # ou especifique condominios específicos
    "param": ["2-quartos"],  # Parâmetros adicionais: "2-quartos", "3-quartos", etc
    "area": ["70", 0],  # [área mínima, área máxima] - 0 significa sem máximo
    "valor": [0, "380.000,00"]  # [valor mínimo, valor máximo]
}

# Intervalo de verificação em minutos
INTERVALO_VERIFICACAO = 15  # A cada 15 minutos
