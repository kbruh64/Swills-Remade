"""Game Optimizer — modern CustomTkinter GUI. Requires admin rights."""
import ctypes
import sys
import threading

import customtkinter as ctk
from tkinter import messagebox

from tweaks import ALL_TWEAKS

# ── Colour palette (matches the website) ───────────────────────────────────────
BG         = "#0a0a12"
PANEL      = "#13131f"
CARD       = "#16162a"
BORDER     = "#1e1e35"
ACCENT     = "#7b2fff"
ACCENT_HOV = "#9450ff"
ACCENT_DIM = "#4a1b99"
GREEN      = "#00e676"
RED        = "#ff1744"
RED_HOV    = "#ff4569"
TEXT       = "#e8e8f0"
TEXT_DIM   = "#6b6b8a"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


def _is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _relaunch_as_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit()


class TweakRow(ctk.CTkFrame):
    """A single tweak with a status dot, label/description, and toggle button."""

    def __init__(self, parent, key: str, meta: dict, on_toggle):
        super().__init__(parent, fg_color=CARD, corner_radius=12, border_width=1,
                         border_color=BORDER)
        self.key = key
        self.meta = meta
        self.on_toggle = on_toggle
        self.active = False
        self.busy = False

        self.grid_columnconfigure(1, weight=1)

        # Status dot
        self.dot = ctk.CTkLabel(self, text="●", width=20, font=ctk.CTkFont(size=14),
                                text_color=TEXT_DIM)
        self.dot.grid(row=0, column=0, padx=(16, 10), pady=14)

        # Label + description
        text_frame = ctk.CTkFrame(self, fg_color="transparent")
        text_frame.grid(row=0, column=1, sticky="ew", pady=12)
        ctk.CTkLabel(
            text_frame, text=meta["label"], anchor="w", justify="left",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT,
        ).pack(anchor="w", fill="x")
        ctk.CTkLabel(
            text_frame, text=meta["description"], anchor="w", justify="left",
            font=ctk.CTkFont(size=11), text_color=TEXT_DIM, wraplength=420,
        ).pack(anchor="w", fill="x")

        # Toggle button
        self.btn = ctk.CTkButton(
            self, text="APPLY", width=88, height=32, corner_radius=8,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=ACCENT, hover_color=ACCENT_HOV, command=self._click,
        )
        self.btn.grid(row=0, column=2, padx=16, pady=14)

    def _click(self):
        if self.busy:
            return
        self.busy = True
        self.btn.configure(state="disabled", text="…")
        threading.Thread(target=self._run_tweak, daemon=True).start()

    def _run_tweak(self):
        try:
            if self.active:
                self.meta["revert"]()
                self.after(0, self._set_inactive)
            else:
                self.meta["apply"]()
                self.after(0, self._set_active)
        except Exception as exc:
            msg = str(exc)
            self.after(0, lambda: self._show_error(msg))
        finally:
            self.busy = False

    def _set_active(self):
        self.active = True
        self.dot.configure(text_color=GREEN)
        self.btn.configure(state="normal", text="REVERT", fg_color=RED,
                           hover_color=RED_HOV)
        self.on_toggle(self.key, True)

    def _set_inactive(self):
        self.active = False
        self.dot.configure(text_color=TEXT_DIM)
        self.btn.configure(state="normal", text="APPLY", fg_color=ACCENT,
                           hover_color=ACCENT_HOV)
        self.on_toggle(self.key, False)

    def _show_error(self, msg: str):
        self.btn.configure(state="normal", text="REVERT" if self.active else "APPLY")
        messagebox.showerror("Optimizer Error", f"{self.meta['label']}:\n\n{msg}")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Game Optimizer")
        self.geometry("680x840")
        self.minsize(600, 640)
        self.configure(fg_color=BG)

        self._active_count = 0
        self._rows: list[TweakRow] = []
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Header ─────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 8))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="GAME OPTIMIZER",
            font=ctk.CTkFont(size=22, weight="bold"), text_color=TEXT,
        ).grid(row=0, column=0, sticky="w")

        self.status_badge = ctk.CTkLabel(
            header, text="0 active", width=80, height=28, corner_radius=999,
            font=ctk.CTkFont(size=12), fg_color=ACCENT_DIM, text_color="white",
        )
        self.status_badge.grid(row=0, column=1, sticky="e")

        # Admin warning banner
        if not _is_admin():
            warn = ctk.CTkFrame(self, fg_color="#2a1010", corner_radius=8)
            warn.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 8))
            ctk.CTkLabel(
                warn,
                text="⚠  Not running as Administrator — some tweaks will fail.",
                font=ctk.CTkFont(size=12), text_color="#ff6b6b",
            ).pack(padx=12, pady=8, anchor="w")

        # ── Scrollable tweak list ──────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew", padx=16, pady=4)
        scroll.grid_columnconfigure(0, weight=1)

        for category, tweaks in ALL_TWEAKS.items():
            ctk.CTkLabel(
                scroll, text=category.upper(), anchor="w",
                font=ctk.CTkFont(size=11, weight="bold"), text_color=ACCENT,
            ).pack(anchor="w", padx=4, pady=(16, 6), fill="x")

            for key, meta in tweaks.items():
                row = TweakRow(scroll, key, meta, self._on_toggle)
                row.pack(fill="x", pady=3)
                self._rows.append(row)

        # ── Bottom action bar ──────────────────────────────────────────────────
        bar = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0)
        bar.grid(row=3, column=0, sticky="ew")
        bar.grid_columnconfigure(2, weight=1)

        ctk.CTkButton(
            bar, text="APPLY ALL", width=120, height=38, corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=ACCENT, hover_color=ACCENT_HOV, command=self._apply_all,
        ).grid(row=0, column=0, padx=(16, 6), pady=14)

        ctk.CTkButton(
            bar, text="REVERT ALL", width=120, height=38, corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#222230", hover_color="#2e2e44", command=self._revert_all,
        ).grid(row=0, column=1, padx=6, pady=14)

        ctk.CTkLabel(
            bar, text="Requires Administrator • Reboot may be needed for some changes",
            font=ctk.CTkFont(size=11), text_color=TEXT_DIM,
        ).grid(row=0, column=2, sticky="e", padx=16)

    def _on_toggle(self, key: str, active: bool):
        self._active_count += 1 if active else -1
        self.status_badge.configure(text=f"{self._active_count} active")

    def _apply_all(self):
        for row in self._rows:
            if not row.active and not row.busy:
                row._click()

    def _revert_all(self):
        for row in self._rows:
            if row.active and not row.busy:
                row._click()


def main():
    if not _is_admin():
        answer = messagebox.askyesno(
            "Administrator Required",
            "Game Optimizer needs Administrator privileges to apply system tweaks.\n\n"
            "Relaunch as Administrator now?",
        )
        if answer:
            _relaunch_as_admin()
        # Allow running without admin for UI preview
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
