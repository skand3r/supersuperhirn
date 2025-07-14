# supersuperhirn/src/supersuperhirn/ui/SpielView.py
import tkinter as tk
from tkinter import font, messagebox
from typing import List
import requests # Import for network error handling

from supersuperhirn.models.Ergebnis import Ergebnis
from supersuperhirn.models.Farbe import Farbe
from supersuperhirn.models.Kodierer import Kodierer
from supersuperhirn.models.Rater import Rater
from supersuperhirn.strategy.KiKodiererStrategie import KiKodiererStrategie
from supersuperhirn.strategy.KiRaterStrategie import KiRaterStrategie
from supersuperhirn.strategy.MenschKodiererStrategie import MenschKodiererStrategie
from supersuperhirn.strategy.MenschRaterStrategie import MenschRaterStrategie
from supersuperhirn.network.HTTPClient import HTTPClient # New import
from supersuperhirn.network.RemoteRater import RemoteRater # New import
from supersuperhirn.network.Move import Move # New import for parsing feedback


class SpielbrettFenster(tk.Toplevel):
    """
    Game board window for Superhirn, now with visual color representation.
    """

    # Map Farbe enum members to their hexadecimal color codes
    COLOR_MAP = {
        Farbe.ROT: "#FF0000",
        Farbe.GRUEN: "#008000",
        Farbe.GELB: "#FFFF00",
        Farbe.BLAU: "#0000FF",
        Farbe.ORANGE: "#FFA500",
        Farbe.BRAUN: "#994C00",
        Farbe.WEISS: "#FFFFFF",
        Farbe.SCHWARZ: "#000000"
    }

    CODE_MAP = {
        Farbe.ROT: "1",
        Farbe.BLAU: "2",
        Farbe.GRUEN: "3",
        Farbe.ORANGE: "4",
        Farbe.GELB: "5",
        Farbe.BRAUN: "6",
        Farbe.SCHWARZ: "7",
        Farbe.WEISS: "8",
    }

    # Translations
    TEXT = {
        "Deutsch": {
            "window_title": "Spielbrett",
            "header": "SUPER SUPERHIRN - SPIELBRETT",
            "legend": "Legende: ",
            "guess": "Rate!",
            "set_code": "Code festlegen",
            "submit_feedback": "Feedback abgeben",
            "close": "Schliessen",
            "back": "Zurück",
            "black": "Schwarz:",
            "white": "Weiss:",
            "won": "Gewonnen!",
            "game_over": "Keine Versuche mehr. Game Over!"
        },
        "English": {
            "window_title": "Game Board",
            "header": "SUPER SUPERBRAIN - GAME BOARD",
            "legend": "Legend: ",
            "guess": "Guess!",
            "set_code": "Set Code",
            "submit_feedback": "Submit Feedback",
            "close": "Close",
            "back": "Back",
            "black": "Black:",
            "white": "White:",
            "won": "You won!",
            "game_over": "No more attempts. Game Over!"
        }
    }

    # Translations for the color enums
    COLOR_NAMES = {
        "Deutsch": {
            Farbe.ROT: "Rot",
            Farbe.BLAU: "Blau",
            Farbe.GRUEN: "Grün",
            Farbe.ORANGE: "Orange",
            Farbe.GELB: "Gelb",
            Farbe.BRAUN: "Braun",
            Farbe.SCHWARZ: "Schwarz",
            Farbe.WEISS: "Weiß",
        },
        "English": {
            Farbe.ROT: "Red",
            Farbe.BLAU: "Blue",
            Farbe.GRUEN: "Green",
            Farbe.ORANGE: "Orange",
            Farbe.GELB: "Yellow",
            Farbe.BRAUN: "Brown",
            Farbe.SCHWARZ: "Black",
            Farbe.WEISS: "White",
        }
    }

    # Define peg dimensions and spacing for drawing on canvas
    GUESS_PEG_RADIUS = 15
    FEEDBACK_PEG_RADIUS = 7
    PEG_SPACING_X = 40
    ROW_SPACING_Y = 50
    COLUMNS = 2
    ROWS_PER_COLUMN = 5
    COLUMN_OFFSET_X = 450
    START_X_GUESS = 100
    START_X_FEEDBACK = START_X_GUESS + 5 * PEG_SPACING_X + 30 # Offset for feedback
    START_Y = 50
    ROW_HEIGHT = 40 # Height of each history row for text or other elements

    def __init__(self, einstellungen, parent, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # determine language
        lang = einstellungen.get("Sprache", "Deutsch")
        self.texts = self.TEXT[lang]
        self.color_names = self.COLOR_NAMES[lang]
        self.title(self.texts["window_title"])
        self.geometry("950x700")
        self.minsize(400,400) # Adjusted size for better layout
        self.resizable(False, False)
        self.configure(bg="#f6f2ea")
        self.parent = parent
        self.einstellungen = einstellungen

        # Game state
        self.versuche = 0
        self.MAX_VERSUCHE = 10
        self.history_guesses_feedback = []  # List of (guess, feedback) tuples
        self.current_ai_guess: List[Farbe] = [] # Stores the AI's guess for human Kodierer feedback

        # Remote Rater specific state
        self.current_game_id = 0
        self.remote_game_positions = 4 # Default, updated after start_game
        self.remote_game_colors = 6 # Default, updated after start_game
        self.http_client: HTTPClient = None
        self.remote_rater_client: RemoteRater = None

        # Determine roles based on settings
        self.selected_role = self.einstellungen["Rolle"]
        self.kodierer: Kodierer = None
        self.rater: Rater = None # Will not be used directly for RemoteRater
        self.secret_code_set = False  # For human kodierer

        # Fonts
        self.titel_font = font.Font(family="Arial", size=26, weight="bold")
        self.button_font = font.Font(family="Arial", size=14, weight="bold")
        self.game_text_font = font.Font(family="Courier New", size=12)

        self.setup_game_roles()
        self.setup_ui()

    def setup_game_roles(self):
        if self.selected_role == "Als Rater spielen":
            # Human Rater, AI Kodierer
            self.kodierer = Kodierer(KiKodiererStrategie())
            self.kodierer.code_festlegen() # AI Kodierer sets the code immediately
            self.secret_code_set = True
            self.rater = Rater(MenschRaterStrategie()) # Placeholder, GUI handles input
        elif self.selected_role == "Als Codierer spielen":
            # AI Rater, Human Kodierer
            self.kodierer = Kodierer(MenschKodiererStrategie())
            self.rater = Rater(KiRaterStrategie())
            self.secret_code_set = False  # Human kodierer must set code via GUI
        elif self.selected_role == "KI vs KI ansehen":
            # AI Rater, AI Kodierer
            self.kodierer = Kodierer(KiKodiererStrategie())
            self.rater = Rater(KiRaterStrategie())
            self.kodierer.code_festlegen()
            self.secret_code_set = True
            # Start KI vs KI simulation automatically after UI is ready
            self.after(500, self._run_ki_vs_ki_game)
        elif self.selected_role == "Als Online Rater spielen":
            # Human Rater, Remote Kodierer (via server)
            # The local kodierer is not strictly needed for gameplay logic here
            # but we might keep a dummy one or adapt. For now, we'll focus on the remote communication.
            self.http_client = HTTPClient(self.einstellungen["IpAddress"], self.einstellungen["Port"])
            # Gamer ID could be configurable too, but for now, hardcoded
            self.remote_rater_client = RemoteRater(self.http_client, self.einstellungen["GamerID"])
            self._start_remote_game() # Attempt to start game on remote server
            self.secret_code_set = True # Remote game means code is set on server

    def setup_ui(self):
        # Title
        tk.Label(self, text=self.texts["header"], font=self.titel_font, bg="#f6f2ea", fg="#0e3959").pack(pady=10)

        # Game Canvas for history (replacing tk.Text)
        # fixed-height canvas, only stretch horizontally
        CANVAS_HEIGHT = self.START_Y + self.ROWS_PER_COLUMN * self.ROW_SPACING_Y + 20
        # make room for two 5-row boards side by side
        canvas_width = self.COLUMN_OFFSET_X * self.COLUMNS
        self.game_canvas = tk.Canvas(
            self,
            width = canvas_width,
            height = CANVAS_HEIGHT,
            bg = "#cccccc",
            bd = 0,
            highlightthickness = 0
        )
         # fill only in X, no expand in Y
        self.game_canvas.pack(padx=10, pady=(5, 10), fill="both",expand=True)

        # show color coding (eg. ROT = 1, BLAU = 2 ...etc)
        legend = self.texts["legend"] + ", ".join(
            f"{self.color_names[c]}={n}" for c, n in self.CODE_MAP.items()
        )

        tk.Label(self, text=legend, font=self.game_text_font,
                 bg="#f6f2ea", fg="#191919").pack(pady=(0, 10))

        # Current Guess Input (for human Rater/Kodierer)
        self.input_frame = tk.Frame(self, bg="#f6f2ea")
        self.input_frame.pack(pady=10)

        # Dropdowns for color selection
        self.guess_color_vars = []
        self.color_options_enum = list(Farbe)
        self.color_options_names = [self.color_names[c]
                                    for c in self.color_options_enum]
        self.name_to_enum = {
            self.color_names[c]: c
            for c in self.color_options_enum
        }

        for i in range(5):
            var = tk.StringVar(self)
            # Set default value to a valid color (e.g., first in list)
            var.set(self.color_options_names[i % len(self.color_options_names)])
            dropdown = tk.OptionMenu(
                self.input_frame,
                var,
                *self.color_options_names,  # 1) localized options here
                command=lambda val, v=var:  # 3) custom handler signature
                self._update_dropdown_color(v, val)
            )
            dropdown.config(width=8, font=self.button_font, fg="#191919", activebackground="#e5e1db", activeforeground="#191919")
            # Set initial background color
            dropdown.config(bg=self.COLOR_MAP[self.name_to_enum[var.get()]])
            dropdown.pack(side="left", padx=2)
            self.guess_color_vars.append(var)
            # Store reference to dropdown widget for later color updates
            var._dropdown_widget = dropdown

        # Action Buttons
        self.action_button_frame = tk.Frame(self, bg="#f6f2ea")
        self.action_button_frame.pack(pady=10)

        if self.selected_role == "Als Rater spielen":
            self.guess_button = tk.Button(self.action_button_frame, text=self.texts["guess"], font=self.button_font,
                                          bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                          command=self._handle_human_rater_guess, bd=0, relief="flat")
            self.guess_button.pack(side="left", padx=10)
        elif self.selected_role == "Als Codierer spielen":
            self.set_code_button = tk.Button(self.action_button_frame, text=self.texts["set_code"], font=self.button_font,
                                             bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                             command=self._handle_human_kodierer_set_code, bd=0, relief="flat")
            self.set_code_button.pack(side="left", padx=10)
            # Removed the "Bewerten (manuell)" button
        elif self.selected_role == "KI vs KI ansehen":
            # No interactive buttons for this mode, game runs automatically
            pass
        elif self.selected_role == "Als Online Rater spielen":
            self.guess_button = tk.Button(self.action_button_frame, text=self.texts["guess"], font=self.button_font,
                                          bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                          command=self._handle_remote_rater_guess, bd=0, relief="flat")
            self.guess_button.pack(side="left", padx=10)
            # Hide feedback input for remote rater as feedback comes from server
            self.feedback_frame = tk.LabelFrame(self, text="Feedback", font=self.button_font, bg="#f6f2ea", fg="#191919", padx=10, pady=10)
            # Do not pack, as it's not needed for remote rater

        # Feedback Input Frame (for human Kodierer) - initially hidden for AI/Remote
        if self.selected_role != "Als Online Rater spielen":
            self.feedback_frame = tk.LabelFrame(self, text="Feedback", font=self.button_font, bg="#f6f2ea", fg="#191919", padx=10, pady=10)
            # self.feedback_frame.pack(pady=10) # Packed when needed

            tk.Label(self.feedback_frame, text=self.texts["black"], font=self.button_font, bg="#f6f2ea", fg="#191919").pack(side="left", padx=5)
            self.black_pins_var = tk.StringVar(self.feedback_frame, value="0")
            self.black_input = tk.Spinbox(self.feedback_frame, from_=0, to=5, textvariable=self.black_pins_var, width=5, font=self.button_font, bg="#ffffff", fg="#191919")
            self.black_input.pack(side="left", padx=5)

            tk.Label(self.feedback_frame, text=self.texts["white"], font=self.button_font, bg="#f6f2ea", fg="#191919").pack(side="left", padx=5)
            self.white_pins_var = tk.StringVar(self.feedback_frame, value="0")
            self.white_input = tk.Spinbox(self.feedback_frame, from_=0, to=5, textvariable=self.white_pins_var, width=5, font=self.button_font, bg="#ffffff", fg="#191919")
            self.white_input.pack(side="left", padx=5)

            self.submit_feedback_button = tk.Button(self.feedback_frame, text=self.texts["submit_feedback"], font=self.button_font,
                                                    bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                                    command=self._submit_feedback, bd=0, relief="flat")
            self.submit_feedback_button.pack(side="left", padx=10)


        # Navigation Buttons at the bottom
        button_frame = tk.Frame(self, bg="#f6f2ea")
        button_frame.pack(side="bottom", pady=10, fill="x")

        btn_schliessen = tk.Button(button_frame, text=self.texts["close"], font=self.button_font,
                                   bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                   width=13, command=self.schliessen)
        btn_schliessen.pack(side="left", padx=30)

        btn_zurueck = tk.Button(button_frame, text=self.texts["back"], font=self.button_font,
                                bg="#ffffff", fg="#111", activebackground="#e5e1db",
                                width=13, command=self.zurueck)
        btn_zurueck.pack(side="right", padx=30)

        self._draw_game_state() # Initial draw

    def _update_dropdown_color(self, var, selected_value):
        """
            var: the StringVar whose dropdown changed
            selected_value: the localized color name (e.g. "Red" or "Blau")
            """
        color_enum = self.name_to_enum[selected_value]
        # update that dropdown’s background
        dropdown = var._dropdown_widget
        dropdown.config(bg=self.COLOR_MAP[color_enum])

    def _on_dropdown_change(self, *args):
        # This method is called when any guess_color_var changes
        for i, var in enumerate(self.guess_color_vars):
            try:
                selected_color = self.name_to_enum[var.get()]
                self.guess_color_vars[i]._dropdown_widget.config(bg=self.COLOR_MAP[selected_color])
            except KeyError:
                self.guess_color_vars[i]._dropdown_widget.config(bg="#FFFFFF") # Default white

    def _draw_game_state(self):
        self.game_canvas.delete("all")
        total = self.MAX_VERSUCHE
        per_col = self.ROWS_PER_COLUMN

        # --- draw rows (filled or empty) ---
        for idx in range(total):
            # Which column (0 or 1) and which row within that column (0..4)?
            col = idx // per_col
            row = idx % per_col

            # compute base positions
            xg_base = self.START_X_GUESS + col * self.COLUMN_OFFSET_X
            xf_base = self.START_X_FEEDBACK + col * self.COLUMN_OFFSET_X
            y = self.START_Y + row * self.ROW_SPACING_Y

            # attempt number
            self.game_canvas.create_text(
                xg_base - 50, y,
                text=str(idx + 1),
                font=self.button_font, fill="#191919"
            )

            if idx < len(self.history_guesses_feedback):
                guess, feedback = self.history_guesses_feedback[idx]
                # draw the guess pegs
                for j, color_enum in enumerate(guess):
                    x = xg_base + j * self.PEG_SPACING_X
                    self.game_canvas.create_oval(
                        x - self.GUESS_PEG_RADIUS, y - self.GUESS_PEG_RADIUS,
                        x + self.GUESS_PEG_RADIUS, y + self.GUESS_PEG_RADIUS,
                        fill=self.COLOR_MAP.get(color_enum, "#CCCCCC"),
                        outline="black"
                    )
                    # draw the number at the center of the peg
                    self._create_outlined_text(
                        x, y,
                        text=self.CODE_MAP[color_enum],
                        font=self.game_text_font
                    )

                # draw feedback pegs if present
                if feedback:
                    # black pegs
                    for k in range(feedback.schwarz):
                        xb = xf_base + k * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                        yb = y + (self.GUESS_PEG_RADIUS - self.FEEDBACK_PEG_RADIUS)
                        self.game_canvas.create_oval(
                            xb - self.FEEDBACK_PEG_RADIUS, yb - self.FEEDBACK_PEG_RADIUS,
                            xb + self.FEEDBACK_PEG_RADIUS, yb + self.FEEDBACK_PEG_RADIUS,
                            fill=self.COLOR_MAP[Farbe.SCHWARZ], outline="black"
                        )
                    # white pegs
                    for k in range(feedback.weiss):
                        xw = xf_base + (feedback.schwarz + k) * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                        yw = y + (self.GUESS_PEG_RADIUS - self.FEEDBACK_PEG_RADIUS)
                        self.game_canvas.create_oval(
                            xw - self.FEEDBACK_PEG_RADIUS, yw - self.FEEDBACK_PEG_RADIUS,
                            xw + self.FEEDBACK_PEG_RADIUS, yw + self.FEEDBACK_PEG_RADIUS,
                            fill=self.COLOR_MAP[Farbe.WEISS], outline="black"
                        )
            else:
                # draw empty guess pegs
                for j in range(5):
                    x = xg_base + j * self.PEG_SPACING_X
                    self.game_canvas.create_oval(
                        x - self.GUESS_PEG_RADIUS, y - self.GUESS_PEG_RADIUS,
                        x + self.GUESS_PEG_RADIUS, y + self.GUESS_PEG_RADIUS,
                        fill="#aaaaaa", outline="black"
                    )
                # draw empty feedback slots
                for k in range(5):
                    x = xf_base + k * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                    yb = y + (self.GUESS_PEG_RADIUS - self.FEEDBACK_PEG_RADIUS)
                    self.game_canvas.create_oval(
                        x - self.FEEDBACK_PEG_RADIUS, yb - self.FEEDBACK_PEG_RADIUS,
                        x + self.FEEDBACK_PEG_RADIUS, yb + self.FEEDBACK_PEG_RADIUS,
                        fill="#dddddd", outline="black"
                    )

    def _handle_human_rater_guess(self):
        if self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", "Keine Versuche mehr. Game Over!")
            return

        current_guess_colors_str = [var.get() for var in self.guess_color_vars]
        try:
            current_guess_colors = [
                self.name_to_enum[color_name]
                for color_name in current_guess_colors_str
            ]


        except KeyError as e:
            messagebox.showerror("Fehler", f"Unbekannte Farbe ausgewählt: {e}. Bitte gültige Farben wählen.")
            return

        # AI Kodierer evaluates the human's guess
        feedback = self.kodierer.code_bewerten(current_guess_colors)
        self.history_guesses_feedback.append((current_guess_colors, feedback))
        self.versuche += 1
        self._draw_game_state() # Update the canvas with new state

        if feedback.schwarz == 5:
            messagebox.showinfo("Gewonnen!", f"Der Rater hat den Code in {self.versuche} Versuchen geknackt!")
            self.guess_button.config(state="disabled")
            for var in self.guess_color_vars:
                var._dropdown_widget.config(state="disabled") # Disable dropdown buttons
        elif self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", f"Keine Versuche mehr. Game Over!\nDer Code war: {[f.name for f in self.kodierer.code]}")
            self.guess_button.config(state="disabled")
            for var in self.guess_color_vars:
                var._dropdown_widget.config(state="disabled") # Disable dropdown buttons


    def _handle_human_kodierer_set_code(self):
        code_colors_str = [var.get() for var in self.guess_color_vars]
        try:
            code_colors = [
                self.name_to_enum[color_name]
                for color_name in code_colors_str
            ]
        except KeyError as e:
            messagebox.showerror("Fehler", f"Unbekannte Farbe ausgewählt: {e}. Bitte gültige Farben wählen.")
            return

        self.kodierer.code = code_colors  # Directly set the human kodierer's code
        self.secret_code_set = True
        self.set_code_button.config(state="disabled")

        # Start AI guessing process for the first guess
        self.after(int(self.einstellungen["Verzoegerung"] * 1000), self._run_ai_rater_guess)

    def _show_feedback_input(self):
        # Disable main action buttons
        if self.selected_role == "Als Codierer spielen":
            self.set_code_button.config(state="disabled")
            # self.evaluate_button.config(state="disabled") # No evaluate_button
            for var in self.guess_color_vars:
                var._dropdown_widget.config(state="disabled")

        # Display AI's guess for human to evaluate
        guess_names = [f.name for f in self.current_ai_guess]

        # Show feedback input widgets
        self.feedback_frame.pack(pady=10) # Make frame visible
        # Reset spinbox values
        self.black_pins_var.set(0)
        self.white_pins_var.set(0)

    def _submit_feedback(self):
        try:
            schwarz = int(self.black_pins_var.get())
            weiss = int(self.white_pins_var.get())

            # Validation
            if not (0 <= schwarz <= 5 and 0 <= weiss <= 5 and (schwarz + weiss) <= 5):
                messagebox.showerror("Fehler", "Ungültige Anzahl von Pins. Schwarz und Weiß müssen zwischen 0 und 5 sein, und ihre Summe darf 5 nicht überschreiten.")
                return

            feedback = Ergebnis(schwarz, weiss)

            # Update the last entry in history_guesses_feedback with the actual feedback
            # Check if history is not empty and the last entry is the one we want to update (i.e., its feedback is None)
            if self.history_guesses_feedback and self.history_guesses_feedback[-1][1] is None:
                self.history_guesses_feedback[-1] = (self.current_ai_guess, feedback)
            else:
                # Fallback, though shouldn't happen with correct flow
                self.history_guesses_feedback.append((self.current_ai_guess, feedback))

            self._draw_game_state() # Update canvas to draw feedback pins

            # Hide feedback input widgets
            self.feedback_frame.pack_forget()

            # Re-enable main action buttons if game not over
            if self.versuche < self.MAX_VERSUCHE and feedback.schwarz != 5:
                if self.selected_role == "Als Codierer spielen":
                    # No evaluate_button to re-enable, relies on auto-trigger
                    pass
            else:
                # Game over
                if feedback.schwarz == 5:
                    messagebox.showinfo("Gewonnen!", f"Die KI hat deinen Code in {self.versuche} Versuchen geknackt!")
                else:
                    messagebox.showinfo("Game Over", f"Die KI konnte deinen Code nicht in {self.MAX_VERSUCHE} Versuchen knacken.\nDein Code war: {[f.name for f in self.kodierer.code]}")

                # Disable all relevant buttons after game over
                self.set_code_button.config(state="disabled")
                # No evaluate_button to disable
                for var in self.guess_color_vars:
                    var._dropdown_widget.config(state="disabled")


            # Continue AI guessing if game not over and AI didn't win
            if self.versuche < self.MAX_VERSUCHE and feedback.schwarz != 5:
                self.after(int(self.einstellungen["Verzoegerung"] * 1000), self._run_ai_rater_guess) # Trigger next AI guess


        except ValueError:
            messagebox.showerror("Fehler", "Bitte geben Sie gültige Zahlen für die Pins ein.")


    def _run_ai_rater_guess(self):
        if not self.secret_code_set:
            messagebox.showerror("Fehler", "Bitte legen Sie zuerst den geheimen Code fest.")
            # No evaluate_button to disable
            return

        if self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", "KI Rater: Keine Versuche mehr. Game Over!")
            # No evaluate_button to disable
            return

        # AI Rater makes a guess
        last_feedback = self.history_guesses_feedback[-1][1] if self.history_guesses_feedback and self.history_guesses_feedback[-1][1] is not None else None
        ai_guess = self.rater.strategie.code_raten(last_feedback)
        self.current_ai_guess = ai_guess # Store the guess

        if self.selected_role == "Als Codierer spielen":
            # Add the guess to history with temporary/empty feedback (None for now)
            self.history_guesses_feedback.append((ai_guess, None))
            self.versuche += 1 # Increment attempts now for display
            self._draw_game_state() # Draw the guess (feedback pins will be empty)

            # Human Kodierer needs to provide feedback via GUI
            self._show_feedback_input()
        else: # KI vs KI or Human Rater/AI Kodierer (where AI is Kodierer)
            # KI Kodierer evaluates the guess
            feedback = self.kodierer.code_bewerten(ai_guess)
            self.history_guesses_feedback.append((ai_guess, feedback))
            self.versuche += 1
            self._draw_game_state() # Update the canvas with new state

            if feedback.schwarz == 5:
                messagebox.showinfo("KI gewonnen!", f"Die KI hat den Code in {self.versuche} Versuchen geknackt!")
                # No evaluate_button to disable
            elif self.versuche >= self.MAX_VERSUCHE:
                messagebox.showinfo("KI Game Over", "KI konnte den Code nicht knacken.")
                # No evaluate_button to disable
            else:
                self.after(int(self.einstellungen["Verzoegerung"] * 1000), self._run_ai_rater_guess)


    def _run_ki_vs_ki_game(self):
        # This will simulate the game automatically
        if self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", "KI vs KI: Keine Versuche mehr. Game Over!")
            return

        # KI Rater makes a guess
        last_feedback = self.history_guesses_feedback[-1][1] if self.history_guesses_feedback else None
        guess = self.rater.strategie.code_raten(last_feedback)

        # KI Kodierer evaluates the guess
        feedback = self.kodierer.code_bewerten(guess)
        self.history_guesses_feedback.append((guess, feedback))
        self.versuche += 1
        self._draw_game_state() # Update the canvas with new state

        if feedback.schwarz == 5:
            messagebox.showinfo("KI vs KI", f"KI hat den Code in {self.versuche} Versuchen geknackt!")
        elif self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("KI vs KI", "KI konnte den Code nicht knacken.")
        else:
            # Continue the game after a delay
            self.after(int(self.einstellungen["Verzoegerung"] * 1000), self._run_ki_vs_ki_game)


    def _start_remote_game(self):
        try:
            # Using hardcoded positions and colors for starting a new remote game as in remote_rater_prototype.py
            initial_positions = 4
            initial_colors = 6
            initial_game_move = self.remote_rater_client.start_game(
                positions=initial_positions, colors=initial_colors
            )

            if initial_game_move.gameid != 0:
                self.current_game_id = initial_game_move.gameid
                self.remote_game_positions = initial_game_move.positions
                self.remote_game_colors = initial_game_move.colors
                messagebox.showinfo("Remote Spiel gestartet", f"Spiel erfolgreich gestartet! Game ID: {self.current_game_id}")
            else:
                messagebox.showerror("Fehler", "Fehler: Spiel konnte nicht gestartet werden. Server gab keine gültige Game ID zurück.")
                self.guess_button.config(state="disabled") # Disable guess button on failure
        except requests.exceptions.ConnectionError as e:
            messagebox.showerror("Verbindungsfehler", f"Verbindungsfehler zum Server: {e}\nStellen Sie sicher, dass der Server läuft und erreichbar ist.")
            self.guess_button.config(state="disabled")
        except requests.exceptions.HTTPError as e:
            messagebox.showerror("HTTP-Fehler", f"HTTP-Fehler beim Kommunizieren mit dem Server: {e}\nStatus Code: {e.response.status_code}\nAntworttext: {e.response.text}")
            self.guess_button.config(state="disabled")
        except Exception as e:
            messagebox.showerror("Unerwarteter Fehler", f"Ein unerwarteter Fehler ist aufgetreten: {e}")
            self.guess_button.config(state="disabled")


    def _handle_remote_rater_guess(self):
        if self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", "Keine Versuche mehr. Game Over!")
            return

        if self.current_game_id == 0:
            messagebox.showerror("Fehler", "Kein Remote Spiel gestartet. Bitte starten Sie ein neues Spiel.")
            return

        current_guess_colors_str = [var.get() for var in self.guess_color_vars]
        try:
            # Convert enum names to their integer values as expected by the remote server (e.g., "1,2,3,4")
            guessed_values_int = [
                str(self.name_to_enum[color_name].value)
                for color_name in current_guess_colors_str
            ]
            guessed_value_string = ",".join(guessed_values_int)
            current_guess_colors_enum = [
                self.name_to_enum[color_name]
                for color_name in current_guess_colors_str
            ]# Store enums for local display

        except KeyError as e:
            messagebox.showerror("Fehler", f"Unbekannte Farbe ausgewählt: {e}. Bitte gültige Farben wählen.")
            return

        try:
            feedback_move = self.remote_rater_client.code_raten(
                gameid=self.current_game_id,
                positions=self.remote_game_positions,
                colors=self.remote_game_colors,
                value=guessed_value_string,
            )

            # Assuming feedback_move.value contains "black_pins,white_pins" (e.g., "2,1")
            feedback_parts = feedback_move.value.split(',')
            if len(feedback_parts) == 2:
                schwarz = int(feedback_parts[0])
                weiss = int(feedback_parts[1])
                feedback = Ergebnis(schwarz, weiss)
            else:
                # Handle unexpected feedback format, e.g., if server sends "Acknowledged: 1,2,3,4"
                # This part is crucial and depends on the actual server's response format.
                # If the server simply echoes or acknowledges, you'd need a way to get black/white pins.
                # For now, if it's not "schwarz,weiss", let's try to extract from a known "ACK: B,W" format, else assume 0,0
                if "ACK: " in feedback_move.value:
                    try:
                        ack_parts = feedback_move.value.split(": ")[1].split(",")
                        # This part might need further refinement based on actual server feedback.
                        # For now, let's assume if it's ACK, it's just echoing, not giving feedback.
                        # We need actual black/white pegs for the game logic.
                        # Based on test_remote_rater, feedback_value="7,8,,,8,7" which is not B,W.
                        # remote_rater_prototype prints the raw value.
                        # This indicates that the server's 'value' field in the response 'Move' object
                        # is expected to contain the actual feedback (black, white pins).
                        # Let's assume for this specific instruction, the server will reply with "black,white"
                        # For now, assume this parsing logic:
                        if feedback_parts[0].isdigit() and feedback_parts[1].isdigit():
                            schwarz = int(feedback_parts[0])
                            weiss = int(feedback_parts[1])
                            feedback = Ergebnis(schwarz, weiss)
                        else:
                            messagebox.showwarning("Fehler bei Feedback", f"Unerwartetes Feedback-Format vom Server: {feedback_move.value}. Standardfeedback (0,0) angenommen.")
                            feedback = Ergebnis(0,0) # Default to 0,0 for unexpected format
                    except Exception as parse_e:
                        messagebox.showwarning("Fehler bei Feedback", f"Fehler beim Parsen des Server-Feedbacks: {parse_e}. Rückmeldung: {feedback_move.value}. Standardfeedback (0,0) angenommen.")
                        feedback = Ergebnis(0,0)
                else:
                    messagebox.showwarning("Fehler bei Feedback", f"Unerwartetes Feedback-Format vom Server: {feedback_move.value}. Standardfeedback (0,0) angenommen.")
                    feedback = Ergebnis(0,0) # Default to 0,0 for unexpected format
            # Now, update history and game state
            self.history_guesses_feedback.append((current_guess_colors_enum, feedback))
            self.versuche += 1
            self._draw_game_state()

            if feedback.schwarz == self.remote_game_positions: # Check win condition based on actual positions
                messagebox.showinfo("Gewonnen!", f"Der Rater hat den Code in {self.versuche} Versuchen geknackt!")
                self.guess_button.config(state="disabled")
                for var in self.guess_color_vars:
                    var._dropdown_widget.config(state="disabled")
            elif self.versuche >= self.MAX_VERSUCHE:
                messagebox.showinfo("Game Over", "Keine Versuche mehr. Game Over!")
                self.guess_button.config(state="disabled")
                for var in self.guess_color_vars:
                    var._dropdown_widget.config(state="disabled")


        except requests.exceptions.ConnectionError as e:
            messagebox.showerror("Verbindungsfehler", f"Verbindungsfehler zum Server: {e}\nStellen Sie sicher, dass der Server läuft und erreichbar ist.")
            self.guess_button.config(state="disabled")
        except requests.exceptions.HTTPError as e:
            messagebox.showerror("HTTP-Fehler", f"HTTP-Fehler beim Kommunizieren mit dem Server: {e}\nStatus Code: {e.response.status_code}\nAntworttext: {e.response.text}")
            self.guess_button.config(state="disabled")
        except Exception as e:
            messagebox.showerror("Unerwarteter Fehler", f"Ein unerwarteter Fehler ist aufgetreten: {e}")
            self.guess_button.config(state="disabled")


    def schliessen(self):
        self.destroy()
        if self.parent:
            self.parent.destroy()

    def zurueck(self):
        self.destroy()
        if self.parent:
            self.parent.deiconify()

    # Bind the _on_dropdown_change to the StringVar traces after dropdowns are created
    def _bind_dropdown_traces(self):
        for var in self.guess_color_vars:
            var.trace_add("write", self._on_dropdown_change)

    def _create_outlined_text(self, x, y, text, font):
        # draw text in black at 1-pixel offsets
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            self.game_canvas.create_text(
                x + dx, y + dy,
                text=text,
                font=font,
                fill="black"
            )
        # then draw the main white text
        self.game_canvas.create_text(
            x, y,
            text=text,
            font=font,
            fill="white"
        )
