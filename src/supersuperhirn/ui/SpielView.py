import tkinter as tk
from tkinter import font

class SpielbrettFenster(tk.Toplevel):
    """
    Simple placeholder for the game board window.
    """

    def __init__(self, einstellungen, parent, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Spielbrett")
        self.geometry("650x700")
        self.resizable(False, False)
        self.configure(bg="#f6f2ea")
        self.parent = parent  # EinstellungenFenster to show again on "Zurück"
        self.einstellungen = einstellungen

        # Fonts
        self.titel_font = font.Font(family="Arial", size=26, weight="bold")
        self.button_font = font.Font(family="Arial", size=14, weight="bold")

        # Title
        tk.Label(self, text="SUPERHIRN - SPIELBRETT", font=self.titel_font, bg="#f6f2ea", fg="#0e3959").pack(pady=50)

        # Placeholder info
        text = f"Fenster Spielbrett geöffnet.\nAktuelle Einstellungen:\n{einstellungen}"
        tk.Label(self, text=text, font=("Arial", 12), bg="#f6f2ea", fg="#191919").pack(pady=10)

        # Buttons frame at the bottom
        button_frame = tk.Frame(self, bg="#f6f2ea")
        button_frame.pack(side="bottom", pady=40, fill="x")

        # "Schliessen" button to quit all
        btn_schliessen = tk.Button(button_frame, text="Schliessen", font=self.button_font,
                                   bg="#ffffff", fg="#191919", activebackground="#e5e1db",
                                   width=13, command=self.schliessen)
        btn_schliessen.pack(side="left", padx=30)

        # "Zurück" button to return to Einstellungen
        btn_zurueck = tk.Button(button_frame, text="Zurück", font=self.button_font,
                                bg="#ffffff", fg="#191919", activebackground="#e5e1db",
                                width=13, command=self.zurueck)
        btn_zurueck.pack(side="right", padx=30)

    def schliessen(self):
        """
        Close both windows and exit.
        """
        self.destroy()
        if self.parent:
            self.parent.destroy()

    def zurueck(self):
        """
        Close this window and show Einstellungen again.
        """
        self.destroy()
        if self.parent:
            self.parent.deiconify()
