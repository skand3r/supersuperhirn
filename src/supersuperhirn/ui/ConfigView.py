import tkinter as tk
from tkinter import font

class EinstellungenFenster(tk.Toplevel):
    """
    Einstellungen window faithfully reproducing the mockup and your requirements.
    """

    def __init__(self, callback_starten, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Einstellungen")
        self.geometry("400x650")
        self.resizable(False, False)
        self.configure(bg="#f6f2ea")  # beige background

        # Fonts for titles, labels, and buttons
        self.titel_font = font.Font(family="Arial", size=28, weight="bold")
        self.label_font = font.Font(family="Arial", size=14, weight="bold")
        self.button_font = font.Font(family="Arial", size=16, weight="bold")
        self.radio_font = font.Font(family="Arial", size=15)

        # Variables for language, role, and delay
        self.sprache = tk.StringVar(value="English")
        self.rolle = tk.StringVar(value="Als Rater spielen")
        self.verzoegerung = tk.IntVar(value=0)
        # New variables for Remote Rater
        self.ip_address = tk.StringVar(value="127.0.0.1")
        self.port = tk.StringVar(value="5000")
        self.gamerid = tk.StringVar(value="SuperHirnRemotePlayer")

        self.callback_starten = callback_starten

        self.setup_ui()
        # Trace changes to the role variable to update UI
        self.rolle.trace_add("write", self._update_role_ui)
        self._update_role_ui() # Initial UI update based on default role

    def setup_ui(self):
        """
        Create all widgets according to the latest requirements and mockup.
        """
        # Title, centered and bold
        tk.Label(self, text="EINSTELLUNGEN", font=self.titel_font,
                 bg="#f6f2ea", fg="#111111").place(x=0, y=40, width=400)

        # Language selection
        tk.Label(self, text="Sprache", font=self.label_font, bg="#f6f2ea", fg="#111111", anchor="w").place(x=40, y=120)
        self.frame_lang = tk.Frame(self, bg="#e5e1db")
        self.frame_lang.place(x=40, y=150, width=320, height=50)
        self.btn_engl = tk.Button(self.frame_lang, text="English", font=self.button_font, width=9, bd=0,
                                  bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                  command=lambda: self.set_language("English"))
        self.btn_engl.place(x=0, y=0, width=160, height=50)
        self.btn_deu = tk.Button(self.frame_lang, text="Deutsch", font=self.button_font, width=9, bd=0,
                                 bg="#e5e1db", fg="#888", activebackground="#e5e1db",
                                 command=lambda: self.set_language("Deutsch"))
        self.btn_deu.place(x=160, y=0, width=160, height=50)
        self.set_language(self.sprache.get())  # Ensure initial button colors

        # Role selection (three modes)
        tk.Label(self, text="Rolle", font=self.label_font, bg="#f6f2ea", fg="#111111", anchor="w").place(x=40, y=225)
        self.rolle_frame = tk.Frame(self, bg="#f6f2ea")
        self.rolle_frame.place(x=40, y=260)
        tk.Radiobutton(self.rolle_frame, text="Als Rater spielen", variable=self.rolle,
                       value="Als Rater spielen", font=self.radio_font, bg="#f6f2ea", anchor="w",
                       fg="#111111", selectcolor="#f6f2ea", activebackground="#e5e1db", pady=6).pack(anchor="w", pady=2)
        tk.Radiobutton(self.rolle_frame, text="Als Codierer spielen", variable=self.rolle,
                       value="Als Codierer spielen", font=self.radio_font, bg="#f6f2ea", anchor="w",
                       fg="#111111", selectcolor="#f6f2ea", activebackground="#e5e1db", pady=6).pack(anchor="w", pady=2)
        tk.Radiobutton(self.rolle_frame, text="KI vs KI ansehen", variable=self.rolle,
                       value="KI vs KI ansehen", font=self.radio_font, bg="#f6f2ea", anchor="w",
                       fg="#111111", selectcolor="#f6f2ea", activebackground="#e5e1db", pady=6).pack(anchor="w", pady=2)
        # New Remote Rater option
        tk.Radiobutton(self.rolle_frame, text="Als Online Rater spielen", variable=self.rolle,
                       value="Als Online Rater spielen", font=self.radio_font, bg="#f6f2ea", anchor="w",
                       fg="#111111", selectcolor="#f6f2ea", activebackground="#e5e1db", pady=6).pack(anchor="w", pady=2)


        # Remote Rater Input Fields (initially hidden)
        self.remote_rater_frame = tk.Frame(self, bg="#f6f2ea")

        # Player ID input group
        gamerid_group_frame = tk.Frame(self.remote_rater_frame, bg="#f6f2ea")
        gamerid_group_frame.pack(anchor="w", pady=2) # This will be on its own line
        tk.Label(gamerid_group_frame, text="Spieler-ID:", font=self.label_font, bg="#f6f2ea", fg="#111111").pack(side="left", padx=(0,5))
        tk.Entry(gamerid_group_frame, textvariable=self.gamerid, font=self.radio_font, width=20, bg="#ffffff", fg="#111111").pack(side="left")

        # IP and Port input group (now side-by-side)
        ip_port_group_frame = tk.Frame(self.remote_rater_frame, bg="#f6f2ea")
        ip_port_group_frame.pack(anchor="w", pady=2) # This will be on its own line below Player ID

        # IP input
        tk.Label(ip_port_group_frame, text="IP:", font=self.label_font, bg="#f6f2ea", fg="#111111").pack(side="left", padx=(0,5))
        tk.Entry(ip_port_group_frame, textvariable=self.ip_address, font=self.radio_font, width=15, bg="#ffffff", fg="#111111").pack(side="left", padx=(0,10))

        # Port input
        tk.Label(ip_port_group_frame, text="Port:", font=self.label_font, bg="#f6f2ea", fg="#111111").pack(side="left", padx=(0,5))
        tk.Entry(ip_port_group_frame, textvariable=self.port, font=self.radio_font, width=7, bg="#ffffff", fg="#111111").pack(side="left")


        # Delay (Verzögerung) - slider with gray line and black knob
        tk.Label(self, text="Verzögerung", font=self.label_font, bg="#f6f2ea", fg="#111111", anchor="w").place(x=40, y=510)
        # Custom slider style: gray line, black knob
        self.canvas_slider = tk.Canvas(self, width=320, height=35, bg="#f6f2ea", highlightthickness=0)
        self.canvas_slider.place(x=40, y=415)
        self.slider_min = 0
        self.slider_max = 10
        self.slider_length = 260
        self.slider_x0 = 30  # Padding left on the canvas

        # Draw static slider line (gray)
        self.canvas_slider.create_line(self.slider_x0, 18, self.slider_x0 + self.slider_length, 18, width=6, fill="#ccc")
        # Draw the initial knob (black circle)
        self.knob = self.canvas_slider.create_oval(0, 8, 20, 28, fill="#111", outline="#111")
        # Label for showing the current delay value
        self.delay_label = tk.Label(self, text=str(self.verzoegerung.get()), font=self.radio_font,
                                    bg="#f6f2ea", fg="#111111")
        self.delay_label.place(x=320, y=417)

        # Bind mouse events for slider
        self.canvas_slider.bind("<Button-1>", self.move_knob)
        self.canvas_slider.bind("<B1-Motion>", self.move_knob)

        # Place the knob at the start
        self.update_knob_position()

        # STARTEN button, black with white text
        self.starten_button = tk.Button(self, text="STARTEN", font=self.button_font,
                                        bg="#111111", fg="#000000", activebackground="#222",
                                        command=self.on_starten, bd=0, relief="flat")
        self.starten_button.place(x=50, y=510, width=300, height=55)

    def _update_role_ui(self, *args):
        """Show/hide IP/Port inputs based on selected role."""
        if self.rolle.get() == "Als Online Rater spielen":
            self.remote_rater_frame.place(x=40, y=430) # Position below "Verzögerung" label, then move other elements
            self.canvas_slider.place(x=40, y=550) # Original position
            self.delay_label.place(x=320, y=552) # Original position
            self.starten_button.place(x=50, y=610, width=300, height=55) # Original position
            self.geometry("400x700") # Adjust window size for new fields
        else:
            self.remote_rater_frame.place_forget()
            self.canvas_slider.place(x=40, y=550) # Original position
            self.delay_label.place(x=320, y=552) # Original position
            self.starten_button.place(x=50, y=610, width=300, height=55) # Original position
            self.geometry("400x700") # Original window size


    def set_language(self, lang):
        """
        Set the selected language and update button backgrounds accordingly.
        """
        self.sprache.set(lang)
        if lang == "English":
            self.btn_engl.configure(bg="#ffffff", fg="#111111")
            self.btn_deu.configure(bg="#e5e1db", fg="#888")
        else:
            self.btn_engl.configure(bg="#e5e1db", fg="#888")
            self.btn_deu.configure(bg="#ffffff", fg="#111111")

    def move_knob(self, event):
        """
        Move the knob on the custom slider and update the value.
        """
        # Restrict knob movement within slider line
        x = min(max(event.x, self.slider_x0), self.slider_x0 + self.slider_length)
        # Move the knob
        self.canvas_slider.coords(self.knob, x-10, 8, x+10, 28)
        # Calculate and set the delay value based on knob position
        relative_pos = (x - self.slider_x0) / self.slider_length
        delay_value = int(round(self.slider_min + (self.slider_max - self.slider_min) * relative_pos))
        self.verzoegerung.set(delay_value)
        self.delay_label.configure(text=str(delay_value))

    def update_knob_position(self):
        """
        Update knob position according to the current delay value.
        """
        # Calculate x position
        rel = (self.verzoegerung.get() - self.slider_min) / (self.slider_max - self.slider_min)
        x = int(self.slider_x0 + rel * self.slider_length)
        self.canvas_slider.coords(self.knob, x-10, 8, x+10, 28)
        self.delay_label.configure(text=str(self.verzoegerung.get()))

    def on_starten(self):
        """
        Print the current settings to the terminal and open Spielbrett window.
        """
        einstellungen = {
            "Sprache": self.sprache.get(),
            "Rolle": self.rolle.get(),
            "Verzoegerung": self.verzoegerung.get()
        }
        if self.rolle.get() == "Als Online Rater spielen":
            einstellungen["IpAddress"] = self.ip_address.get()
            einstellungen["Port"] = self.port.get()
            einstellungen["GamerID"] = self.gamerid.get()

        print("Gewählte Einstellungen:", einstellungen)
        self.withdraw()
        self.callback_starten(einstellungen, self)