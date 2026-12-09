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

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MibandaModLoader(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"MibandaModLoader v{APP_VERSION}")
        self.geometry("380x260")
        self.resizable(False, False)

        self.mod_path = ""
        self._build_ui()

    def _build_ui(self):
        # Заголовок
        title = ctk.CTkLabel(self, text="Mibanda Mod Loader",
                             font=ctk.CTkFont(size=16, weight="bold"))
        title.pack(pady=(14, 2))

        # 1. Папка с модами
        ctk.CTkLabel(self, text="Папка с модами", anchor="w",
                     font=ctk.CTkFont(size=12, weight="bold")).pack(fill="x", padx=16, pady=(10, 0))
        self.path_label = ctk.CTkLabel(self, text="Не выбрана", anchor="w",
                                       text_color="gray", font=ctk.CTkFont(size=11))
        self.path_label.pack(fill="x", padx=16)

        ctk.CTkButton(self, text="Выбрать папку", height=30, corner_radius=8,
                      command=self._choose_folder).pack(fill="x", padx=16, pady=(6, 10))

        # 2. Recent
        frame_recent = ctk.CTkFrame(self, fg_color="transparent")
        frame_recent.pack(fill="x", padx=16)

        self.btn_refresh = ctk.CTkButton(frame_recent, text="⟳", width=34, height=34,
                                         corner_radius=8, command=self._check_recent)
        self.btn_refresh.pack(side="left", padx=(0, 6))

        self.btn_download_recent = ctk.CTkButton(frame_recent, text="Скачать новые",
                                                 height=34, corner_radius=8,
                                                 fg_color="#c9a227", hover_color="#b08f1f",
                                                 command=self._download_recent)
        self.btn_download_recent.pack(side="left", fill="x", expand=True)

        self.recent_status = ctk.CTkLabel(self, text="", anchor="w",
                                          font=ctk.CTkFont(size=11))
        self.recent_status.pack(fill="x", padx=16, pady=(4, 0))

        # 3. Полная сборка
        ctk.CTkButton(self, text="Скачать сборку", height=36, corner_radius=8,
                      fg_color="#3a3a3a", hover_color="#4a4a4a",
                      command=self._download_full).pack(fill="x", padx=16, pady=(14, 16))

    def _choose_folder(self):
        path = filedialog.askdirectory(title="Выберите папку для модов")
        if path:
            self.mod_path = path
            self.path_label.configure(text=path, text_color="white")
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
            self.recent_status.configure(text="Сначала выберите папку", text_color="red")
            return

        remote = self._fetch_remote_list("recent")
        if not remote:
            self.recent_status.configure(text="В recent нет файлов", text_color="gray")
            self.btn_download_recent.configure(text="Скачать новые", fg_color="#c9a227",
                                               hover_color="#b08f1f", text_color="white")
            return

        local = set(os.listdir(self.mod_path))
        missing = [f for f in remote if f not in local]

        if missing:
            self.btn_download_recent.configure(text="!  Скачать новые", fg_color="#c9a227",
                                               hover_color="#b08f1f", text_color="black")
            self.recent_status.configure(text=f"Не хватает модов: {len(missing)}", text_color="#e0c060")
        else:
            self.btn_download_recent.configure(text="✓  Скачать новые", fg_color="#2e9e5b",
                                               hover_color="#268a4e", text_color="white")
            self.recent_status.configure(text="Все новые моды уже на месте", text_color="#5fd08a")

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
