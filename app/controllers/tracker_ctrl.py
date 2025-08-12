from tkinter import messagebox
from app.models.phone_tracker import PhoneTrackerPro
from app.views.map_view import MapGenerator
from app.models.database import Database
import os

class PhoneTrackerApp:
    def __init__(self, root):
        self.root = root
        self.api_key = "hhhh"  # À sécuriser en production
        
        # Initialisation des composants
        self.tracker = PhoneTrackerPro(self.api_key)  # Utilisation de la version Pro
        self.map_gen = MapGenerator()
        self.map_file = "data/maps/last_location.html"
        self.db = Database()
        
        # Création des dossiers nécessaires
        os.makedirs(os.path.dirname(self.map_file), exist_ok=True)
        
        from app.views.app_ui import PhoneTrackerUI
        self.ui = PhoneTrackerUI(root, self)

    def track_number(self, number):
        try:
            # 1. Traitement du numéro
            result = self.tracker.track(number)
            
            # 2. Sauvegarde en base
            self.db.save_search({
                'number': result['number'],
                'location': result.get('country', 'Inconnu'),
                'operator': result['operator'],
                'latitude': result['coordinates'][0],
                'longitude': result['coordinates'][1],
                'address': str(result['address'])  # Conversion en string pour la DB
            })
            
            # 3. Génération de la carte
            self.map_gen.generate_map(result)
            
            # 4. Affichage des résultats
            formatted_results = self.format_results(result)
            self.ui.display_results(formatted_results)
            
        except ValueError as e:
            messagebox.showerror("Erreur de validation", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue:\n{str(e)}")

    def get_map_path(self):
        """Retourne le chemin absolu du fichier de carte"""
        if os.path.exists(self.map_file):
            return os.path.abspath(self.map_file)
        return None

    def format_results(self, data):
        """Formatage amélioré des résultats"""
        address = data.get('address', {})
        return (
            f"📱 NUMÉRO: {data['number']}\n\n"
            f"🌍 LOCALISATION\n"
            f"• Pays: {data.get('country', 'Inconnu')}\n"
            f"• Ville: {address.get('city', 'Non disponible')}\n"
            f"• Rue: {address.get('road', 'Non disponible')}\n"
            f"• Code postal: {address.get('postcode', 'Non disponible')}\n\n"
            f"📶 OPÉRATEUR: {data.get('operator', 'Inconnu')}\n"
            f"⏱ Fuseau horaire: {data.get('timezone', 'Inconnu')}\n\n"
            f"📌 COORDONNÉES (précision: {data.get('confidence', 0)}/10)\n"
            f"• Latitude: {data['coordinates'][0]:.6f}\n"
            f"• Longitude: {data['coordinates'][1]:.6f}\n\n"
            f"🗺️ Carte générée: {self.get_map_path() or 'Non disponible'}"
        )