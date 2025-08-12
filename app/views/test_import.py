# test_import.py à la racine
try:
    from app.views.app_ui import PhoneTrackerUI
    print("✓ Import réussi !")
except ImportError as e:
    print(f"✗ Erreur : {e}")