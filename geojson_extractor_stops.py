from asttokens.util import is_expr
from datetime import datetime

import geopandas as gpd
import geopy.distance
import pandas as pd
import pdfplumber
from shapely.geometry import LineString, MultiLineString
from shapely.ops import linemerge

from constants import (
    DWELL,
    HEADSIGN_DICT,
    IDENTIFY_SERVICES_DICT,
    RAMAIS_DICT,
    ROUTE_DICT,
    STOP_IDS,
    TIMETABLE_PDF,
    EXPRESSO_STOPS
)


def assemble_stops_gpd(s: gpd.GeoDataFrame, stop_order: list[int]) -> gpd.GeoDataFrame:
    new_df = s.copy(deep=True)
    is_stop = (new_df['railway'] == 'stop') | (new_df['public_transport'] == 'stop_position')
    stops = new_df[is_stop & new_df['name'].notna()].reset_index(drop=True)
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
    def _dur(dep:str, arr: str):
        d = datetime.strptime(dep, '%H:%M')
        a = datetime.strptime(arr, '%H:%M')
        sec = (a - d).total_seconds()
        return sec + 86400 if sec < 0 else sec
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
            #assert (new_rows['TIPO DE SERVIÇO'].str.upper() == 'PARADOR').all(), f'{route_id}: serviço não-parador exige lista de paradas própria — não implementado'
            new_rows['trip_id'] = new_rows['PREFIXO'].apply(lambda x: f'TREM {x}_{suffix}')
            new_rows['service_id'] = service_id
            new_rows['trip_headsign'] = new_rows['DESTINO'].apply(lambda x: HEADSIGN_DICT[x])
            new_rows['direction_id'] =  new_rows['PREFIXO'].apply(lambda x: int(x[-3:]) % 2)
            new_rows['route_id'] = route_id
            new_rows['departure_time'] = new_rows['HORA DE PARTIDA']
            new_rows['arrival_time'] = new_rows['HORA DE CHEGADA']
            new_rows['shape_id'] = new_rows['direction_id'].apply(lambda d: f'SHP_{route_id}_{d}')
            new_rows['trip_duration'] = [_dur(dp, ar) for dp, ar in zip(new_rows['departure_time'], new_rows['arrival_time'])]
            new_rows['express'] = new_rows['TIPO DE SERVIÇO'].apply(lambda d: d.upper()) == 'EXPRESSO'
            new_rows['origin_station_id'] = new_rows['ORIGEM'].apply(lambda d: STOP_IDS[HEADSIGN_DICT.get(d, d)])
            new_rows['destination_station_id'] = new_rows['trip_headsign'].apply(lambda d: STOP_IDS[d])
            df = pd.concat([df, new_rows],axis=0, ignore_index=True)
    df['direction_id'] = df['direction_id'].astype(int)
    trips_df = df
    assert all(trips_df['trip_headsign']), 'Toda viagem tem que ter headsign'
    assert trips_df.route_id.nunique() == 1, 'Tenho que só operar um route id aqui.'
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


def adjust_route(gdf: gpd.GeoDataFrame, geojson_ids_to_consider: list[int],
                 expected_end_stop_id: str | None = None,
                 max_perp: float = 150.0) -> tuple[list[tuple[float, float]], list[int], list[int]]:
    ids_to_consider = [f'relation/{i}' for i in geojson_ids_to_consider]
    routes = gdf[(gdf['type'] == 'route') & (gdf['id'].isin(ids_to_consider))]['geometry']

    # ---- monta a spine ----
    if any(isinstance(r, MultiLineString) for r in routes):
        # export já vem pré-filtrado pela relação, então railway=='rail' basta
        rails = gdf[gdf['railway'] == 'rail']
        parts = [list(g.coords) for g in rails.geometry if len(g.coords) >= 2]

        def dist(a, b):
            return geopy.distance.geodesic((a[1], a[0]), (b[1], b[0])).meters

        chain = parts.pop(0)
        while parts:
            best_i, best_flip, best_d = None, False, float('inf')
            for i, seg in enumerate(parts):
                for flip in (False, True):
                    s = seg[::-1] if flip else seg
                    d = min(dist(chain[-1], s[0]), dist(chain[0], s[-1]))
                    if d < best_d:
                        best_i, best_flip, best_d = i, flip, d
            seg = parts.pop(best_i)
            if best_flip:
                seg = seg[::-1]
            if dist(chain[-1], seg[0]) <= dist(chain[0], seg[-1]):
                chain += seg
            else:
                chain = seg + chain
        route = LineString(chain)
    else:
        route = linemerge(list(routes))
    assert route.geom_type == 'LineString', 'spine não fechou em LineString única'

    # ---- estações: filtro largo (aceita stop_position sem railway=stop) ----
    is_stop = (gdf['railway'] == 'stop') | (gdf['public_transport'] == 'stop_position')
    stops = gdf[is_stop & gdf['name'].notna()].reset_index(drop=True)
    osm_names = set(stops['name'])   
    # ---- projeta na spine, em metros (UTM 23S) ----
    route_utm = gpd.GeoSeries([route], crs=4326).to_crs(31983).iloc[0]
    stops_utm = stops.to_crs(31983)
    stops = stops.assign(
        _perp=[route_utm.distance(g) for g in stops_utm.geometry],
        _chain=[route_utm.project(g) for g in stops_utm.geometry],
    )

    # ---- dedup: 1 nó por nome, o mais perto da spine (pega a plataforma certa) ----
    keep = stops.sort_values('_perp').drop_duplicates('name', keep='first').index
    stops = stops.loc[keep].sort_values('_chain')

    # ---- guarda: toda estação tem que estar SOBRE a spine ----
    off = stops[stops['_perp'] > max_perp]
    assert off.empty, (
        f"{len(off)} estação(ões) fora da spine (>{max_perp:.0f} m) — "
        f"spine incompleta ou nó de outro leito: {list(off['name'])}"
    )

    # ---- mapeia cada estação ao vértice mais próximo (índice na route) ----
    coords_utm = list(route_utm.coords)
    stops_utm = stops.to_crs(31983)

    def nearest_vertex(g):
        return min(range(len(coords_utm)),
                   key=lambda k: (coords_utm[k][0] - g.x) ** 2 + (coords_utm[k][1] - g.y) ** 2)

    route_station_indices = [nearest_vertex(g) for g in stops_utm.geometry]
    stop_order = list(stops.index)  # índices na frame larga (is_stop & notna & reset_index)

    # ---- recorta a spine entre 1ª e última estação ----
    i_start, i_finish = min(route_station_indices), max(route_station_indices)
    corrected_route = list(route.coords[i_start:i_finish + 1])

    # ---- orientação: última estação = fim esperado do sentido 0 ----
    last_stop_id = STOP_IDS[stops.loc[stop_order[-1], 'name']]
    if last_stop_id != expected_end_stop_id:
        first_stop_id = STOP_IDS[stops.loc[stop_order[0], 'name']]
        assert first_stop_id == expected_end_stop_id, \
            f'{expected_end_stop_id} não é ponta da rota ({first_stop_id}, {last_stop_id})'
        corrected_route = corrected_route[::-1]
        n = len(corrected_route)
        route_station_indices = [n - 1 - (i - i_start) for i in reversed(route_station_indices)]
        stop_order = stop_order[::-1]
    kept_names = set(stops['name']) 
    missing = osm_names - kept_names
    assert not missing, f"{route_id}: OSM tem estações que não entraram: {missing}"
    return corrected_route, route_station_indices, stop_order


def build_shape_rows(route_id: str, corrected_route: list[tuple[float, float]], distances: list) -> gpd.GeoDataFrame:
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
    shape_df = gpd.GeoDataFrame(columns=["shape_id","shape_pt_lat","shape_pt_lon","shape_pt_sequence","shape_dist_traveled"],data=rows)
    return shape_df


def calculate_stop_times(clean_stops: gpd.GeoDataFrame, station_distances: list[float], trips_df: pd.DataFrame) -> gpd.GeoDataFrame:
    rows = []    
    forward_ids = list(clean_stops['stop_id'])
    reverse_ids = forward_ids[::-1]
    trip_distance = max(station_distances)
    def calculate_arrivals(trip_id: str, trip_duration: float, clean_stops: pd.DataFrame, trip_direction: int, is_express: bool = False, ):
        if is_express:
            express_stops = EXPRESSO_STOPS[route_id]
            stops_to_consider = clean_stops[clean_stops['stop_id'].isin(express_stops)]
        else:
            stops_to_consider = clean_stops
        if trip_direction == 0:
            station_distances = list(stops_to_consider['distance'])
        else:
            station_distances = [trip_distance - x for x in reversed(list(stops_to_consider['distance']))]
        intermediate_stations = len(station_distances) - 2 # Todas as estações exceto 2 terminais.
        running_time =  trip_duration - (DWELL * intermediate_stations) # Tempo de viagem é o total - o tempo parado nas estações intermediárias
        assert running_time > 0, f'{trip_id}: percurso menor que dwell acumulado'
        return [round((station_distance/ trip_distance) * running_time) + max(0,index-1) * DWELL for index, station_distance in enumerate(station_distances)]
    expected = 0
    # Para montar as viagens em si
    for row in trips_df.itertuples(index=False):
        trip_id, direction, departure, trip_duration, is_express, route_id, origin_id, destination_id = row.trip_id, row.direction_id, row.departure_time, row.trip_duration, row.express, row.route_id, row.origin_station_id, row.destination_station_id # type: ignore
        # Com a partida em segundos, a gente precisa das chegadas, soma o começo da viagem com a demora até a estação.
        # Aí a saída da estação tem o dwell se não for terminal.
        trip_start = to_sec(departure)
        if is_express:
            express_stops = EXPRESSO_STOPS[route_id]
            ids = clean_stops[clean_stops['stop_id'].isin(express_stops)]['stop_id'] if direction == 0 else clean_stops[clean_stops['stop_id'].isin(express_stops)]['stop_id'][::-1]
            ids = list(ids)
        else:
            ids = forward_ids if direction == 0 else reverse_ids
        expected+=len(ids)
        offsets = calculate_arrivals(trip_id, trip_duration, clean_stops=clean_stops, is_express=is_express,trip_direction=direction)
        assert offsets[-1] == trip_duration, 'A última chegada deve coincidir com o final da viagem.'
        trip_stop_times = []
        for seq, (stop_id, off) in enumerate(zip(ids, offsets), start=1):
            arr = to_hhmmss(trip_start + off)
            dep = arr if seq in (1, len(ids)) else to_hhmmss(trip_start + off + DWELL)
            trip_stop_times.append((trip_id, arr, dep, stop_id, seq))
        assert trip_stop_times[0][-2] == origin_id, 'O começo da viagem tem que ser o primeiro stop time'
        assert trip_stop_times[-1][-2] == destination_id, 'O fim da viagem tem que ser o último stop time'
        rows.extend(trip_stop_times)
        print(2)
    assert len(rows) == expected, 'Devemos ter tantos stop times quanto a matriz de viagens * a matriz de paradas (contando os expressos)'   # 304
    stop_times_df =  gpd.GeoDataFrame(data=rows, columns=["trip_id","arrival_time","departure_time","stop_id","stop_sequence"])
    return stop_times_df



def build_gtfs(file:str, timetable_pages: list[int], route_id: str, geojson_ids_to_consider: list[int], end_stop_id: str | None) -> tuple[gpd.GeoDataFrame,gpd.GeoDataFrame,pd.DataFrame,gpd.GeoDataFrame]:
    
    gdf = gpd.read_file(file)
    trips = extract_trips(timetable_pages,TIMETABLE_PDF)
    
    corrected_route, route_station_indices, stop_order = adjust_route(gdf,geojson_ids_to_consider=geojson_ids_to_consider,expected_end_stop_id=end_stop_id)

    i_start, _ = min(route_station_indices), max(route_station_indices)
    # Correção por que, possivelmente, i_start não é 0, pois pode-se ter pontos na rota anteriores a primeira estacao
    station_indices = [i - i_start for i in route_station_indices]
    # Agora sim, distancias
    distances = calculate_cumulative_distances(corrected_route)
    assert distances[station_indices[0]] == 0.0, 'A distância acumulada no começo deve ser 0.'

    clean_stops = assemble_stops_gpd(gdf, stop_order)
    assert len(station_indices) == len(clean_stops)
    assert clean_stops['stop_id'].is_unique
    station_distances = [distances[i] for i in station_indices]
    shape_df = build_shape_rows(route_id, corrected_route, distances)
    clean_stops['distance'] = station_distances

    stop_times_df = calculate_stop_times(station_distances=station_distances,clean_stops=clean_stops,trips_df=trips)
    # O tempo de chegada na estação é distância proporcional * tempo da viagem, arredondado, em segundos.
    par = trips[trips['direction_id'] == 0].iloc[0]
    assert STOP_IDS[par['DESTINO']] == clean_stops['stop_id'].iloc[-1], \
        'rota orientada ao contrário do sentido 0'

    return clean_stops, shape_df, trips, stop_times_df



def write_df_to_txt(df: pd.DataFrame | gpd.GeoDataFrame, file_path: str, desired_columns: list[str]):
    df = df[desired_columns]
    df.to_csv(file_path, index=False)


if __name__ == '__main__':
    stops_dfs = []
    shape_dfs= []
    stop_times_dfs = []
    trips_dfs = []
    for route_id, route_dict in RAMAIS_DICT.items():
        stops, shape, trips, stop_times = build_gtfs(route_dict['geojson_path'], route_dict['pdf_pages'], route_id,
route_dict.get('route_ids_to_consider'),end_stop_id=route_dict.get('end_stop_id'))
        stops_dfs.append(stops)
        stop_times_dfs.append(stop_times)
        shape_dfs.append(shape)
        trips_dfs.append(trips)
    trips_master_df = pd.concat(trips_dfs)
    write_df_to_txt(trips_master_df,'out/trips.txt', ['route_id','service_id','trip_id','trip_headsign','direction_id','shape_id'])
    shapes_master_df = pd.concat(shape_dfs)
    write_df_to_txt(shapes_master_df, 'out/shapes.txt',['shape_id','shape_pt_lat','shape_pt_lon','shape_pt_sequence','shape_dist_traveled'])
    stop_times_master_df = pd.concat(stop_times_dfs)
    write_df_to_txt(stop_times_master_df, 'out/stop_times.txt', ['trip_id','arrival_time','departure_time','stop_id','stop_sequence'])
    stops_master_df = pd.concat(stops_dfs)
    # Clean up duplicate stops shared by routes
    stops_master_df = stops_master_df.drop_duplicates('stop_id')
    write_df_to_txt(stops_master_df, 'out/stops.txt',['stop_name','stop_lat','stop_lon','location_type','stop_id'])


#tar -a -c -f output.zip *  

