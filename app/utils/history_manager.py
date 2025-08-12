from tkinter import ttk
from app.models.database import Database

class HistoryManager:
    def __init__(self, parent):
        self.db = Database()
        self.parent = parent
        self._setup_ui()  # Changé de _setup_history_tab à _setup_ui

    def _setup_ui(self):
        """Configure l'interface de l'historique"""
        # Treeview
        columns = ("ID", "Numéro", "Pays", "Opérateur", "Date")
        self.tree = ttk.Treeview(self.parent, columns=columns, show="headings")
        
        # Configuration des colonnes
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        # Scrollbar
        scrollbar = ttk.Scrollbar(self.parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Placement
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.refresh_history()

    def refresh_history(self, limit=20):
        """Actualise l'historique"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for record in self.db.get_history(limit):
            self.tree.insert("", "end", values=(
                record[0], record[1], record[2], 
                record[3], record[7]
            ))