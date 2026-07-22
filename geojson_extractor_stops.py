import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
import geopy.distance
import csv
import pdfplumber
from datetime import datetime
from typing import TypedDict


class ServiceDict(TypedDict):
    suffix: str
    id: str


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
    "Braz de Pina": "BPA",
    "Cordovil": "COR",
    "Parada de Lucas": "LUC",
    "Vigário Geral": "VGL",
    "Duque de Caxias": "DCX",
    "Gramacho": "GRM",
    "Campos Elíseos": "CEL",
    "Jardim Primavera": "JPR",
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
    'Santa Guilhermina': 'SGL', # Not mapped in OSM. TODO.
    'Suruí': 'SRI',
    'Santa Dalila': 'SDL',
    'Parque Estrela': 'PEL'

}

HEADSIGN_DICT = {
    'VINII': 'VILA INHOMIRIM',
    'SARII': 'SARACURUNA',
    'Vila Inhomirim': 'VILA INHOMIRIM',
    'Saracuruna': 'SARACURUNA',
    'GUAII': 'GUAPIMIRIM',
    'Guapimirim': 'GUAPIMIRIM',
}
ROUTE_DICT = {
    'VILA': 'SAR-VIN',
    'GUAPIMIRIM': 'SAR-GIM'
}
DWELL = 30


TIMETABLE_PDF  = pdfplumber.open("Anexo 01.C_ Grade Horaria Operacional Inicial.pdf")
def assemble_stops_gpd(s: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    new_df = s.copy(deep=True)
    stops = new_df[new_df['railway'] == 'stop']
    stops.reset_index(drop=True,inplace=True)
    clean_stops = gpd.GeoDataFrame()
    clean_stops['stop_name'] = stops['name']
    clean_stops['stop_lat'] = stops['geometry'].y
    clean_stops['stop_lon'] = stops['geometry'].x
    clean_stops['location_type'] = 0
    clean_stops['stop_id'] = stops['name'].apply(lambda x: STOP_IDS[x])
    return clean_stops # Já serve pro stops.txt

def extract_trips(page_indices: list[int], pdf: pdfplumber.PDF) -> pd.DataFrame:
    columns = ['PREFIXO', 'ORIGEM', 'HORA DE PARTIDA', 'DESTINO', 'HORA DE CHEGADA', 'TIPO DE SERVIÇO']
    df = pd.DataFrame(columns=columns)
    for i in page_indices:
        page = pdf.pages[i]
        text = page.extract_text()
        header = text.splitlines()[0]
        service_text, route_text = map(lambda x: x.strip().upper(), header.split('-'))
        service_dict = IDENTIFY_SERVICES_DICT[service_text]
        suffix = service_dict['suffix']
        service_id = service_dict['id']
        route_id = ROUTE_DICT[route_text]
        tables = page.extract_tables()
        for t in tables:
            new_rows = pd.DataFrame(t[1:],columns=columns)
            new_rows['trip_id'] = new_rows['PREFIXO'].apply(lambda x: f'TREM {x}_{suffix}')
            new_rows['service_id'] = service_id
            new_rows['trip_headsign'] = new_rows['DESTINO'].apply(lambda x: HEADSIGN_DICT.get(x))
            new_rows['direction_id'] =  new_rows['PREFIXO'].apply(lambda x: int(x[-3:]) % 2)
            new_rows['route_id'] = route_id
            new_rows['departure_time'] = new_rows['HORA DE PARTIDA']
            new_rows['arrival_time'] = new_rows['HORA DE CHEGADA']
            new_rows['trip_duration']  = (new_rows['arrival_time'].apply(lambda x: datetime.strptime(x, '%H:%M')) - new_rows['departure_time'].apply(lambda x: datetime.strptime(x, '%H:%M'))).dt.total_seconds()
            df = pd.concat([df, new_rows],axis=0, ignore_index=True)
    df['direction_id'] = df['direction_id'].astype(int)
    trips_df = df[['route_id', 'service_id', 'trip_id', 'trip_headsign', 'direction_id', 'departure_time', 'arrival_time', 'trip_duration']]
    return trips_df

def calculate_cumulative_distances(coords: list) -> list:
    distances = [0.0]
    for i in range(1, len(coords)):
        lon1, lat1 = coords[i-1]
        lon2,lat2 = coords[i]
        distance = geopy.distance.geodesic((lat1, lon1), (lat2,lon2)).meters
        distances.append(distances[-1]+distance)
    return distances


def to_sec(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 3600 + int(m) * 60

def to_hhmmss(s) -> str:
    return f"{s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"

def adjust_route(gdf: gpd.GeoDataFrame, stops_geometry_list: list, tol: int = 6):
    route = gdf[gdf['type'] == 'route']['geometry'][0] # Assumindo que rota de ida e rota de volta são iguais. 
    # ATUAL: Elas podem ser espelhadas. In fact, deveriam ser. No ramal SAR-GIM, a rota 0 tem 2 pontos que a 1 não, elas nem espalhadas perfeitamente são.
    # Por simplicidade, eu vou sempre usar o 0. Beleza.
    lookup = {(round(lon, tol), round(lat, tol)): i
              for i, (lon, lat) in enumerate(list(route.coords))}
    found = []
    for idx, geom in enumerate(stops_geometry_list):
        key = (round(geom.x, tol), round(geom.y, tol))
        if key in lookup: # Se a localização arredondada da estação está no dicionário, eu bati estação com ponto da rota.
            found.append((lookup[key], idx)) # Aí coloco o índice da rota, índice da estação.
    found.sort() # Ordenando pela ordem na rota em si.
    # Então algo como [(3,0), (17,11)] me diz que o ponto 3 da rota é a estação 0. O ponto 17 é a estação 11.
    route_station_indices = [i for i, _ in found]
    stop_order = [idx for _, idx in found]
    # Pra saber o índice de começo e fim da rota, como antes, temos:
    i_start, i_finish = found[0][0], found[-1][0]
    corrected_route = route.coords[i_start:i_finish+1]
    assert len(found) == len(stops_geometry_list), f"De {len(stops_geometry_list)} estações foram encontradas {len(found)}"
    return corrected_route, route_station_indices, stop_order
# Como esperamos que o trem pare DWELL segundos na estação, temos que corrigir os tempos.



def calculate_stop_times(clean_stops: gpd.GeoDataFrame, station_distances: list[float], running_time: int, trips_df: pd.DataFrame) -> list:
    rows = []    
    forward_ids = list(clean_stops['stop_id'])
    trip_distance = max(station_distances)
    
    assert pd.Series.nunique(trips_df['trip_duration']) == 1 # Restringe que isso só seja pra UM tipo de ramal/trem...
    # TODO: Guapimirim tem dois viagens 3 minutos mais longas nos dias úteis.
    # O horário de chegada na estação é o distância proporcional do início da viagem * tempo de viagem + dwell time acumulado
    forward_arrivals = [round((distance/ trip_distance) * running_time) + max(0,index-1) * DWELL for index, distance in enumerate(station_distances)]
    rev_d = [trip_distance - x for x in reversed(station_distances)]
    reverse_arrivals = [round(distance / trip_distance * running_time) + max(0, index-1) * DWELL
                        for index, distance in enumerate(rev_d)]
    reverse_ids = forward_ids[::-1]
    clean_stops['time_to_arrival'] = forward_arrivals

    # Para montar as viagens em si
    for row in trips_df.itertuples(index=False):
        trip_id, direction, departure = row.trip_id, row.direction_id, row.departure_time # type: ignore
        # Com a partida em segundos, a gente precisa das chegadas, soma o começo da viagem com a demora até a estação.
        # Aí a saída da estação tem o dwell se não for terminal.
        trip_start = to_sec(departure)
        ids = forward_ids if direction == 0 else reverse_ids
        offsets = forward_arrivals if direction == 0 else reverse_arrivals
        for seq, (stop_id, off) in enumerate(zip(ids, offsets), start=1):
            arr = to_hhmmss(trip_start + off)
            dep = arr if seq in (1, len(ids)) else to_hhmmss(trip_start + off + DWELL)
            rows.append((trip_id, arr, dep, stop_id, seq))
    assert len(rows) == len(trips_df) * len(clean_stops), 'Devemos ter tantos stop times quanto a matriz de viagens * a matriz de paradas'   # 304
    assert forward_arrivals[-1] == max(trips_df['trip_duration'])
    assert reverse_arrivals[-1] == max(trips_df['trip_duration'])
    return rows




def build_gtfs(file:str, timetable_pages: list[int]):
    gdf = gpd.read_file(file)
    stops = gdf[gdf['railway'] == 'stop']
    stops_geometry_list = list(stops['geometry'])
    trips = extract_trips(timetable_pages,TIMETABLE_PDF)
    corrected_route, route_station_indices, stop_order = adjust_route(gdf, stops_geometry_list)
    i_start, _ = min(route_station_indices), max(route_station_indices)
    # Correção por que, possivelmente, i_start não é 0, pois pode-se ter pontos na rota anteriores a primeira estacao
    station_indices = [i - i_start for i in route_station_indices]
    # Agora sim, distancias
    distances = calculate_cumulative_distances(corrected_route)
    assert distances[station_indices[0]] == 0.0, 'A distância acumulada no começo deve ser 0.'
    assert len(station_indices) == len(stops_geometry_list)
    intermediate_stations = len(station_indices) - 2
    #TODO: Se você restringir running time dessa forma, você só pode ter um ramal/tipo de viagem de mesma duração.
    # O ideal era isso ser vetorial?
    # Running time é a duração da jornada - o tempo parado nas estações não terminais.
    # Se você fosse, digamos, fazer todos os ramais de uma vez, o que não sei se é recomendado, você teria que ter algo como:
    # trips[duração daquele ramal ( e aí talvez já sejam multiplas opções a colapsar)] - intermediate stations do ramal * DWELL (assumindo mesmo dwell)
    # Como trips constroi um data frame que já tem route id, talvez seja possível. 
    # Note-se que eu montei na mão meu routes.txt, o que é uma questão. Eu diria que uma rota é um ramal, porque os expressos são colocados do mesmo jeitão.
    # O problema é, em adjust route, você assume UM geojson (do ramal específico), e aí ajusta de acordo. Qual o problema em só appendar aos arquivos txt?
    # Serviços paradores e expressos? safoda eles.

    running_time = max(trips['trip_duration']) - intermediate_stations * DWELL # Por que não tem dwell time nos terminais. 
    clean_stops = assemble_stops_gpd(stops)
    clean_stops.to_csv('out/stops.txt',index=False)
    station_distances = [distances[i] for i in station_indices]
    assert clean_stops['stop_id'].is_unique


    clean_stops['distance'] = station_distances

    rows = calculate_stop_times(running_time=running_time,station_distances=station_distances,clean_stops=clean_stops,trips_df=trips)
    # O tempo de chegada na estação é distância proporcional * tempo da viagem, arredondado, em segundos.
    assert len(rows) == len(trips) * len(clean_stops)   # 304
    with open("out/stop_times.txt", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["trip_id","arrival_time","departure_time","stop_id","stop_sequence"])
        w.writerows(rows) 

#TODO: Add shapes of routes.

if __name__ == '__main__':
    build_gtfs('saracuruna_VI.geojson', [10, 17, 24])



