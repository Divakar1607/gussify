"""Game History page for GUESSIFY."""

from tkinter import messagebox
from typing import Callable
import customtkinter as ctk

from modules.history_manager import HistoryManager
from ui.theme import COLORS, FONTS


class HistoryPage(ctk.CTkScrollableFrame):
    """Displays persistent game history and allows clearing with confirmation."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        history_manager: HistoryManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.history_manager = history_manager
        self.on_data_changed = on_data_changed

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        header.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="📜  GAME HISTORY",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header,
            text="All completed Number Guessing Game sessions are saved automatically.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 20))

        ctk.CTkButton(
            header,
            text="🗑  CLEAR HISTORY",
            font=FONTS["body_bold"],
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            corner_radius=10,
            height=38,
            command=self._confirm_clear,
        ).grid(row=0, column=1, rowspan=2, padx=24, pady=20, sticky="e")

        self.list_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        self.list_card.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 10))

        self.rows_container = ctk.CTkFrame(self.list_card, fg_color="transparent")
        self.rows_container.pack(fill="x", padx=18, pady=18)

    def refresh(self) -> None:
        for child in self.rows_container.winfo_children():
            child.destroy()

        games = self.history_manager.get_games()
        if not games:
            ctk.CTkLabel(
                self.rows_container,
                text="No games recorded yet. Play the Number Guessing Game to see your history!",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=12)
            return

        # Table header
        hdr = ctk.CTkFrame(self.rows_container, fg_color=COLORS["card_alt"], corner_radius=8)
        hdr.pack(fill="x", pady=(0, 8))
        cols = ["#", "Difficulty", "Attempts", "Score", "Result", "Date & Time"]
        widths = [50, 110, 90, 80, 90, 180]
        for text, width in zip(cols, widths):
            ctk.CTkLabel(
                hdr,
                text=text,
                font=FONTS["body_bold"],
                text_color=COLORS["cyan"],
                width=width,
                anchor="w",
            ).pack(side="left", padx=10, pady=10)

        for entry in games:
            row = ctk.CTkFrame(self.rows_container, fg_color=COLORS["input_bg"], corner_radius=8)
            row.pack(fill="x", pady=3)
            result_text = str(entry.get("result", ""))
            result_color = COLORS["success"] if result_text == "Won" else COLORS["danger"]

            values = [
                (str(entry.get("game_number", "")), COLORS["text_secondary"]),
                (str(entry.get("difficulty", "")), COLORS["text_primary"]),
                (str(entry.get("attempts", "")), COLORS["text_primary"]),
                (str(entry.get("score", "")), COLORS["cyan"]),
                (result_text, result_color),
                (str(entry.get("timestamp", "")), COLORS["text_muted"]),
            ]
            for (val, color), width in zip(values, widths):
                ctk.CTkLabel(
                    row,
                    text=val,
                    font=FONTS["body"],
                    text_color=color,
                    width=width,
                    anchor="w",
                ).pack(side="left", padx=10, pady=8)

    def _confirm_clear(self) -> None:
        if messagebox.askyesno(
            "Clear History",
            "Are you sure you want to permanently clear all game history and statistics?",
        ):
            self.history_manager.clear_history()
            self.refresh()
            self.on_data_changed()
