"""Main GUI entry point for GUESSIFY."""

from pathlib import Path
import customtkinter as ctk

from modules.history_manager import HistoryManager
from ui.about_page import AboutPage
from ui.analyzer_page import AnalyzerPage
from ui.dashboard import DashboardPage
from ui.game_page import GamePage
from ui.history_page import HistoryPage
from ui.intro_player import IntroVideoFrame
from ui.theme import COLORS, FONTS


INTRO_VIDEO_PATH = Path(__file__).resolve().parent / "gemini_generated_video_7c1f0ebb_gwr_video_mvp.mp4"


class GuessifyApp(ctk.CTk):
    """Main GUESSIFY desktop application."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("GUESSIFY – Guess Smart. Count Smarter.")
        self.geometry("1200x760")
        self.minsize(980, 640)
        self.configure(fg_color=COLORS["bg_root"])

        self.history_manager = HistoryManager()
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.pages: dict[str, ctk.CTkBaseClass] = {}
        self.shell_frame: ctk.CTkFrame | None = None
        self.topbar_title: ctk.CTkLabel | None = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Play intro video first if available, otherwise launch dashboard directly
        if INTRO_VIDEO_PATH.exists():
            self.intro_frame = IntroVideoFrame(
                self,
                video_path=INTRO_VIDEO_PATH,
                on_complete=self._show_main_shell,
            )
            self.intro_frame.grid(row=0, column=0, sticky="nsew")
        else:
            self._show_main_shell()

    def _show_main_shell(self) -> None:
        if hasattr(self, "intro_frame") and self.intro_frame.winfo_exists():
            self.intro_frame.destroy()

        if self.shell_frame is not None:
            return

        self.shell_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_root"], corner_radius=0)
        self.shell_frame.grid(row=0, column=0, sticky="nsew")
        self.shell_frame.grid_rowconfigure(1, weight=1)
        self.shell_frame.grid_columnconfigure(1, weight=1)

        # Sidebar
        sidebar = ctk.CTkFrame(
            self.shell_frame,
            width=240,
            fg_color=COLORS["bg_sidebar"],
            corner_radius=0,
            border_width=1,
            border_color=COLORS["border"],
        )
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(24, 24))
        ctk.CTkLabel(
            brand,
            text="GUESSIFY",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["cyan"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand,
            text="Guess Smart. Count Smarter.",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        ).pack(anchor="w")

        nav_items = [
            ("dashboard", "🏠  Dashboard"),
            ("game", "🎯  Number Guessing Game"),
            ("analyzer", "📊  Word Analyzer"),
            ("history", "📜  Game History"),
            ("about", "ℹ️  About Project"),
        ]
        for key, label in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                font=FONTS["body_bold"],
                anchor="w",
                height=44,
                corner_radius=10,
                fg_color="transparent",
                hover_color=COLORS["card_hover"],
                text_color=COLORS["text_secondary"],
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[key] = btn

        ctk.CTkLabel(
            sidebar,
            text="PROJECT 02 • PYTHON",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        ).pack(side="bottom", pady=18)

        # Topbar
        topbar = ctk.CTkFrame(
            self.shell_frame,
            height=60,
            fg_color=COLORS["bg_topbar"],
            corner_radius=0,
            border_width=1,
            border_color=COLORS["border"],
        )
        topbar.grid(row=0, column=1, sticky="ew")
        topbar.grid_propagate(False)

        self.topbar_title = ctk.CTkLabel(
            topbar,
            text="Dashboard",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        )
        self.topbar_title.pack(side="left", padx=24, pady=14)

        ctk.CTkLabel(
            topbar,
            text="⚡ Interactive Python Playground",
            font=FONTS["small"],
            text_color=COLORS["cyan"],
        ).pack(side="right", padx=24)

        # Main content area
        content = ctk.CTkFrame(self.shell_frame, fg_color=COLORS["bg_root"], corner_radius=0)
        content.grid(row=1, column=1, sticky="nsew", padx=16, pady=14)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        self.pages["dashboard"] = DashboardPage(
            content, self.history_manager, on_navigate=self.navigate
        )
        self.pages["game"] = GamePage(
            content, self.history_manager, on_data_changed=self._refresh_views
        )
        self.pages["analyzer"] = AnalyzerPage(
            content, self.history_manager, on_data_changed=self._refresh_views
        )
        self.pages["history"] = HistoryPage(
            content, self.history_manager, on_data_changed=self._refresh_views
        )
        self.pages["about"] = AboutPage(content)

        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.navigate("dashboard")

    def navigate(self, key: str) -> None:
        titles = {
            "dashboard": "Dashboard",
            "game": "Number Guessing Game",
            "analyzer": "Word Analyzer",
            "history": "Game History",
            "about": "About Project",
        }
        if self.topbar_title is not None:
            self.topbar_title.configure(text=titles.get(key, "GUESSIFY"))

        for name, btn in self.nav_buttons.items():
            if name == key:
                btn.configure(fg_color=COLORS["primary"], text_color=COLORS["text_primary"])
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text_secondary"])

        if key in self.pages:
            self.pages[key].tkraise()

    def _refresh_views(self) -> None:
        dashboard = self.pages.get("dashboard")
        if isinstance(dashboard, DashboardPage):
            dashboard.refresh()
        history = self.pages.get("history")
        if isinstance(history, HistoryPage):
            history.refresh()


if __name__ == "__main__":
    app = GuessifyApp()
    app.mainloop()
