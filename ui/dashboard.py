"""Dashboard page for GUESSIFY."""

from typing import Callable
import customtkinter as ctk

from modules.history_manager import HistoryManager
from ui.theme import COLORS, FONTS


class DashboardPage(ctk.CTkScrollableFrame):
    """Home dashboard with stats cards, feature cards, and recent activity."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        history_manager: HistoryManager,
        on_navigate: Callable[[str], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.history_manager = history_manager
        self.on_navigate = on_navigate
        self.stat_labels: dict[str, ctk.CTkLabel] = {}

        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")
        self._build_ui()

    def _build_ui(self) -> None:
        # Hero banner
        hero = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        hero.grid(row=0, column=0, columnspan=4, sticky="ew", padx=4, pady=(4, 18))
        hero.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hero,
            text="GUESSIFY",
            font=("Segoe UI", 32, "bold"),
            text_color=COLORS["cyan"],
        ).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 2))

        ctk.CTkLabel(
            hero,
            text="Guess Smart. Count Smarter.",
            font=("Segoe UI", 15, "bold"),
            text_color=COLORS["purple"],
        ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 6))

        ctk.CTkLabel(
            hero,
            text="Welcome to GUESSIFY – Your Interactive Python Playground.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).grid(row=2, column=0, sticky="w", padx=24, pady=(0, 20))

        # Four statistics cards
        stat_specs = [
            ("games_played", "GAMES PLAYED", COLORS["primary"], "🎮"),
            ("games_won", "GAMES WON", COLORS["success"], "🏆"),
            ("best_score", "BEST SCORE", COLORS["cyan"], "⚡"),
            ("files_analyzed", "FILES ANALYZED", COLORS["purple"], "📄"),
        ]
        for idx, (key, title, accent, icon) in enumerate(stat_specs):
            card = ctk.CTkFrame(
                self,
                fg_color=COLORS["card"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=14,
            )
            card.grid(row=1, column=idx, sticky="ew", padx=6, pady=(0, 18))

            ctk.CTkLabel(
                card,
                text=f"{icon}  {title}",
                font=FONTS["stat_label"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w", padx=18, pady=(16, 6))

            val_lbl = ctk.CTkLabel(
                card,
                text="0",
                font=FONTS["stat_value"],
                text_color=accent,
            )
            val_lbl.pack(anchor="w", padx=18, pady=(0, 16))
            self.stat_labels[key] = val_lbl

        # Two large feature cards
        game_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        game_card.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(4, 8), pady=(0, 18))

        ctk.CTkLabel(
            game_card,
            text="🎯  NUMBER GUESSING GAME",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=22, pady=(22, 8))

        ctk.CTkLabel(
            game_card,
            text="Challenge yourself by guessing a randomly generated number.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=360,
            justify="left",
        ).pack(anchor="w", padx=22, pady=(0, 20))

        ctk.CTkButton(
            game_card,
            text="PLAY NOW  →",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=42,
            width=160,
            command=lambda: self.on_navigate("game"),
        ).pack(anchor="w", padx=22, pady=(0, 22))

        analyzer_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        analyzer_card.grid(row=2, column=2, columnspan=2, sticky="nsew", padx=(8, 4), pady=(0, 18))

        ctk.CTkLabel(
            analyzer_card,
            text="📊  WORD ANALYZER",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=22, pady=(22, 8))

        ctk.CTkLabel(
            analyzer_card,
            text="Analyze text files and discover word frequency and statistics.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=360,
            justify="left",
        ).pack(anchor="w", padx=22, pady=(0, 20))

        ctk.CTkButton(
            analyzer_card,
            text="ANALYZE TEXT  →",
            font=FONTS["body_bold"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_hover"],
            corner_radius=10,
            height=42,
            width=180,
            command=lambda: self.on_navigate("analyzer"),
        ).pack(anchor="w", padx=22, pady=(0, 22))

        # Recent Activity section
        activity_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        activity_card.grid(row=3, column=0, columnspan=4, sticky="ew", padx=4, pady=(0, 10))

        ctk.CTkLabel(
            activity_card,
            text="🕒  RECENT ACTIVITY",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=22, pady=(18, 10))

        self.activity_list = ctk.CTkFrame(activity_card, fg_color="transparent")
        self.activity_list.pack(fill="x", padx=22, pady=(0, 18))

        self.refresh()

    def refresh(self) -> None:
        """Reload statistics and recent activity from HistoryManager."""
        stats = self.history_manager.get_stats()
        for key, label in self.stat_labels.items():
            label.configure(text=str(stats.get(key, 0)))

        for child in self.activity_list.winfo_children():
            child.destroy()

        items = self.history_manager.get_recent_activity(limit=6)
        if not items:
            ctk.CTkLabel(
                self.activity_list,
                text="No recent activity yet. Play a game or analyze a text file!",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=6)
            return

        for item in items:
            row = ctk.CTkFrame(
                self.activity_list,
                fg_color=COLORS["card_alt"],
                corner_radius=8,
            )
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(
                row,
                text=item["description"],
                font=FONTS["body"],
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=14, pady=8)
            ctk.CTkLabel(
                row,
                text=item["timestamp"],
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
            ).pack(side="right", padx=14, pady=8)
