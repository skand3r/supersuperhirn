# supersuperhirn/src/supersuperhirn/ui/SpielView.py
import tkinter as tk
from tkinter import font, messagebox
from typing import List

from supersuperhirn.models.Ergebnis import Ergebnis
from supersuperhirn.models.Farbe import Farbe
from supersuperhirn.models.Kodierer import Kodierer
from supersuperhirn.models.Rater import Rater
from supersuperhirn.strategy.KiKodiererStrategie import KiKodiererStrategie
from supersuperhirn.strategy.KiRaterStrategie import KiRaterStrategie
from supersuperhirn.strategy.MenschKodiererStrategie import MenschKodiererStrategie
from supersuperhirn.strategy.MenschRaterStrategie import MenschRaterStrategie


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

    # Define peg dimensions and spacing for drawing on canvas
    GUESS_PEG_RADIUS = 15
    FEEDBACK_PEG_RADIUS = 7
    PEG_SPACING_X = 40
    ROW_SPACING_Y = 50
    START_X_GUESS = 100
    START_X_FEEDBACK = START_X_GUESS + 5 * PEG_SPACING_X + 30 # Offset for feedback
    START_Y = 100
    ROW_HEIGHT = 40 # Height of each history row for text or other elements

    def __init__(self, einstellungen, parent, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Spielbrett")
        self.geometry("700x900") # Adjusted size for better layout
        self.resizable(False, False)
        self.configure(bg="#f6f2ea")
        self.parent = parent
        self.einstellungen = einstellungen

        # Game state
        self.versuche = 0
        self.MAX_VERSUCHE = 10
        self.history_guesses_feedback = []  # List of (guess, feedback) tuples
        self.current_ai_guess: List[Farbe] = [] # Stores the AI's guess for human Kodierer feedback

        # Determine roles based on settings
        self.selected_role = self.einstellungen["Rolle"]
        self.kodierer: Kodierer = None
        self.rater: Rater = None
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

    def setup_ui(self):
        # Title
        tk.Label(self, text="SUPERHIRN - SPIELBRETT", font=self.titel_font, bg="#f6f2ea", fg="#0e3959").pack(pady=10)

        # Game Canvas for history (replacing tk.Text)
        self.game_canvas = tk.Canvas(self, width=600, height=600, bg="#cccccc", bd=0, highlightthickness=0) # Grey background for pegs
        self.game_canvas.pack(pady=10)

        # Current Guess Input (for human Rater/Kodierer)
        self.input_frame = tk.Frame(self, bg="#f6f2ea")
        self.input_frame.pack(pady=10)

        # Dropdowns for color selection
        self.guess_color_vars = []
        self.color_options_enum = list(Farbe) # Use enum members directly for mapping
        self.color_options_names = [f.name for f in self.color_options_enum]

        for i in range(5):
            var = tk.StringVar(self)
            # Set default value to a valid color (e.g., first in list)
            var.set(self.color_options_names[i % len(self.color_options_names)])
            dropdown = tk.OptionMenu(self.input_frame, var, *self.color_options_names, command=self._update_dropdown_color)
            dropdown.config(width=8, font=self.button_font, fg="#191919", activebackground="#e5e1db", activeforeground="#191919")
            # Set initial background color
            dropdown.config(bg=self.COLOR_MAP[Farbe[var.get()]])
            dropdown.pack(side="left", padx=2)
            self.guess_color_vars.append(var)
            # Store reference to dropdown widget for later color updates
            var._dropdown_widget = dropdown

        # Action Buttons
        self.action_button_frame = tk.Frame(self, bg="#f6f2ea")
        self.action_button_frame.pack(pady=10)

        if self.selected_role == "Als Rater spielen":
            self.guess_button = tk.Button(self.action_button_frame, text="Rate!", font=self.button_font,
                                          bg="#ffffff", fg="#191919", activebackground="#ffffff", activeforeground="#191919", # Text color changed to black
                                          command=self._handle_human_rater_guess, bd=0, relief="flat")
            self.guess_button.pack(side="left", padx=10)
        elif self.selected_role == "Als Codierer spielen":
            self.set_code_button = tk.Button(self.action_button_frame, text="Code festlegen", font=self.button_font,
                                             bg="#ffffff", fg="#191919", activebackground="#ffffff", activeforeground="#191919",
                                             command=self._handle_human_kodierer_set_code, bd=0, relief="flat")
            self.set_code_button.pack(side="left", padx=10)
            # Removed the "Bewerten (manuell)" button
        elif self.selected_role == "KI vs KI ansehen":
            # No interactive buttons for this mode, game runs automatically
            pass

        # Feedback Input Frame (for human Kodierer) - initially hidden
        self.feedback_frame = tk.LabelFrame(self, text="Feedback", font=self.button_font, bg="#f6f2ea", fg="#191919", padx=10, pady=10)
        # self.feedback_frame.pack(pady=10) # Packed when needed

        tk.Label(self.feedback_frame, text="Schwarz:", font=self.button_font, bg="#f6f2ea", fg="#191919").pack(side="left", padx=5)
        self.black_pins_var = tk.StringVar(self.feedback_frame, value="0")
        self.black_input = tk.Spinbox(self.feedback_frame, from_=0, to=5, textvariable=self.black_pins_var, width=5, font=self.button_font, bg="#f6f2ea", fg="#191919")
        self.black_input.pack(side="left", padx=5)

        tk.Label(self.feedback_frame, text="Weiss:", font=self.button_font, bg="#f6f2ea", fg="#191919").pack(side="left", padx=5)
        self.white_pins_var = tk.StringVar(self.feedback_frame, value="0")
        self.white_input = tk.Spinbox(self.feedback_frame, from_=0, to=5, textvariable=self.white_pins_var, width=5, font=self.button_font, bg="#f6f2ea", fg="#191919")
        self.white_input.pack(side="left", padx=5)

        self.submit_feedback_button = tk.Button(self.feedback_frame, text="Feedback abgeben", font=self.button_font,
                                                bg="#111111", fg="#191919", activebackground="#111111", activeforeground="#ffffff",
                                                command=self._submit_feedback, bd=0, relief="flat")
        self.submit_feedback_button.pack(side="left", padx=10)


        # Navigation Buttons at the bottom
        button_frame = tk.Frame(self, bg="#f6f2ea")
        button_frame.pack(side="bottom", pady=10, fill="x")

        btn_schliessen = tk.Button(button_frame, text="Schliessen", font=self.button_font,
                                   bg="#ffffff", fg="#191919", activebackground="#ffffff", activeforeground="#191919",
                                   width=13, command=self.schliessen)
        btn_schliessen.pack(side="left", padx=30)

        btn_zurueck = tk.Button(button_frame, text="Zurück", font=self.button_font,
                                bg="#ffffff", fg="#191919", activebackground="#ffffff", activeforeground="#191919",
                                width=13, command=self.zurueck)
        btn_zurueck.pack(side="right", padx=30)

        self._draw_game_state() # Initial draw

    def _update_dropdown_color(self, selected_value):
        # Callback for OptionMenu to update its background color
        for var in self.guess_color_vars:
            if var.get() == selected_value:
                dropdown_widget = var._dropdown_widget
                dropdown_widget.config(bg=self.COLOR_MAP[Farbe[var.get()]])

    def _on_dropdown_change(self, *args):
        # This method is called when any guess_color_var changes
        for i, var in enumerate(self.guess_color_vars):
            try:
                selected_color = Farbe[var.get()]
                self.guess_color_vars[i]._dropdown_widget.config(bg=self.COLOR_MAP[selected_color])
            except KeyError:
                self.guess_color_vars[i]._dropdown_widget.config(bg="#FFFFFF") # Default white

    def _draw_game_state(self):
        self.game_canvas.delete("all") # Clear previous drawings

        # Draw rows for previous guesses and feedback
        for i, (guess, feedback) in enumerate(self.history_guesses_feedback):
            # Calculate Y position for the current row
            current_y = self.START_Y + i * self.ROW_SPACING_Y

            # Draw guess pegs
            for j, color_enum in enumerate(guess):
                x = self.START_X_GUESS + j * self.PEG_SPACING_X
                y = current_y
                self.game_canvas.create_oval(x - self.GUESS_PEG_RADIUS, y - self.GUESS_PEG_RADIUS,
                                             x + self.GUESS_PEG_RADIUS, y + self.GUESS_PEG_RADIUS,
                                             fill=self.COLOR_MAP.get(color_enum, "#CCCCCC"), outline="black")

            # Draw feedback pegs
            feedback_x_start = self.START_X_FEEDBACK
            feedback_y_offset = self.GUESS_PEG_RADIUS - self.FEEDBACK_PEG_RADIUS # Align feedback pegs vertically

            # Only draw feedback pegs if feedback is not None (i.e., not a placeholder)
            if feedback is not None:
                # Black pegs
                for k in range(feedback.schwarz):
                    x = feedback_x_start + k * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                    y = current_y + feedback_y_offset
                    self.game_canvas.create_oval(x - self.FEEDBACK_PEG_RADIUS, y - self.FEEDBACK_PEG_RADIUS,
                                                 x + self.FEEDBACK_PEG_RADIUS, y + self.FEEDBACK_PEG_RADIUS,
                                                 fill=self.COLOR_MAP[Farbe.SCHWARZ], outline="black")
                # White pegs
                for k in range(feedback.weiss):
                    x = feedback_x_start + (feedback.schwarz + k) * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                    y = current_y + feedback_y_offset
                    self.game_canvas.create_oval(x - self.FEEDBACK_PEG_RADIUS, y - self.FEEDBACK_PEG_RADIUS,
                                                 x + self.FEEDBACK_PEG_RADIUS, y + self.FEEDBACK_PEG_RADIUS,
                                                 fill=self.COLOR_MAP[Farbe.WEISS], outline="black")

            # Draw attempt number
            self.game_canvas.create_text(self.START_X_GUESS - 50, current_y, text=str(i + 1), font=self.button_font, fill="#191919")


        # Draw empty rows for remaining attempts for visual consistency
        for i in range(len(self.history_guesses_feedback), self.MAX_VERSUCHE):
            current_y = self.START_Y + i * self.ROW_SPACING_Y
            for j in range(5):
                x = self.START_X_GUESS + j * self.PEG_SPACING_X
                y = current_y
                self.game_canvas.create_oval(x - self.GUESS_PEG_RADIUS, y - self.GUESS_PEG_RADIUS,
                                             x + self.GUESS_PEG_RADIUS, y + self.GUESS_PEG_RADIUS,
                                             fill="#aaaaaa", outline="black") # Grey for empty pegs
            # Draw empty feedback slots
            for k in range(5): # 5 feedback pegs max (same as guess length)
                x = self.START_X_FEEDBACK + k * (self.FEEDBACK_PEG_RADIUS * 2 + 5)
                y = current_y + self.GUESS_PEG_RADIUS - self.FEEDBACK_PEG_RADIUS
                self.game_canvas.create_oval(x - self.FEEDBACK_PEG_RADIUS, y - self.FEEDBACK_PEG_RADIUS,
                                             x + self.FEEDBACK_PEG_RADIUS, y + self.FEEDBACK_PEG_RADIUS,
                                             fill="#dddddd", outline="black") # Lighter grey for empty feedback

            # Draw attempt number
            self.game_canvas.create_text(self.START_X_GUESS - 50, current_y, text=str(i + 1), font=self.button_font, fill="#191919")


    def _handle_human_rater_guess(self):
        if self.versuche >= self.MAX_VERSUCHE:
            messagebox.showinfo("Game Over", "Keine Versuche mehr. Game Over!")
            return

        current_guess_colors_str = [var.get() for var in self.guess_color_vars]
        try:
            current_guess_colors = [Farbe[color_name] for color_name in current_guess_colors_str]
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
            code_colors = [Farbe[color_name] for color_name in code_colors_str]
        except KeyError as e:
            messagebox.showerror("Fehler", f"Unbekannte Farbe ausgewählt: {e}. Bitte gültige Farben wählen.")
            return

        self.kodierer.code = code_colors  # Directly set the human kodierer's code
        self.secret_code_set = True
        messagebox.showinfo("Code gesetzt", "Dein geheimer Code wurde festgelegt. Die KI kann nun raten.")
        self.set_code_button.config(state="disabled")
        # No evaluate_button to enable here as it's removed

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
        messagebox.showinfo("KI's Rateversuch", f"Die KI hat geraten: {guess_names}\nBitte gib die Bewertung ein.")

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