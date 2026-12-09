import tkinter as tk
from tkinter import filedialog, messagebox
import os
import threading
import requests

# ============================================================
# ⚠️ ЗАМЕНИТЕ ЭТИ ДВА ЗНАЧЕНИЯ НА ВАШИ ДАННЫЕ GITHUB
# ============================================================
GITHUB_USER = "ВАШ_ЛОГИН"          # например "mibanda"
GITHUB_REPO = "MibandaModLoader"   # название репозитория
BRANCH = "main"                     # ветка, куда вы загружаете файлы (main или master)
# ============================================================

API_BASE = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/contents"

class MibandaModLoader:
    def __init__(self, root):
        self.root = root
        self.root.title("MibandaModLoader")
        self.root.geometry("360x220")
        self.root.resizable(False, False)

        self.mod_path = ""
        self._build_ui()

    def _build_ui(self):
        # 1. Выбор папки
        tk.Label(self.root, text="Папка с модами", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
        self.path_label = tk.Label(self.root, text="Не выбрана", fg="gray", anchor="w", wraplength=340, justify="left")
        self.path_label.pack(fill="x", padx=10)
        tk.Button(self.root, text="Выбрать папку", command=self._choose_folder).pack(fill="x", padx=10, pady=(2, 8))

        # 2. Строка "Скачать новые": маленькая кнопка перезагрузки слева + основная кнопка
        frame_recent = tk.Frame(self.root)
        frame_recent.pack(fill="x", padx=10, pady=4)

        self.btn_refresh = tk.Button(frame_recent, text="⟳", width=3, command=self._check_recent)
        self.btn_refresh.pack(side="left", padx=(0, 4))

        self.btn_download_recent = tk.Button(frame_recent, text="Скачать новые", bg="#f0c040", activebackground="#e0b030")
        self.btn_download_recent.pack(side="left", fill="x", expand=True)

        self.recent_status = tk.Label(self.root, text="", fg="gray", anchor="w")
        self.recent_status.pack(fill="x", padx=10)

        # 3. Полная сборка
        tk.Button(self.root, text="Скачать сборку", command=self._download_full, bg="#e0e0e0").pack(fill="x", padx=10, pady=(10, 10))

    def _choose_folder(self):
        path = filedialog.askdirectory(title="Выберите папку для модов")
        if path:
            self.mod_path = path
            self.path_label.config(text=path, fg="black")
            self._check_recent()  # 自动检查一次

    def _fetch_remote_list(self, folder):
        """Возвращает список имён файлов в указанной папке GitHub."""
        url = f"{API_BASE}/{folder}?ref={BRANCH}"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                return [item["name"] for item in r.json() if item["type"] == "file"]
            return []
        except Exception:
            return []

    def _fetch_remote_files_with_urls(self, folder):
        """Возвращает список кортежей (имя, download_url)."""
        url = f"{API_BASE}/{folder}?ref={BRANCH}"
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        result = []
        for item in r.json():
            if item["type"] == "file" and item.get("download_url"):
                result.append((item["name"], item["download_url"]))
        return result

    def _check_recent(self):
        if not self.mod_path:
            self.recent_status.config(text="Сначала выберите папку", fg="red")
            return

        remote_files = self._fetch_remote_list("recent")
        if not remote_files:
            self.recent_status.config(text="В recent нет файлов", fg="gray")
            self.btn_download_recent.config(text="Скачать новые", bg="#f0c040", activebackground="#e0b030")
            return

        local_files = set(os.listdir(self.mod_path))
        missing = [f for f in remote_files if f not in local_files]

        if missing:
            self.btn_download_recent.config(text="!  Скачать новые", bg="#f0c040", activebackground="#e0b030")
            self.recent_status.config(text=f"Не хватает модов: {len(missing)}", fg="#b08000")
        else:
            self.btn_download_recent.config(text="✓  Скачать новые", bg="#4caf50", activebackground="#43a047", fg="white")
            self.recent_status.config(text="Все новые моды уже на месте", fg="green")

    def _download_full(self):
        if not self.mod_path:
            messagebox.showwarning("Ошибка", "Сначала выберите папку")
            return
        threading.Thread(target=self._do_download, args=("full_pack", "Скачивание полной сборки..."), daemon=True).start()

    def _do_download(self, folder, title):
        try:
            files = self._fetch_remote_files_with_urls(folder)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Не удалось получить список: {e}"))
            return

        count = 0
        for name, dl_url in files:
            try:
                resp = requests.get(dl_url, timeout=60)
                resp.raise_for_status()
                dest = os.path.join(self.mod_path, name)
                with open(dest, "wb") as f:
                    f.write(resp.content)
                count += 1
            except Exception:
                continue

        def done():
            messagebox.showinfo(title, f"Скачано файлов: {count}")
            self._check_recent()

        self.root.after(0, done)

    # Привязка кнопки "Скачать новые" к действию докачки
    def _bind_download_recent(self):
        if not self.mod_path:
            messagebox.showwarning("Ошибка", "Сначала выберите папку")
            return
        threading.Thread(target=self._do_download, args=("recent", "Скачивание новых модов..."), daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = MibandaModLoader(root)
    # Привязываем кнопку "Скачать новые" после создания экземпляра
    app.btn_download_recent.config(command=app._bind_download_recent)
    root.mainloop()
