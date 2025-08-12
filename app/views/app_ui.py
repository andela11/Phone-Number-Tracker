import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
import os
from app.utils.history_manager import HistoryManager

class PhoneTrackerUI:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'interface principale avec onglets"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Onglet Recherche
        self.search_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.search_tab, text="Recherche")
        self._setup_search_ui()
        
        # Onglet Historique
        self.history_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.history_tab, text="Historique")
        self._setup_history_ui()

    def _setup_search_ui(self):
        """Interface de recherche principale"""
        main_frame = ttk.Frame(self.search_tab, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Champ de saisie
        ttk.Label(main_frame, text="Numéro (ex: +33612345678):",font=('Arial', 12)).pack(pady=5)
        
        self.number_entry = ttk.Entry(main_frame, width=25, font=('Arial', 12))
        self.number_entry.pack(pady=10)
        
        # Boutons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Localiser",command=self._on_track).pack(side=tk.LEFT, padx=5)  # Changé en _on_track
        ttk.Button(btn_frame, text="Ouvrir Carte",command=self._on_open_map).pack(side=tk.LEFT, padx=5)  # Changé en _on_open_map
        
        # Zone de résultats
        self.result_text = tk.Text(main_frame, height=15, width=60,font=('Consolas', 10), wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(main_frame, command=self.result_text.yview)
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.pack(fill=tk.BOTH, expand=True)

    def _setup_history_ui(self):
        """Configure l'onglet historique"""
        container = ttk.Frame(self.history_tab)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.history_manager = HistoryManager(container)
        
        # Boutons
        btn_frame = ttk.Frame(self.history_tab)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="Actualiser",command=self._refresh_history).pack(side=tk.LEFT)  # Changé en _refresh_history
        ttk.Button(btn_frame, text="Exporter CSV",command=self._export_history).pack(side=tk.LEFT, padx=5)  # Changé en _export_history

    def _on_track(self):
        """Gère l'action de recherche"""
        number = self.number_entry.get()
        self.controller.track_number(number)
        self._refresh_history()

    def _on_open_map(self):
        """Ouvre la carte générée"""
        map_path = self.controller.get_map_path()
        if map_path and os.path.exists(map_path):
            webbrowser.open(f"file://{map_path}")
        else:
            messagebox.showwarning("Attention", "Générez d'abord une localisation")

    def _refresh_history(self):
        """Actualise l'affichage de l'historique"""
        if hasattr(self, 'history_manager'):
            self.history_manager.refresh_history()

    def _export_history(self):
        """Exporte l'historique en CSV"""
        messagebox.showinfo("Export", "Fonctionnalité d'export à implémenter")

    def display_results(self, data):
        """Affiche les résultats formatés"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, data)