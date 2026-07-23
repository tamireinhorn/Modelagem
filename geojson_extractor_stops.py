import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString
import geopy.distance
import csv
import pdfplumber
from datetime import datetime
from typing import TypedDict
import os

class ServiceDict(TypedDict):
    suffix: str
    id: str

class RamalDict(TypedDict):
    geojson_path: str
    pdf_pages: list[int]


RAMAIS_DICT: dict[str, RamalDict] = {
    'SAR-VIN': {'geojson_path': 'SAR_VIN.geojson', 'pdf_pages': [10,17,24]},
    'SAR-GIM': {'geojson_path': 'SAR_GIM.geojson', 'pdf_pages': [11,18,25]},
    'CBL-SAR': {'geojson_path': 'CBL_SAR.geojson', 'pdf_pages': [8,15,22]}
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
    'VINII': 'Vila Inhomirim',
    'SARII': 'Saracuruna',
    'Vila Inhomirim': 'Vila Inhomirim',
    'Saracuruna': 'Saracuruna',
    'GUAII': 'Guapimirim',
    'Guapimirim': 'Guapimirim',
    'DPOII': 'Central do Brasil'
}
ROUTE_DICT = {
    'VILA': 'SAR-VIN',
    'GUAPIMIRIM': 'SAR-GIM',
    'SARACURUNA': 'CBL-SAR'

}
DWELL = 30



TIMETABLE_PDF  = pdfplumber.open("Anexo 01.C_ Grade Horaria Operacional Inicial.pdf")


def assemble_stops_gpd(s: gpd.GeoDataFrame, stop_order: list[int]) -> gpd.GeoDataFrame:
    new_df = s.copy(deep=True)
    stops = new_df[new_df['railway'] == 'stop']
    stops.reset_index(drop=True,inplace=True)
    clean_stops = gpd.GeoDataFrame()
    clean_stops['stop_name'] = stops['name']
    clean_stops['stop_lat'] = stops['geometry'].y
    clean_stops['stop_lon'] = stops['geometry'].x
    clean_stops['location_type'] = 0
    clean_stops['stop_id'] = stops['name'].apply(lambda x: STOP_IDS[x])
    return clean_stops.iloc[stop_order].reset_index(drop=True)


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
            assert (new_rows['TIPO DE SERVIÇO'].str.upper() == 'PARADOR').all(), f'{route_id}: serviço não-parador exige lista de paradas própria — não implementado'
            new_rows['trip_id'] = new_rows['PREFIXO'].apply(lambda x: f'TREM {x}_{suffix}')
            new_rows['service_id'] = service_id
            new_rows['trip_headsign'] = new_rows['DESTINO'].apply(lambda x: HEADSIGN_DICT.get(x))
            new_rows['direction_id'] =  new_rows['PREFIXO'].apply(lambda x: int(x[-3:]) % 2)
            new_rows['route_id'] = route_id
            new_rows['departure_time'] = new_rows['HORA DE PARTIDA']
            new_rows['arrival_time'] = new_rows['HORA DE CHEGADA']
            new_rows['shape_id'] = new_rows['direction_id'].apply(lambda d: f'SHP_{route_id}_{d}')
            new_rows['trip_duration']  = (new_rows['arrival_time'].apply(lambda x: datetime.strptime(x, '%H:%M')) - new_rows['departure_time'].apply(lambda x: datetime.strptime(x, '%H:%M'))).dt.total_seconds()
            df = pd.concat([df, new_rows],axis=0, ignore_index=True)
    df['direction_id'] = df['direction_id'].astype(int)
    trips_df = df[['route_id', 'service_id', 'trip_id', 'trip_headsign', 'direction_id', 'departure_time', 'arrival_time', 'trip_duration', 'shape_id']]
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


def to_hhmmss(s: int) -> str:
    return f"{s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"


def adjust_route(gdf: gpd.GeoDataFrame, tol: int = 6) -> tuple[list[tuple[float, float]], list[int], list[int]]:
    route: LineString = gdf[gdf['type'] == 'route']['geometry'][0] # Assumindo que rota de ida e rota de volta são iguais.
    stops = gdf[gdf['railway'] == 'stop'].reset_index(drop=True)
    # ATUAL: Elas podem ser espelhadas. In fact, deveriam ser. No ramal SAR-GIM, a rota 0 tem 2 pontos que a 1 não, elas nem espalhadas perfeitamente são.
    # Por simplicidade, eu vou sempre usar o 0. Beleza.
    lookup = {(round(lon, tol), round(lat, tol)): i
              for i, (lon, lat) in enumerate(list(route.coords))}
    found = []
    for idx, geom in stops.geometry.items():
        key = (round(geom.x, tol), round(geom.y, tol))
        if key in lookup: # Se a localização arredondada da estação está no dicionário, eu bati estação com ponto da rota.
            found.append((lookup[key], idx)) # Aí coloco o índice da rota, índice da estação.
        else:
            print(key)
    found.sort() # Ordenando pela ordem na rota em si.
    # Então algo como [(3,0), (17,11)] me diz que o ponto 3 da rota é a estação 0. O ponto 17 é a estação 11.
    route_station_indices = [i for i, _ in found]
    stop_order = [idx for _, idx in found]
    # Pra saber o índice de começo e fim da rota, como antes, temos:
    i_start, i_finish = found[0][0], found[-1][0]
    corrected_route = route.coords[i_start:i_finish+1]
    assert len(found) == len(stops), f"De {len(stops)} estações foram encontradas {len(found)}"
    return corrected_route, route_station_indices, stop_order
# Como esperamos que o trem pare DWELL segundos na estação, temos que corrigir os tempos.


def build_shape_rows(route_id: str, corrected_route: list[tuple[float, float]], distances: list) -> list:
    total = distances[-1]
    n = len(corrected_route)
    rows = []
    fwd = f"SHP_{route_id}_0"
    rev = f"SHP_{route_id}_1"
    for i, (lon, lat) in enumerate(corrected_route):
        rows.append((fwd, lat, lon, i + 1, round(distances[i], 1)))
    for i, (lon, lat) in enumerate(reversed(corrected_route)):
        d = total - distances[n - 1 - i]
        rows.append((rev, lat, lon, i + 1, round(d, 1)))
    return rows


def calculate_stop_times(clean_stops: gpd.GeoDataFrame, station_distances: list[float], trips_df: pd.DataFrame) -> list:
    rows = []    
    forward_ids = list(clean_stops['stop_id'])
    reverse_ids = forward_ids[::-1]
    trip_distance = max(station_distances)
    intermediate_stations = len(station_distances) - 2 # Todas as estações exceto 2 terminais.
    rev_d = [trip_distance - x for x in reversed(station_distances)]
    def calculate_arrivals(trip_id: str, trip_duration: float, station_distances: list[float]):
        running_time =  trip_duration - (DWELL * intermediate_stations) # Tempo de viagem é o total - o tempo parado nas estações intermediárias
        assert running_time > 0, f'{trip_id}: percurso menor que dwell acumulado'
        return [round((station_distance/ trip_distance) * running_time) + max(0,index-1) * DWELL for index, station_distance in enumerate(station_distances)]

    # Para montar as viagens em si
    for row in trips_df.itertuples(index=False):
        trip_id, direction, departure, trip_duration = row.trip_id, row.direction_id, row.departure_time, row.trip_duration # type: ignore
        # Com a partida em segundos, a gente precisa das chegadas, soma o começo da viagem com a demora até a estação.
        # Aí a saída da estação tem o dwell se não for terminal.
        trip_start = to_sec(departure)
        ids = forward_ids if direction == 0 else reverse_ids
        offsets = calculate_arrivals(trip_id, trip_duration, station_distances if direction == 0 else rev_d)
        assert offsets[-1] == trip_duration, 'A última chegada deve coincidir com o final da viagem.'
        for seq, (stop_id, off) in enumerate(zip(ids, offsets), start=1):
            arr = to_hhmmss(trip_start + off)
            dep = arr if seq in (1, len(ids)) else to_hhmmss(trip_start + off + DWELL)
            rows.append((trip_id, arr, dep, stop_id, seq))
    assert len(rows) == len(trips_df) * len(clean_stops), 'Devemos ter tantos stop times quanto a matriz de viagens * a matriz de paradas'   # 304
    return rows



def build_gtfs(file:str, timetable_pages: list[int], route_id: str):
    
    gdf = gpd.read_file(file)
    trips = extract_trips(timetable_pages,TIMETABLE_PDF)
    trips[['route_id','service_id','trip_id','trip_headsign','direction_id', 'shape_id']].to_csv('out/trips.txt', mode='a', header= not os.path.exists('out/trips.txt'),index=False)
    corrected_route, route_station_indices, stop_order = adjust_route(gdf)

    i_start, _ = min(route_station_indices), max(route_station_indices)
    # Correção por que, possivelmente, i_start não é 0, pois pode-se ter pontos na rota anteriores a primeira estacao
    station_indices = [i - i_start for i in route_station_indices]
    # Agora sim, distancias
    distances = calculate_cumulative_distances(corrected_route)
    assert distances[station_indices[0]] == 0.0, 'A distância acumulada no começo deve ser 0.'

    clean_stops = assemble_stops_gpd(gdf, stop_order)
    assert len(station_indices) == len(clean_stops)
    clean_stops.to_csv('out/stops.txt',mode='a',header=not os.path.exists('out/stops.txt'),index=False)
    station_distances = [distances[i] for i in station_indices]
    shape_rows = build_shape_rows(route_id, corrected_route, distances)
    shape_path = "out/shapes.txt"
    write_header = not os.path.exists(shape_path)
    with open(shape_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(["shape_id","shape_pt_lat","shape_pt_lon","shape_pt_sequence","shape_dist_traveled"])
        w.writerows(shape_rows) 

    assert clean_stops['stop_id'].is_unique


    clean_stops['distance'] = station_distances

    rows = calculate_stop_times(station_distances=station_distances,clean_stops=clean_stops,trips_df=trips)
    # O tempo de chegada na estação é distância proporcional * tempo da viagem, arredondado, em segundos.
    assert len(rows) == len(trips) * len(clean_stops)   # 304
    stop_times_path = 'out/stop_times.txt'
    write_header = not os.path.exists(stop_times_path)
    with open(stop_times_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if write_header: 
            w.writerow(["trip_id","arrival_time","departure_time","stop_id","stop_sequence"])
        w.writerows(rows) 


if __name__ == '__main__':
    for f in ['trips.txt','stops.txt','shapes.txt','stop_times.txt']:
        if os.path.exists(f'out/{f}'): 
            os.remove(f'out/{f}')
    for route_id, route_dict in RAMAIS_DICT.items():
        build_gtfs(route_dict['geojson_path'], route_dict['pdf_pages'], route_id)

    pd.read_csv('out/stops.txt').drop_duplicates('stop_id').to_csv('out/stops.txt', index=False)

#tar -a -c -f output.zip *  

#TODO: Demais ramais. Limpar OSM com as cores, a correção que fiz no GEOJSON pra ter o saracuruna certo em SAR-GIM e adicionar a parada de Santa Guilhermina em SAR-GIM.