"""Game Optimizer — main GUI application. Requires admin rights."""
import ctypes
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from tweaks import ALL_TWEAKS

# ── Colour palette ────────────────────────────────────────────────────────────
BG         = "#0d0d14"
PANEL      = "#13131f"
ACCENT     = "#7b2fff"
ACCENT_DIM = "#4a1b99"
GREEN      = "#00e676"
RED        = "#ff1744"
TEXT       = "#e8e8f0"
TEXT_DIM   = "#6b6b80"
BORDER     = "#1e1e2e"


def _is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def _relaunch_as_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit()


class TweakRow(tk.Frame):
    def __init__(self, parent, key: str, meta: dict, on_toggle, **kw):
        super().__init__(parent, bg=PANEL, **kw)
        self.key = key
        self.meta = meta
        self.on_toggle = on_toggle
        self.active = False
        self.busy = False

        self.columnconfigure(1, weight=1)

        # Status dot
        self.dot = tk.Label(self, text="●", font=("Consolas", 11), bg=PANEL, fg=TEXT_DIM)
        self.dot.grid(row=0, column=0, padx=(12, 8), pady=10)

        # Labels
        text_frame = tk.Frame(self, bg=PANEL)
        text_frame.grid(row=0, column=1, sticky="w", pady=8)
        tk.Label(
            text_frame, text=meta["label"], font=("Segoe UI Semibold", 10),
            bg=PANEL, fg=TEXT, anchor="w",
        ).pack(anchor="w")
        tk.Label(
            text_frame, text=meta["description"], font=("Segoe UI", 8),
            bg=PANEL, fg=TEXT_DIM, wraplength=460, justify="left", anchor="w",
        ).pack(anchor="w")

        # Toggle button
        self.btn = tk.Button(
            self, text="APPLY", font=("Segoe UI Semibold", 8),
            bg=ACCENT, fg="white", activebackground=ACCENT_DIM, activeforeground="white",
            relief="flat", cursor="hand2", padx=14, pady=6,
            command=self._click,
        )
        self.btn.grid(row=0, column=2, padx=12, pady=10)

        # Separator
        tk.Frame(self, bg=BORDER, height=1).grid(
            row=1, column=0, columnspan=3, sticky="ew"
        )

    def _click(self):
        if self.busy:
            return
        self.busy = True
        self.btn.config(state="disabled", text="...")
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
            self.after(0, lambda: self._show_error(str(exc)))
        finally:
            self.busy = False

    def _set_active(self):
        self.active = True
        self.dot.config(fg=GREEN)
        self.btn.config(state="normal", text="REVERT", bg=RED)
        self.on_toggle(self.key, True)

    def _set_inactive(self):
        self.active = False
        self.dot.config(fg=TEXT_DIM)
        self.btn.config(state="normal", text="APPLY", bg=ACCENT)
        self.on_toggle(self.key, False)

    def _show_error(self, msg: str):
        self.btn.config(state="normal", text="APPLY" if not self.active else "REVERT")
        messagebox.showerror("Optimizer Error", f"{self.meta['label']}:\n\n{msg}")


class CategoryFrame(tk.Frame):
    def __init__(self, parent, title: str, tweaks: dict, on_toggle, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.rows: dict[str, TweakRow] = {}

        # Category header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=16, pady=(16, 4))
        tk.Label(
            hdr, text=title.upper(), font=("Segoe UI Semibold", 8),
            bg=BG, fg=ACCENT,
        ).pack(side="left")

        # Tweaks container
        container = tk.Frame(self, bg=PANEL, relief="flat", bd=0)
        container.pack(fill="x", padx=16, pady=(0, 4))

        for key, meta in tweaks.items():
            row = TweakRow(container, key, meta, on_toggle)
            row.pack(fill="x")
            self.rows[key] = row


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Game Optimizer")
        self.geometry("640x820")
        self.minsize(580, 600)
        self.resizable(True, True)
        self.configure(bg=BG)

        self._active_count = 0
        self._build_ui()

    def _build_ui(self):
        # ── Title bar area ────────────────────────────────────────────────────
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=20, pady=(20, 8))

        tk.Label(
            header, text="GAME OPTIMIZER",
            font=("Segoe UI Black", 18), bg=BG, fg=TEXT,
        ).pack(side="left")

        self.status_badge = tk.Label(
            header, text="0 active",
            font=("Segoe UI", 9), bg=ACCENT_DIM, fg="white",
            padx=10, pady=4,
        )
        self.status_badge.pack(side="right", pady=6)

        # Warning label if not admin
        if not _is_admin():
            tk.Label(
                self,
                text="⚠  Not running as Administrator — some tweaks will fail.",
                font=("Segoe UI", 9), bg="#2a1010", fg="#ff6b6b",
                pady=6,
            ).pack(fill="x", padx=16)

        # Divider
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=16, pady=(4, 0))

        # ── Scrollable tweak list ──────────────────────────────────────────────
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=0, pady=0)

        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=BG)
        canvas_window = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())

        inner.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))

        # Mouse wheel scroll
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        for category, tweaks in ALL_TWEAKS.items():
            CategoryFrame(inner, category, tweaks, self._on_toggle).pack(fill="x")

        # ── Bottom action bar ─────────────────────────────────────────────────
        bar = tk.Frame(self, bg=PANEL, pady=12)
        bar.pack(fill="x", side="bottom")

        tk.Button(
            bar, text="APPLY ALL",
            font=("Segoe UI Semibold", 9), bg=ACCENT, fg="white",
            activebackground=ACCENT_DIM, activeforeground="white",
            relief="flat", cursor="hand2", padx=20, pady=8,
            command=self._apply_all,
        ).pack(side="left", padx=16)

        tk.Button(
            bar, text="REVERT ALL",
            font=("Segoe UI Semibold", 9), bg="#222230", fg=TEXT,
            activebackground="#2e2e44", activeforeground=TEXT,
            relief="flat", cursor="hand2", padx=20, pady=8,
            command=self._revert_all,
        ).pack(side="left", padx=4)

        tk.Label(
            bar,
            text="Requires Administrator • Reboot may be needed for some changes",
            font=("Segoe UI", 8), bg=PANEL, fg=TEXT_DIM,
        ).pack(side="right", padx=16)

        # Store reference to inner frame to iterate rows later
        self._category_frames: list[CategoryFrame] = [
            w for w in inner.winfo_children() if isinstance(w, CategoryFrame)
        ]

    def _on_toggle(self, key: str, active: bool):
        self._active_count += 1 if active else -1
        self.status_badge.config(text=f"{self._active_count} active")

    def _iter_rows(self):
        for cf in self._category_frames:
            yield from cf.rows.values()

    def _apply_all(self):
        for row in self._iter_rows():
            if not row.active and not row.busy:
                row._click()

    def _revert_all(self):
        for row in self._iter_rows():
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
