"""Intro video player overlay for GUESSIFY."""

from pathlib import Path
from typing import Callable, Optional
import customtkinter as ctk
from PIL import Image

from ui.theme import COLORS, FONTS

try:
    import cv2
except ImportError:
    cv2 = None


class IntroVideoFrame(ctk.CTkFrame):
    """Plays the intro MP4 video first, with a Skip button and auto-transition."""

    def __init__(
        self,
        master: ctk.CTk,
        video_path: Path,
        on_complete: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="#050814", corner_radius=0)
        self.video_path = video_path
        self.on_complete = on_complete
        self._cap = None
        self._after_id: Optional[str] = None
        self._photo: Optional[ctk.CTkImage] = None
        self._finished = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.video_label = ctk.CTkLabel(
            self,
            text="",
            fg_color="#050814",
        )
        self.video_label.grid(row=0, column=0, sticky="nsew")

        self.skip_btn = ctk.CTkButton(
            self,
            text="Skip Intro  ▶",
            font=FONTS["body_bold"],
            fg_color=COLORS["card"],
            hover_color=COLORS["primary"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
            width=140,
            height=38,
            command=self._finish,
        )
        self.skip_btn.place(relx=0.97, rely=0.95, anchor="se")

        self.after(50, self._start_playback)

    def _start_playback(self) -> None:
        if cv2 is None or not self.video_path.exists():
            self._finish()
            return

        self._cap = cv2.VideoCapture(str(self.video_path))
        if not self._cap.isOpened():
            self._finish()
            return

        fps = self._cap.get(cv2.CAP_PROP_FPS)
        self._delay_ms = max(15, int(1000 / fps)) if fps and fps > 0 else 33
        self._next_frame()

    def _next_frame(self) -> None:
        if self._finished or self._cap is None:
            return

        ret, frame = self._cap.read()
        if not ret:
            self._finish()
            return

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)

        w = max(self.winfo_width(), 960)
        h = max(self.winfo_height(), 540)
        img_ratio = img.width / img.height
        win_ratio = w / h

        if win_ratio > img_ratio:
            new_h = h
            new_w = int(h * img_ratio)
        else:
            new_w = w
            new_h = int(w / img_ratio)

        self._photo = ctk.CTkImage(light_image=img, dark_image=img, size=(new_w, new_h))
        self.video_label.configure(image=self._photo)
        self._after_id = self.after(self._delay_ms, self._next_frame)

    def _finish(self) -> None:
        if self._finished:
            return
        self._finished = True
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        self.on_complete()
