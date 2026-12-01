"""Word Analyzer page for GUESSIFY."""

from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Callable, Optional
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from modules.history_manager import HistoryManager
from modules.word_analyzer import (
    WordAnalysisResult,
    analyze_text,
    export_report,
    read_text_file,
)
from ui.theme import COLORS, FONTS


class AnalyzerPage(ctk.CTkScrollableFrame):
    """Text File & Pasted Text Word Analyzer UI with Matplotlib chart."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        history_manager: HistoryManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.history_manager = history_manager
        self.on_data_changed = on_data_changed
        self.current_result: Optional[WordAnalysisResult] = None
        self.current_source: str = "Pasted Text"
        self._chart_canvas: Optional[FigureCanvasTkAgg] = None
        self.stat_labels: dict[str, ctk.CTkLabel] = {}

        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="astats")
        self._build_ui()

    def _build_ui(self) -> None:
        # Header
        header = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        header.grid(row=0, column=0, columnspan=4, sticky="ew", padx=4, pady=(4, 16))

        ctk.CTkLabel(
            header,
            text="📊  WORD ANALYZER",
            font=FONTS["title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            header,
            text="Discover the hidden patterns in your text. Upload a .txt file or paste text below.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=24, pady=(0, 18))

        # Input card
        input_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        input_card.grid(row=1, column=0, columnspan=4, sticky="ew", padx=4, pady=(0, 16))

        self.source_label = ctk.CTkLabel(
            input_card,
            text="Source: Pasted Text",
            font=FONTS["small"],
            text_color=COLORS["cyan"],
        )
        self.source_label.pack(anchor="w", padx=20, pady=(14, 6))

        self.text_box = ctk.CTkTextbox(
            input_card,
            height=150,
            fg_color=COLORS["input_bg"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
            font=FONTS["body"],
            text_color=COLORS["text_primary"],
        )
        self.text_box.pack(fill="x", padx=20, pady=(0, 14))

        btn_bar = ctk.CTkFrame(input_card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkButton(
            btn_bar,
            text="📁  UPLOAD FILE",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            corner_radius=10,
            height=38,
            command=self._upload_file,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar,
            text="⚡  ANALYZE TEXT",
            font=FONTS["body_bold"],
            fg_color=COLORS["purple"],
            hover_color=COLORS["purple_hover"],
            corner_radius=10,
            height=38,
            command=self._analyze_current_text,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar,
            text="🗑  CLEAR",
            font=FONTS["body_bold"],
            fg_color=COLORS["card"],
            hover_color=COLORS["card_hover"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
            height=38,
            command=self._clear_all,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_bar,
            text="💾  EXPORT REPORT",
            font=FONTS["body_bold"],
            fg_color=COLORS["cyan"],
            hover_color=COLORS["cyan_hover"],
            text_color="#050814",
            corner_radius=10,
            height=38,
            command=self._export_report,
        ).pack(side="right")

        # 4 Statistic Cards
        stat_specs = [
            ("total_words", "TOTAL WORDS", COLORS["primary"]),
            ("total_characters", "TOTAL CHARACTERS", COLORS["cyan"]),
            ("unique_words", "UNIQUE WORDS", COLORS["purple"]),
            ("total_lines", "TOTAL LINES", COLORS["success"]),
        ]
        for idx, (key, title, accent) in enumerate(stat_specs):
            card = ctk.CTkFrame(
                self,
                fg_color=COLORS["card"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=14,
            )
            card.grid(row=2, column=idx, sticky="ew", padx=6, pady=(0, 16))
            ctk.CTkLabel(
                card,
                text=title,
                font=FONTS["stat_label"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w", padx=16, pady=(14, 4))
            lbl = ctk.CTkLabel(
                card,
                text="0",
                font=FONTS["stat_value"],
                text_color=accent,
            )
            lbl.pack(anchor="w", padx=16, pady=(0, 14))
            self.stat_labels[key] = lbl

        # Results: Table (left 2 cols) + Chart (right 2 cols)
        table_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        table_card.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=(4, 8), pady=(0, 10))

        ctk.CTkLabel(
            table_card,
            text="WORD FREQUENCY TABLE",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=18, pady=(16, 8))

        self.table_box = ctk.CTkTextbox(
            table_card,
            height=300,
            fg_color=COLORS["input_bg"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
            font=FONTS["mono"],
            text_color=COLORS["text_primary"],
            state="disabled",
        )
        self.table_box.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        self.chart_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=16,
        )
        self.chart_card.grid(row=3, column=2, columnspan=2, sticky="nsew", padx=(8, 4), pady=(0, 10))

        ctk.CTkLabel(
            self.chart_card,
            text="TOP 10 MOST USED WORDS",
            font=FONTS["subtitle"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=18, pady=(16, 8))

        self.chart_container = ctk.CTkFrame(self.chart_card, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _upload_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select a .txt file",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        try:
            content = read_text_file(file_path)
        except Exception as exc:
            messagebox.showerror("File Error", str(exc))
            return

        self.current_source = Path(file_path).name
        self.source_label.configure(text=f"Source: {self.current_source}")
        self.text_box.delete("1.0", "end")
        self.text_box.insert("1.0", content)
        self._analyze_current_text()

    def _analyze_current_text(self) -> None:
        raw = self.text_box.get("1.0", "end").strip()
        if not raw:
            messagebox.showwarning("Empty Text", "Please paste some text or upload a .txt file first.")
            return

        result = analyze_text(raw, source_name=self.current_source)
        self.current_result = result

        self.stat_labels["total_words"].configure(text=str(result.total_words))
        self.stat_labels["total_characters"].configure(text=str(result.total_characters))
        self.stat_labels["unique_words"].configure(text=str(result.unique_words))
        self.stat_labels["total_lines"].configure(text=str(result.total_lines))

        self._render_table(result)
        self._render_chart(result)

        self.history_manager.record_analysis(self.current_source, result.total_words)
        self.on_data_changed()

    def _render_table(self, result: WordAnalysisResult) -> None:
        lines = [
            f"{'WORD':<20} | {'FREQ':<8} | {'PERCENTAGE'}",
            "-" * 46,
        ]
        for word, count, pct in result.word_frequencies[:50]:
            lines.append(f"{word:<20} | {count:<8} | {pct:.2f}%")

        self.table_box.configure(state="normal")
        self.table_box.delete("1.0", "end")
        self.table_box.insert("1.0", "\n".join(lines))
        self.table_box.configure(state="disabled")

    def _render_chart(self, result: WordAnalysisResult) -> None:
        if self._chart_canvas is not None:
            self._chart_canvas.get_tk_widget().destroy()
            self._chart_canvas = None

        top_10 = result.top_10
        if not top_10:
            return

        words = [item[0] for item in reversed(top_10)]
        counts = [item[1] for item in reversed(top_10)]

        fig = Figure(figsize=(4.8, 3.4), dpi=100, facecolor=COLORS["card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["input_bg"])
        ax.barh(words, counts, color=COLORS["cyan"], edgecolor=COLORS["primary"], height=0.6)
        ax.set_xlabel("Frequency", color=COLORS["text_secondary"], fontsize=9)
        ax.tick_params(colors=COLORS["text_primary"], labelsize=9)
        for spine in ax.spines.values():
            spine.set_color(COLORS["border"])
        fig.tight_layout()

        self._chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        self._chart_canvas.draw()
        self._chart_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _clear_all(self) -> None:
        self.text_box.delete("1.0", "end")
        self.current_source = "Pasted Text"
        self.current_result = None
        self.source_label.configure(text="Source: Pasted Text")
        for lbl in self.stat_labels.values():
            lbl.configure(text="0")
        self.table_box.configure(state="normal")
        self.table_box.delete("1.0", "end")
        self.table_box.configure(state="disabled")
        if self._chart_canvas is not None:
            self._chart_canvas.get_tk_widget().destroy()
            self._chart_canvas = None

    def _export_report(self) -> None:
        if self.current_result is None:
            messagebox.showinfo("No Analysis", "Analyze some text before exporting a report.")
            return

        save_path = filedialog.asksaveasfilename(
            title="Export Analysis Report",
            defaultextension=".txt",
            filetypes=[("Text Report", "*.txt"), ("CSV Report", "*.csv")],
        )
        if not save_path:
            return
        try:
            exported = export_report(self.current_result, save_path)
            messagebox.showinfo("Export Complete", f"Report saved to:\n{exported}")
        except Exception as exc:
            messagebox.showerror("Export Error", str(exc))
