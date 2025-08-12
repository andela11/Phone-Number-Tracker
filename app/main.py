# Point d'entrée principal de l'application Phone Number Tracker Pro

from app.controllers.tracker_ctrl import PhoneTrackerApp
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = PhoneTrackerApp(root)
    root.mainloop()