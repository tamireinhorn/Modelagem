import geojson
import geopandas as gpd

def assemble_stops_gpd(file: str) -> gpd.GeoDataFrame:
    gdf = gpd.read_file(file)
    stops = gdf[gdf['railway'] == 'stop']
    stops.reset_index(drop=True,inplace=True)
    clean_stops = gpd.GeoDataFrame()
    clean_stops['stop_name'] = stops['name']
    clean_stops['stop_lat'] = stops['geometry'].y
    clean_stops['stop_lon'] = stops['geometry'].x
    clean_stops['location_type'] = 0
    clean_stops['stop_id'] = stops['id']
    return clean_stops