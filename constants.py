from geopy.units import m

from typing import TypedDict

import pdfplumber


class ServiceDict(TypedDict):
    suffix: str
    id: str

class RamalDict(TypedDict):
    geojson_path: str
    pdf_pages: list[int]
    end_stop_id: str
    route_ids_to_consider: list[int]

# Ramais são pensados como sendo sempre em direção ao centro, por pendularidade, mesmo que o nome não reflita isso no momento.
RAMAIS_DICT: dict[str, RamalDict] = {
    'VIN-SAR': {'geojson_path': 'SAR_VIN.geojson', 'pdf_pages': [10,17,24], 'end_stop_id':'SAR', 'route_ids_to_consider': [9963644]},
    'GIM-SAR': {'geojson_path': 'SAR_GIM.geojson', 'pdf_pages': [11,18,25], 'end_stop_id':'SAR', 'route_ids_to_consider':[9963673]},
    'SAR-CBL': {'geojson_path': 'SAR_CBL.geojson', 'pdf_pages': [8,15,22], 'end_stop_id':'CBL', 'route_ids_to_consider': [1306884, 6018221]},
    'BRX-CBL': {'geojson_path': 'BRX_CBL.geojson','pdf_pages': [9,16,23], 'end_stop_id': 'CBL', 'route_ids_to_consider':[9963650]},
    'SCZ-CBL': {'geojson_path': 'SCZ_CBL.geojson','pdf_pages': [1,12,19], 'end_stop_id': 'CBL', 'route_ids_to_consider':[6432130]},
    'JRI-CBL': {'geojson_path': 'JRI_CBL.geojson','pdf_pages': [2,13,20], 'end_stop_id': 'CBL', 'route_ids_to_consider':[6432247]},
    'DEO-CBL': {'geojson_path': 'DEO_CBL.geojson','pdf_pages': [3], 'end_stop_id': 'CBL', 'route_ids_to_consider':[9963664]},
    'PBI-JRI': {'geojson_path': 'PBI_JRI.geojson','pdf_pages': [4,5,14,21], 'end_stop_id': 'JRI', 'route_ids_to_consider':[1578818]},
    'GRM-CBL': {'geojson_path': 'GRM_CBL.geojson','pdf_pages': [6], 'end_stop_id': 'CBL', 'route_ids_to_consider':[9963672]},
    'SAR-GRM': {'geojson_path': 'SAR_GRM.geojson','pdf_pages': [7], 'end_stop_id': 'GRM', 'route_ids_to_consider':[9963666]},

}
IDENTIFY_SERVICES_DICT : dict[str, ServiceDict] 
IDENTIFY_SERVICES_DICT = {
    'DIA ÚTIL': {'suffix': 'U', 'id': 'U__'},
    'SÁBADO': {'suffix': 'S', 'id': '_S_'},
    'DOMINGO': {'suffix': 'D', 'id': '__D'},
    'SEG': {'suffix':'SEG', 'id': 'SEG'},
    'TER A SEXTA': {'suffix':'TER_SEX', 'id': 'TER_SEX'},
    }

STOP_IDS = {
    # Tronco Central
    "Central do Brasil": "CBL",
    "Praça da Bandeira": "PBA",
    "São Cristóvão": "SCO",
    "Maracanã": "MAR",
    "Mangueira / Jamelão": "MAN",
    "São Francisco Xavier": "SFX",
    "Riachuelo": "RIA",
    "Sampaio": "SPO",
    "Engenho Novo": "ENO",
    "Méier": "MER",
    "Olímpica Engenho de Dentro": "EDO",
    "Piedade": "PIE",
    "Quintino": "QTO",
    "Cascadura": "CAS",
    "Madureira": "MAD",
    "Oswaldo Cruz": "OCZ",
    "Prefeito Bento Ribeiro": "BRO",
    "Marechal Hermes": "MHS",
    "Deodoro": "DEO",

    # Ramal Santa Cruz
    "Vila Militar": "VMR",
    "Magalhães Bastos": "MGA",
    "Realengo": "REA",
    "Mocidade/Padre Miguel": "PML",
    "Guilherme da Silveira": "GSA",
    "Bangu": "BGU",
    "Senador Camará": "SEN",
    "Santíssimo": "STO",
    "Augusto Vasconcelos": "AVS",
    "Campo Grande": "CGE",
    "Benjamim do Monte": "BME",
    "Inhoaíba": "IBA",
    "Cosmos": "COS",
    "Paciência": "PAC",
    "Tancredo Neves": "TNS",
    "Santa Cruz": "SCZ",
    "Silva Freire": "SVF",
    # Ramal Japeri / Paracambi
    "Ricardo de Albuquerque": "RIC",
    "Anchieta": "ACT",
    "Olinda": "OLI",
    "Nilópolis": "NLS",
    "Edson Passos": "EPS",
    "Mesquita": "MES",
    "Presidente Juscelino": "JUS",
    "Nova Iguaçu": "NIU",
    "Comendador Soares": "CSS",
    "Austin": "AUS",
    "Queimados": "QMO",
    "Engenheiro Pedreira": "EPA",
    "Japeri": "JRI",
    "Dr. Eiras": "EIR",
    "Lages": "LAG",
    "Paracambi": "PBI",

    # Ramal Belford Roxo
    "Triagem": "TRI",
    "Jacarezinho": "JAR",
    "Del Castilho": "DEL",
    "Pilares": "PLA",
    "Tomás Coelho": "TOM",
    "Cavalcanti": "CAV",
    "Mercadão de Madureira": "MMA",
    "Rocha Miranda": "RMA",
    "Honório Gurgel": "HON",
    "Barros Filho": "BFO",
    "Costa Barros": "COB",
    'Pavuna/São João de Meriti':'PVN',
    "Vila Rosali": "VRO",
    "Agostinho Porto": "AGO",
    "Coelho da Rocha": "CRA",
    "Belford Roxo": "BRX",

    # Ramal Saracuruna
    "Manguinhos": "MGS",
    "Bonsucesso": "BSS",
    "Ramos": "RMS",
    "Olaria": "OLA",
    "Penha": "PEN",
    "Penha Circular": "PCR",
    "Brás de Pina": "BPA",
    "Cordovil": "COR",
    "Parada de Lucas": "LUC",
    "Vigário Geral": "VGL",
    "Duque de Caxias": "DCX",
    "Gramacho": "GRM",
    "Campos Elíseos": "CEL",
    "Jardim Primavera": "JPR",
    'Corte Oito': 'CTO',
    "Saracuruna": "SAR",

    # Ramal Vila Inhomirim
    "Morabi": "MBI",
    "Imbariê": "IMB",
    "Manoel Belo": "BEM",
    "Parada Angélica": "PAG",
    "Piabetá": "PIA",
    "Fragoso": "FRA",
    "Vila Inhomirim": "VIN",

    # Ramal Guapimirim
    'Guapimirim': 'GIM',
    'Parada Bananal': 'PBN',
    'Parada Modelo': 'PMD',
    'Jardim Guapimirim': 'JGM',
    'Parada Ideal': 'PDL',
    'Citrolândia': 'CTL',
    'Jororó': 'JRR',
    'Jardim Nova Marília':'JNM',
    'Magé': 'MGE',
    'Iriri': 'IRI',
    'Parada Santa Guilhermina': 'SGL',
    'Suruí': 'SRI',
    'Parada Santa Dalila': 'SDL',
    'Parque Estrela': 'PEL'

}

HEADSIGN_DICT = {
    'VINII': 'Vila Inhomirim',
    'SARII': 'Saracuruna',
    'Vila Inhomirim': 'Vila Inhomirim',
    'Saracuruna': 'Saracuruna',
    'GUAII': 'Guapimirim',
    'Guapimirim': 'Guapimirim',
    'DPOII': 'Central do Brasil',
    'Central do Brasil': 'Central do Brasil',
    'Belford Roxo': 'Belford Roxo',
    'BRXII': 'Belford Roxo',
    'SCZII': 'Santa Cruz',
    'Santa Cruz': 'Santa Cruz',
    'Japeri': 'Japeri',
    'JAPII': 'Japeri',
    'Nova Iguaçu': 'Nova Iguaçu',
    'Deodoro': 'Deodoro',
    'PARII': 'Paracambi',
    'Paracambi': 'Paracambi',
    'Gramacho': 'Gramacho'
    
}
ROUTE_DICT = {
    'VILA': 'VIN-SAR',
    'GUAPIMIRIM': 'GIM-SAR',
    'SARACURUNA': 'SAR-CBL',
    'B. ROXO': 'BRX-CBL',
    'SANTA CRUZ': 'SCZ-CBL',
    'JAPERI': 'JRI-CBL',
    'DEODORO': 'DEO-CBL',
    'PARACAMBI': 'PBI-JRI',
    'GRAMACHO': 'GRM-CBL',
    'GRM-SAR': 'SAR-GRM'

}
#Vale lembrar que, entre Santa Cruz e Deodoro, o trem expresso para em todas as estações. 




EXPRESSO_STOPS = {
    'BRX-CBL':  ["BRX","CRA","AGO",'PVN','MMA', "PLA", "TRI", "MAR", "SCO","CBL"],
    'SCZ-CBL': ["CBL", "SCO", "MAR", "EDO", "MAD", "DEO", "VMR", "MGA", "REA", 
    "PML","GSA", "BGU", "SEN", "STO", "AVS", "CGE", "BME", "IBA", "COS", 
    "PAC", "TNS", "SCZ"],
    'JRI-CBL': ["CBL", "SCO", "MAR", "SVF","EDO", "MAD", "DEO", "RIC","ACT","OLI","NLS","EPS","MES","JUS","NIU","CSS","AUS","QMO","EPA","JRI"]
}
DWELL = 30



TIMETABLE_PDF  = pdfplumber.open("Anexo 01.C_ Grade Horaria Operacional Inicial.pdf")
