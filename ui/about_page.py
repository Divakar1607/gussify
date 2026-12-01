"""About Project page for GUESSIFY."""

import customtkinter as ctk

from ui.theme import COLORS, FONTS


class AboutPage(ctk.CTkScrollableFrame):
    """Displays project overview, technology stack, and branding."""

    def __init__(self, master: ctk.CTkBaseClass) -> None:
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self) -> None:
        hero = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        hero.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 16))

        ctk.CTkLabel(
            hero,
            text="PROJECT 02  •  PYTHON PROGRAMMING",
            font=FONTS["small"],
            text_color=COLORS["purple"],
        ).pack(anchor="w", padx=24, pady=(22, 4))

        ctk.CTkLabel(
            hero,
            text="GUESSIFY",
            font=("Segoe UI", 32, "bold"),
            text_color=COLORS["cyan"],
        ).pack(anchor="w", padx=24, pady=(0, 2))

        ctk.CTkLabel(
            hero,
            text="Guess Smart. Count Smarter.",
            font=("Segoe UI", 15, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=24, pady=(0, 14))

        ctk.CTkLabel(
            hero,
            text=(
                "GUESSIFY is an interactive Python application that combines a number guessing game "
                "with a text file word analysis tool. It demonstrates Python fundamentals through "
                "random number generation, loops, conditional statements, scoring systems, "
                "file handling, and string manipulation."
            ),
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=760,
            justify="left",
        ).pack(anchor="w", padx=24, pady=(0, 22))

        tech_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        tech_card.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 16))

        ctk.CTkLabel(
            tech_card,
            text="TECHNOLOGIES USED",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=24, pady=(20, 12))

        techs = [
            "Python 3",
            "CustomTkinter",
            "Random Module",
            "Collections",
            "File Handling",
            "Matplotlib",
        ]
        pill_row = ctk.CTkFrame(tech_card, fg_color="transparent")
        pill_row.pack(fill="x", padx=24, pady=(0, 22))
        for tech in techs:
            ctk.CTkLabel(
                pill_row,
                text=f"  {tech}  ",
                font=FONTS["body_bold"],
                fg_color=COLORS["card"],
                text_color=COLORS["cyan"],
                corner_radius=8,
                height=32,
            ).pack(side="left", padx=(0, 10), pady=4)

        footer = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        footer.grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 10))

        ctk.CTkLabel(
            footer,
            text="PROJECT 02  |  GUESSIFY  |  POWERED BY PYTHON",
            font=FONTS["body_bold"],
            text_color=COLORS["primary_hover"],
        ).pack(pady=20)
