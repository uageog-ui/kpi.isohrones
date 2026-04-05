# -*- coding: utf-8 -*-
import osmnx as ox
import city2graph as c2g
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import Point

# 1. Налаштування (Метро КПІ)
lat, lon = 50.4501, 30.4685
threshold_dist = 375 # 5 хвилин пішки (75 м/хв)

print("1. Завантаження мережі доріг...")
G_osm = ox.graph_from_point((lat, lon), dist=800, network_type='walk')
gdf_nodes, gdf_edges = ox.graph_to_gdfs(G_osm)

# Переводимо в метри (UTM 36N для Києва)
gdf_nodes = gdf_nodes.to_crs(epsg=32636)
gdf_edges = gdf_edges.to_crs(epsg=32636)

# Створюємо точку центру в метрах
center_point_gdf = gpd.GeoDataFrame(geometry=[Point(lon, lat)], crs="EPSG:4326").to_crs(epsg=32636)
center_point_meta = center_point_gdf.geometry.iloc[0]

print("2. Побудова графа...")
G_nx = c2g.gdf_to_nx(nodes=gdf_nodes, edges=gdf_edges)

isochrone_poly = None
try:
    print("3. Розрахунок ізохрони...")
    # Отримуємо FeatureCollection
    isochrone_poly = c2g.create_isochrone(
        graph=G_nx, 
        center_point=center_point_meta, 
        threshold=threshold_dist
    )
    print("Успіх! Розраховано.")
except Exception as e:
    print(f"Помилка розрахунку: {e}")

# 4. ВІЗУАЛІЗАЦІЯ (Фінальна версія)
if isochrone_poly is not None:
    print("4. Малюємо карту...")
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Малюємо дороги
    gdf_edges.plot(ax=ax, color='#cccccc', alpha=0.5, linewidth=1)
    
    # КЛЮЧОВИЙ МОМЕНТ: перетворюємо FeatureCollection у таблицю
    # Ми використовуємо метод from_features, який ігнорує помилку 'featurecollection'
    iso_gdf = gpd.GeoDataFrame.from_features(isochrone_poly, crs="EPSG:32636")
    
    # Малюємо зону
    iso_gdf.plot(ax=ax, color='blue', alpha=0.3, label='5 хв пішки')
    
    # Центр (метро КПІ)
    # Використовуємо .x та .y для координат точки
    plt.scatter(center_point_meta.x, center_point_meta.y, color='red', marker='x', s=100)
    
    plt.title("Зона 5-хвилинної доступності (Метро КПІ)")
    plt.axis('off')
    plt.show()



