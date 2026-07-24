
import pdfplumber
from typing import TypedDict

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
    'SAR-VIN': {'geojson_path': 'SAR_VIN.geojson', 'pdf_pages': [10,17,24], 'end_stop_id':'SAR', 'route_ids_to_consider': [9963644]},
    #'SAR-GIM': {'geojson_path': 'SAR_GIM.geojson', 'pdf_pages': [11,18,25], 'end_stop_id':'SAR', 'route_ids_to_consider':[9963673]},
    #'CBL-SAR': {'geojson_path': 'CBL_SAR.geojson', 'pdf_pages': [8,15,22], 'end_stop_id':'CBL', 'route_ids_to_consider': [1306884, 6018221]}
}
IDENTIFY_SERVICES_DICT : dict[str, ServiceDict]
IDENTIFY_SERVICES_DICT = {
    'DIA ÚTIL': {'suffix': 'U', 'id': 'U__'},
    'SÁBADO': {'suffix': 'S', 'id': '_S_'},
    'DOMINGO': {'suffix': 'D', 'id': '__D'}}

STOP_IDS = {
    # Tronco Central
    "Central do Brasil": "CBL",
    "Pça. da Bandeira": "PBA",
    "São Cristóvão": "SCO",
    "Maracanã": "MAR",
    "Mangueira": "MAN",
    "São Francisco Xavier": "SFX",
    "Riachuelo": "RIA",
    "Sampaio": "SPO",
    "Engenho Novo": "ENO",
    "Méier": "MER",
    "Engenho de Dentro": "EDO",
    "Piedade": "PIE",
    "Quintino": "QTO",
    "Cascadura": "CAS",
    "Madureira": "MAD",
    "Oswaldo Cruz": "OCZ",
    "Bento Ribeiro": "BRO",
    "Marechal Hermes": "MHS",
    "Deodoro": "DEO",

    # Ramal Santa Cruz
    "Vila Militar": "VMR",
    "Magalhães Bastos": "MGA",
    "Realengo": "REA",
    "Padre Miguel": "PML",
    "Guilherme da Silveira": "GSA",
    "Bangu": "BGU",
    "Senador Camará": "SEN",
    "Santíssimo": "STO",
    "Augusto Vasconcellos": "AVS",
    "Campo Grande": "CGE",
    "Benjamin do Monte": "BME",
    "Inhoaíba": "IBA",
    "Cosmos": "COS",
    "Paciência": "PAC",
    "Tancredo Neves": "TNS",
    "Santa Cruz": "SCZ",

    # Ramal Japeri / Paracambi
    "Ricardo de Albuquerque": "RIC",
    "Anchieta": "ACT",
    "Olinda": "OLI",
    "Nilópolis": "NLS",
    "Édson Passos": "EPS",
    "Mesquita": "MES",
    "Pres. Juscelino": "JUS",
    "Nova Iguaçu": "NIU",
    "Comendador Soares": "CSS",
    "Austin": "AUS",
    "Queimados": "QMO",
    "Eng°. Pedreira": "EPA",
    "Japeri": "JRI",
    "Dr. Eiras": "EIR",
    "Lajes": "LAJ",
    "Paracambi": "PBI",

    # Ramal Belford Roxo
    "Triagem": "TRI",
    "Jacarezinho": "JAR",
    "Del Castilho": "DEL",
    "Pilares": "PLA",
    "Tomáz Coelho": "TOM",
    "Cavalcanti": "CAV",
    "Merc. de Madureira/Magno": "MMA",
    "Rocha Miranda": "RMA",
    "Honório Gurgel": "HON",
    "Barros Filho": "BFO",
    "Costa Barros": "COB",
    "Pavuna": "PVN",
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
    'Santa Dalila': 'SDL',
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
    'Central do Brasil': 'Central do Brasil'
}
ROUTE_DICT = {
    'VILA': 'SAR-VIN',
    'GUAPIMIRIM': 'SAR-GIM',
    'SARACURUNA': 'CBL-SAR'

}
DWELL = 30



TIMETABLE_PDF  = pdfplumber.open("Anexo 01.C_ Grade Horaria Operacional Inicial.pdf")
