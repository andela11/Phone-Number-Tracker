# Vue de la carte pour la localisation
import folium
from folium.plugins import MarkerCluster
import os

class MapGenerator:
    def __init__(self):
        self.map_dir = "data/maps"
        os.makedirs(self.map_dir, exist_ok=True)
    
    def generate_map(self, tracking_data):
        lat, lng = tracking_data['coordinates']
        m = folium.Map(location=[lat, lng], zoom_start=13)
        
        folium.Marker(
            [lat, lng],
            popup=f"<b>Numéro:</b> {tracking_data['number']}<br>"
                 f"<b>Opérateur:</b> {tracking_data['operator']}",
            icon=folium.Icon(color="red", icon="phone")
        ).add_to(m)
        
        folium.Circle(
            location=[lat, lng],
            radius=5000,
            color='blue',
            fill=True,
            fill_opacity=0.2
        ).add_to(m)
        
        map_path = os.path.join(self.map_dir, "last_location.html")
        m.save(map_path)