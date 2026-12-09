import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
import requests

# ============================================================
GITHUB_USER = "eendychan"
GITHUB_REPO = "MibandaModLoader"
BRANCH = "main"
APP_VERSION = "1.0.0"
# ============================================================

API_BASE = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/contents"

# ---- Палитра из huEVO clicker ----
BG         = "#121214"
SURFACE    = "#1a1b1e"
SURFACE_HOV= "#222327"
BORDER     = "#2c2d32"
TEXT       = "#f4f4f5"
TEXT_MUTED = "#71717a"
ACCENT     = "#6366f1"
ACCENT_HOV = "#4f46e5"
GREEN_COL  = "#3c763d"
RED_COL    = "#E0262B"
YELLOW     = "#f59e0b"

FONT_TITLE = ("Segoe UI", 9, "bold")
FONT_BODY  = ("Segoe UI", 9)
FONT_MONO  = ("Consolas", 9)
FONT_TINY  = ("Segoe UI", 8)

ctk.set_appearance_mode("dark")


class MibandaModLoader(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"MibandaModLoader v{APP_VERSION}")
        self.geometry("300x300")
        self.resizable(False, False)
        self.configure(fg_color=BG)

        self.mod_path = ""
        self._build_ui()

    # ------------------------------------------------------
    def _build_ui(self):
        # Заголовок
        header = ctk.CTkFrame(self, fg_color=BG, height=28)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="Mibanda Mod Loader", text_color=TEXT_MUTED,
                     font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold")
                     ).pack(side="left", padx=10)

        main = ctk.CTkFrame(self, fg_color=BG)
        main.pack(fill="both", expand=True, padx=12, pady=(2, 10))

        # 1. Папка с модами
        ctk.CTkLabel(main, text="Папка с модами", text_color=TEXT_MUTED,
                     font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
                     anchor="w").pack(fill="x", pady=(0, 2))

        self.path_label = ctk.CTkLabel(
            main, text="Не выбрана", text_color=TEXT_MUTED,
            font=ctk.CTkFont(family="Consolas", size=9),
            anchor="w", justify="left", wraplength=270
        )
        self.path_label.pack(fill="x", pady=(0, 4))

        self.btn_choose = ctk.CTkButton(
            main, text="Выбрать папку", height=28, corner_radius=6,
            fg_color=SURFACE, hover_color=SURFACE_HOV,
            text_color=TEXT, border_width=1, border_color=BORDER,
            font=ctk.CTkFont(family="Segoe UI", size=9),
            command=self._choose_folder
        )
        self.btn_choose.pack(fill="x", pady=(0, 8))

        # 2. Строка "Скачать новые": маленькая перезагрузка слева + основная кнопка
        row_recent = ctk.CTkFrame(main, fg_color=BG)
        row_recent.pack(fill="x", pady=(0, 2))

        self.btn_refresh = ctk.CTkButton(
            row_recent, text="⟳", width=30, height=30, corner_radius=6,
            fg_color=SURFACE, hover_color=SURFACE_HOV,
            text_color=TEXT_MUTED, border_width=1, border_color=BORDER,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            command=self._check_recent
        )
        self.btn_refresh.pack(side="left", padx=(0, 6))

        self.btn_download_recent = ctk.CTkButton(
            row_recent, text="Скачать новые", height=30, corner_radius=6,
            fg_color=YELLOW, hover_color="#d97706",
            text_color="#1a1b1e",
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            command=self._download_recent
        )
        self.btn_download_recent.pack(side="left", fill="x", expand=True)

        self.recent_status = ctk.CTkLabel(
            main, text="", text_color=TEXT_MUTED,
            font=ctk.CTkFont(family="Segoe UI", size=8),
            anchor="w"
        )
        self.recent_status.pack(fill="x", pady=(2, 8))

        # 3. Полная сборка — стиль как у основных кнопок huEVO
        self.btn_download_full = ctk.CTkButton(
            main, text="Скачать сборку", height=32, corner_radius=6,
            fg_color=SURFACE, hover_color=SURFACE_HOV,
            text_color=TEXT, border_width=1, border_color=BORDER,
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            command=self._download_full
        )
        self.btn_download_full.pack(fill="x", pady=(0, 4))

        # Подпись снизу как в huEVO
        ctk.CTkLabel(main, text="recent · full_pack", text_color=TEXT_MUTED,
                     font=ctk.CTkFont(family="Segoe UI", size=8)
                     ).pack(side="bottom", pady=(6, 0))

    # ------------------------------------------------------
    def _choose_folder(self):
        path = filedialog.askdirectory(title="Выберите папку для модов")
        if path:
            self.mod_path = path
            self.path_label.configure(text=path, text_color=TEXT)
            self._check_recent()

    def _fetch_remote_list(self, folder):
        url = f"{API_BASE}/{folder}?ref={BRANCH}"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                return [i["name"] for i in r.json() if i["type"] == "file"]
        except Exception:
            pass
        return []

    def _fetch_remote_files_with_urls(self, folder):
        url = f"{API_BASE}/{folder}?ref={BRANCH}"
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return [(i["name"], i["download_url"]) for i in r.json()
                if i["type"] == "file" and i.get("download_url")]

    def _check_recent(self):
        if not self.mod_path:
            self.recent_status.configure(text="Сначала выберите папку", text_color=RED_COL)
            return

        remote = self._fetch_remote_list("recent")
        if not remote:
            self.recent_status.configure(text="В recent нет файлов", text_color=TEXT_MUTED)
            self.btn_download_recent.configure(text="Скачать новые", fg_color=YELLOW,
                                               hover_color="#d97706", text_color="#1a1b1e")
            return

        local = set(os.listdir(self.mod_path))
        missing = [f for f in remote if f not in local]

        if missing:
            self.btn_download_recent.configure(
                text="!  Скачать новые", fg_color=YELLOW,
                hover_color="#d97706", text_color="#1a1b1e")
            self.recent_status.configure(
                text=f"Не хватает модов: {len(missing)}", text_color=YELLOW)
        else:
            self.btn_download_recent.configure(
                text="✓  Скачать новые", fg_color=GREEN_COL,
                hover_color="#2b552c", text_color="#ffffff")
            self.recent_status.configure(
                text="Все новые моды уже на месте", text_color="#4ade80")

    def _download_recent(self):
        self._start_download("recent", "Скачивание новых модов...")

    def _download_full(self):
        self._start_download("full_pack", "Скачивание полной сборки...")

    def _start_download(self, folder, title):
        if not self.mod_path:
            messagebox.showwarning("Ошибка", "Сначала выберите папку")
            return
        threading.Thread(target=self._do_download, args=(folder, title), daemon=True).start()

    def _do_download(self, folder, title):
        try:
            files = self._fetch_remote_files_with_urls(folder)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Ошибка", f"Не удалось получить список: {e}"))
            return

        count = 0
        for name, url in files:
            try:
                resp = requests.get(url, timeout=60)
                resp.raise_for_status()
                with open(os.path.join(self.mod_path, name), "wb") as f:
                    f.write(resp.content)
                count += 1
            except Exception:
                continue

        self.after(0, lambda: (messagebox.showinfo(title, f"Скачано файлов: {count}"),
                               self._check_recent()))


if __name__ == "__main__":
    MibandaModLoader().mainloop()
