"""Number Guessing Game page for GUESSIFY."""

from typing import Callable
import customtkinter as ctk

from modules.guessing_game import DIFFICULTY_RANGES, NumberGuessingGame
from modules.history_manager import HistoryManager
from ui.theme import COLORS, FONTS


class GamePage(ctk.CTkScrollableFrame):
    """Interactive Number Guessing Game UI."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        history_manager: HistoryManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.history_manager = history_manager
        self.on_data_changed = on_data_changed
        self.game = NumberGuessingGame(difficulty="Medium")

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()
        self._sync_ui()

    def _build_ui(self) -> None:
        # Header card
        header = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        header.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))

        ctk.CTkLabel(
            header,
            text="🎯  NUMBER GUESSING GAME",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header,
            text="Guess the secret number within 10 attempts. Start with 100 points; each wrong guess deducts 10 points.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=24, pady=(0, 18))

        # Difficulty & Range bar
        controls = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=14,
        )
        controls.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 16))
        controls.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            controls,
            text="Difficulty:",
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(20, 12), pady=16, sticky="w")

        self.diff_var = ctk.StringVar(value="Medium")
        self.diff_segment = ctk.CTkSegmentedButton(
            controls,
            values=list(DIFFICULTY_RANGES.keys()),
            variable=self.diff_var,
            command=self._on_difficulty_change,
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"],
            unselected_color=COLORS["card_alt"],
            unselected_hover_color=COLORS["card_hover"],
            font=FONTS["body_bold"],
        )
        self.diff_segment.grid(row=0, column=1, padx=10, pady=16, sticky="w")

        self.range_label = ctk.CTkLabel(
            controls,
            text="Range: 1 – 100",
            font=FONTS["body_bold"],
            text_color=COLORS["cyan"],
        )
        self.range_label.grid(row=0, column=2, padx=20, pady=16, sticky="e")

        # Main gameplay card
        play_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        play_card.grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 16))
        play_card.grid_columnconfigure(0, weight=1)

        self.feedback_label = ctk.CTkLabel(
            play_card,
            text="Enter your first guess below!",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["cyan"],
            wraplength=600,
        )
        self.feedback_label.grid(row=0, column=0, padx=24, pady=(26, 18))

        self.guess_entry = ctk.CTkEntry(
            play_card,
            placeholder_text="Enter number...",
            font=("Segoe UI", 22, "bold"),
            justify="center",
            width=260,
            height=54,
            fg_color=COLORS["input_bg"],
            border_color=COLORS["border_glow"],
            corner_radius=12,
        )
        self.guess_entry.grid(row=1, column=0, padx=24, pady=(0, 18))
        self.guess_entry.bind("<Return>", lambda _event: self._submit_guess())

        btn_row = ctk.CTkFrame(play_card, fg_color="transparent")
        btn_row.grid(row=2, column=0, pady=(0, 26))

        self.guess_btn = ctk.CTkButton(
            btn_row,
            text="GUESS",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            width=150,
            height=44,
            command=self._submit_guess,
        )
        self.guess_btn.pack(side="left", padx=8)

        self.restart_btn = ctk.CTkButton(
            btn_row,
            text="RESTART",
            font=FONTS["body_bold"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_hover"],
            corner_radius=10,
            width=150,
            height=44,
            command=self._restart_game,
        )
        self.restart_btn.pack(side="left", padx=8)

        # Metrics & Progress card
        metrics_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=14,
        )
        metrics_card.grid(row=3, column=0, sticky="ew", padx=4, pady=(0, 10))
        metrics_card.grid_columnconfigure((0, 1), weight=1)

        self.attempts_label = ctk.CTkLabel(
            metrics_card,
            text="Attempts: 0 / 10",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
        )
        self.attempts_label.grid(row=0, column=0, padx=24, pady=(18, 8), sticky="w")

        self.score_label = ctk.CTkLabel(
            metrics_card,
            text="Current Score: 100",
            font=FONTS["subtitle"],
            text_color=COLORS["success"],
        )
        self.score_label.grid(row=0, column=1, padx=24, pady=(18, 8), sticky="e")

        self.progress_bar = ctk.CTkProgressBar(
            metrics_card,
            height=12,
            corner_radius=6,
            progress_color=COLORS["cyan"],
            fg_color=COLORS["input_bg"],
        )
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=24, pady=(4, 20))
        self.progress_bar.set(0)

    def _on_difficulty_change(self, value: str) -> None:
        self.game.reset(value)
        self.feedback_label.configure(
            text=f"Difficulty set to {value}. Enter your guess!",
            text_color=COLORS["cyan"],
        )
        self.guess_entry.configure(state="normal")
        self.guess_btn.configure(state="normal")
        self.guess_entry.delete(0, "end")
        self._sync_ui()

    def _submit_guess(self) -> None:
        raw = self.guess_entry.get()
        result = self.game.make_guess(raw)
        self.guess_entry.delete(0, "end")

        color_map = {
            "low": COLORS["warning"],
            "high": COLORS["warning"],
            "won": COLORS["success"],
            "lost": COLORS["danger"],
            "invalid": COLORS["danger"],
            "finished": COLORS["text_secondary"],
        }
        self.feedback_label.configure(
            text=result.message,
            text_color=color_map.get(result.status, COLORS["text_primary"]),
        )
        self._sync_ui()

        if result.is_game_over and result.status in ("won", "lost"):
            self.guess_btn.configure(state="disabled")
            self.guess_entry.configure(state="disabled")
            self.history_manager.add_game(
                difficulty=self.game.difficulty,
                attempts=result.attempts,
                score=result.score,
                won=(result.status == "won"),
            )
            self.on_data_changed()

    def _restart_game(self) -> None:
        self.game.reset(self.diff_var.get())
        self.guess_entry.configure(state="normal")
        self.guess_btn.configure(state="normal")
        self.guess_entry.delete(0, "end")
        self.feedback_label.configure(
            text="New game started! Enter your guess.",
            text_color=COLORS["cyan"],
        )
        self._sync_ui()

    def _sync_ui(self) -> None:
        self.range_label.configure(text=f"Range: {self.game.min_num} – {self.game.max_num}")
        self.attempts_label.configure(
            text=f"Attempts: {self.game.attempts} / {self.game.max_attempts}"
        )
        self.score_label.configure(text=f"Current Score: {self.game.score}")
        self.progress_bar.set(self.game.attempts / self.game.max_attempts)
