# test_einstellungen_gui.py

import tkinter as tk
from src.supersuperhirn.ui.ConfigView import EinstellungenFenster
from src.supersuperhirn.ui.SpielView import SpielbrettFenster

if __name__ == "__main__":
    def open_spielbrett(einstellungen, einstellungen_fenster):
        """
        Called when 'STARTEN' is clicked.
        """
        spielbrett = SpielbrettFenster(einstellungen, parent=einstellungen_fenster)

    root = tk.Tk()
    root.withdraw()  # Hide the empty root window
    einstellungen_fenster = EinstellungenFenster(callback_starten=open_spielbrett)
    einstellungen_fenster.mainloop()
