import tkinter as tk
from tkinter import ttk, messagebox
import phonenumbers
from phonenumbers import geocoder, carrier
from opencage.geocoder import OpenCageGeocode
import tkintermapview

class PhoneTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Localisateur de Numéro")
        self.root.geometry("750x850")
        
        # Configuration de la clé API
        self.API_KEY = "04b67f6ef9f04c21a6a3c16783ee9c49"  # ← REMPLACEZ CE TEXTE par votre vraie clé
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Titre
        ttk.Label(self.main_frame, text="Localisateur de Numéro",font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Champ de saisie
        input_frame = ttk.Frame(self.main_frame)
        input_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(input_frame, text="Numéro (ex: +33612345678):").pack(side=tk.LEFT)
        self.number_entry = ttk.Entry(input_frame, width=25)
        self.number_entry.pack(side=tk.LEFT, padx=10)
        self.number_entry.focus()
        
        # Bouton Rechercher
        ttk.Button(self.main_frame, text="Rechercher",command=self.verify_and_track).pack(pady=10)
        
        # Carte
        self.map_frame = ttk.LabelFrame(self.main_frame, text="Localisation")
        self.map_frame.pack(fill=tk.BOTH, expand=True)
        
        try:
            self.map_widget = tkintermapview.TkinterMapView(self.map_frame, width=700, height=350)
            self.map_widget.pack(fill=tk.BOTH, expand=True)
            self.map_widget.set_tile_server("https://mt0.google.com/vt/lyrs=m&hl=en&x={x}&y={y}&z={z}&s=Ga", max_zoom=22)
        except:
            self.map_widget = None
            ttk.Label(self.map_frame, text="Carte non disponible").pack()
        
        # Zone de résultats
        self.result_text = tk.Text(self.main_frame, height=12, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(self.main_frame, command=self.result_text.yview)
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Vérification initiale de la clé
        self.verify_api_key()
    
    def verify_api_key(self):
        """Vérifie que la clé API a bien été changée"""
        if "votre_clé_api_ici" in self.API_KEY:
            messagebox.showerror(
                "Clé API manquante",
                "Vous devez obtenir une clé API gratuite sur:\n"
                "https://opencagedata.com/api\n\n"
                "Et la remplacer dans le code à la ligne 11."
            )
            return False
        return True
    
    def verify_and_track(self):
        """Vérifie la clé avant de lancer la recherche"""
        if not self.verify_api_key():
            return
        
        self.track_number()
    
    def track_number(self):
        """Fonction principale de localisation"""
        try:
            # Réinitialisation
            self.result_text.delete(1.0, tk.END)
            if self.map_widget:
                self.map_widget.delete_all_marker()
            
            # Récupération du numéro
            numero = self.number_entry.get().strip()
            if not numero:
                messagebox.showwarning("Erreur", "Veuillez entrer un numéro")
                return
            
            # Analyse du numéro
            try:
                parsed_num = phonenumbers.parse(numero)
                if not phonenumbers.is_valid_number(parsed_num):
                    messagebox.showerror("Erreur", "Numéro invalide")
                    return
            except:
                messagebox.showerror("Erreur", "Format incorrect. Exemple: +33612345678")
                return
            
            # Géolocalisation
            location = geocoder.description_for_number(parsed_num, "fr")
            operator = carrier.name_for_number(parsed_num, "fr")
            
            # Géocodage
            try:
                ocg = OpenCageGeocode(self.API_KEY)
                results = ocg.geocode(location)
                
                if not results:
                    messagebox.showinfo("Info", "Localisation approximative seulement")
                    return
                
                best = results[0]
                lat, lng = best['geometry']['lat'], best['geometry']['lng']
                
                # Affichage carte
                if self.map_widget:
                    self.map_widget.set_position(lat, lng)
                    self.map_widget.set_marker(lat, lng, text="Position approximative")
                    self.map_widget.set_zoom(15)
                
                # Affichage résultats
                self.show_results(parsed_num, location, operator, lat, lng, best)
                
            except Exception as e:
                messagebox.showerror("Erreur API", f"Problème avec le service:\n{str(e)}")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue:\n{str(e)}")
    
    def show_results(self, parsed_num, location, operator, lat, lng, result):
        """Affiche les résultats formatés"""
        address = result.get('components', {})
        
        lines = [
            "=== INFORMATIONS ===",
            f"Numéro: {phonenumbers.format_number(parsed_num, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}",
            f"Opérateur: {operator or 'Inconnu'}",
            f"Localisation: {location}",
            "",
            "=== COORDONNÉES ===",
            f"Latitude: {lat:.6f}",
            f"Longitude: {lng:.6f}",
            "",
            "=== ADRESSE ===",
            f"Rue: {address.get('road', 'Non disponible')}",
            f"Ville: {address.get('city', 'Non disponible')}",
            f"Code postal: {address.get('postcode', 'Non disponible')}"
        ]
        
        self.result_text.insert(tk.END, "\n".join(lines))

if __name__ == "__main__":
    root = tk.Tk()
    app = PhoneTracker(root)
    root.mainloop()