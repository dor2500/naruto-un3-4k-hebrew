import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
import requests
from PIL import Image

from pcsx2_config import write_pcsx2_config

APP_TITLE = "נארוטו: אולטימייט נינג'ה 3 — מהדורת 4K בעברית"
PCSX2_RELEASE_URL = "https://github.com/PCSX2/pcsx2/releases/download/v2.8.2/pcsx2-v2.8.2-windows-x64-Qt.7z"
SEVEN_ZR_URL = "https://www.7-zip.org/a/7zr.exe"


def resource_path(rel_path: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)


def app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class NarutoLauncherApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title(APP_TITLE)
        self.geometry("960x720")
        self.minsize(900, 680)
        self.configure(fg_color="#0e101c")

        ico = resource_path(os.path.join("assets", "app.ico"))
        if os.path.exists(ico):
            try:
                self.iconbitmap(ico)
            except Exception:
                pass

        self.base_dir = app_dir()
        self.pcsx2_dir = os.path.join(self.base_dir, "pcsx2")
        self.settings_file = os.path.join(self.base_dir, "launcher_settings.json")
        self.settings = self._load_settings()

        self._build_ui()
        self._refresh_status()

    def _load_settings(self) -> dict:
        default = {
            "iso_path": self._find_default_iso(),
            "resolution": "4K Ultra HD (2160p - 6x)",
            "input_mode": "מקלדת ועכבר (Keyboard & Mouse)",
            "widescreen": True,
            "unlock_all": True,
            "fullscreen": True,
        }
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                default.update(saved)
            except Exception:
                pass
        return default

    def _save_settings(self):
        data = {
            "iso_path": self.iso_var.get().strip(),
            "resolution": self.res_var.get(),
            "input_mode": self.input_var.get(),
            "widescreen": self.widescreen_var.get(),
            "unlock_all": self.unlock_var.get(),
            "fullscreen": self.fullscreen_var.get(),
        }
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _find_default_iso(self) -> str:
        candidates = [
            os.path.join(self.base_dir, "Naruto - Ultimate Ninja 3 (USA).iso"),
            os.path.join(self.base_dir, "games", "Naruto - Ultimate Ninja 3 (USA).iso"),
            os.path.join(os.path.expanduser("~"), "Desktop", "Naruto - Ultimate Ninja 3 (USA)", "Naruto - Ultimate Ninja 3 (USA).iso"),
            os.path.join(os.path.expanduser("~"), "Desktop", "Naruto - Ultimate Ninja 3 (USA).iso"),
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return ""

    def _find_pcsx2_exe(self) -> str:
        local = os.path.join(self.pcsx2_dir, "pcsx2-qt.exe")
        if os.path.exists(local):
            return local
        prog = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "PCSX2", "pcsx2-qt.exe")
        if os.path.exists(prog):
            return prog
        return ""

    def _has_bios(self) -> bool:
        bios_dir = os.path.join(self.pcsx2_dir, "bios")
        if not os.path.isdir(bios_dir):
            return False
        for name in os.listdir(bios_dir):
            if name.lower().endswith((".bin", ".rom", ".mec", ".nvm")):
                return True
        return False

    def _build_ui(self):
        # Top Banner
        banner_path = resource_path(os.path.join("assets", "banner.png"))
        if os.path.exists(banner_path):
            pil_img = Image.open(banner_path)
            self.banner_ctk = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(920, 195))
            banner_lbl = ctk.CTkLabel(self, image=self.banner_ctk, text="")
            banner_lbl.pack(padx=20, pady=(14, 8))

        # Tabs
        self.tabs = ctk.CTkTabview(
            self,
            fg_color="#151829",
            segmented_button_fg_color="#1d2238",
            segmented_button_selected_color="#ff6a00",
            segmented_button_selected_hover_color="#e05a00",
            segmented_button_unselected_color="#1d2238",
        )
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.tab_play = self.tabs.add("הפעלת המשחק (4K)")
        self.tab_controls = self.tabs.add("מקלדת ועכבר")
        self.tab_chars = self.tabs.add("42 דמויות ועברית")

        self._build_play_tab()
        self._build_controls_tab()
        self._build_chars_tab()

    def _build_play_tab(self):
        frame = self.tab_play
        frame.grid_columnconfigure(0, weight=1)

        # ISO Row
        iso_card = ctk.CTkFrame(frame, fg_color="#1c2136", corner_radius=12)
        iso_card.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(iso_card, text=":קובץ המשחק (ISO)", font=("Segoe UI", 14, "bold"), text_color="#ff9933").pack(
            anchor="e", padx=14, pady=(10, 4)
        )
        row = ctk.CTkFrame(iso_card, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(0, 12))

        self.iso_var = tk.StringVar(value=self.settings.get("iso_path", ""))
        self.iso_entry = ctk.CTkEntry(row, textvariable=self.iso_var, height=36, font=("Segoe UI", 12))
        self.iso_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            row, text="בחר קובץ ISO...", width=140, height=36, fg_color="#2a3252", hover_color="#38436e", command=self._browse_iso
        ).pack(side="right")

        # Settings Grid
        opts_card = ctk.CTkFrame(frame, fg_color="#1c2136", corner_radius=12)
        opts_card.pack(fill="x", padx=16, pady=8)
        opts_card.grid_columnconfigure((0, 1), weight=1)

        # Resolution
        ctk.CTkLabel(opts_card, text=":רזולוציית תצוגה", font=("Segoe UI", 13, "bold")).grid(row=0, column=1, sticky="e", padx=16, pady=(12, 4))
        self.res_var = tk.StringVar(value=self.settings["resolution"])
        ctk.CTkOptionMenu(
            opts_card,
            variable=self.res_var,
            values=["4K Ultra HD (2160p - 6x)", "2K QHD (1440p - 4x)", "Full HD (1080p - 3x)"],
            width=260,
            fg_color="#252c47",
            button_color="#ff6a00",
            button_hover_color="#e05a00",
        ).grid(row=1, column=1, sticky="e", padx=16, pady=(0, 10))

        # Input Mode
        ctk.CTkLabel(opts_card, text=":מצב שליטה", font=("Segoe UI", 13, "bold")).grid(row=0, column=0, sticky="e", padx=16, pady=(12, 4))
        self.input_var = tk.StringVar(value=self.settings["input_mode"])
        ctk.CTkOptionMenu(
            opts_card,
            variable=self.input_var,
            values=["מקלדת ועכבר (Keyboard & Mouse)", "מקלדת בלבד (Keyboard Only)", "שלט (Controller)"],
            width=260,
            fg_color="#252c47",
            button_color="#ff6a00",
            button_hover_color="#e05a00",
        ).grid(row=1, column=0, sticky="e", padx=16, pady=(0, 10))

        # Checkboxes
        chk_row = ctk.CTkFrame(opts_card, fg_color="transparent")
        chk_row.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(4, 14))

        self.widescreen_var = tk.BooleanVar(value=self.settings["widescreen"])
        self.unlock_var = tk.BooleanVar(value=self.settings["unlock_all"])
        self.fullscreen_var = tk.BooleanVar(value=self.settings["fullscreen"])

        ctk.CTkCheckBox(chk_row, text="מסך רחב 16:9", variable=self.widescreen_var, fg_color="#ff6a00").pack(side="right", padx=14)
        ctk.CTkCheckBox(chk_row, text="פתח את כל 42 הדמויות", variable=self.unlock_var, fg_color="#ff6a00").pack(side="right", padx=14)
        ctk.CTkCheckBox(chk_row, text="מסך מלא (Fullscreen)", variable=self.fullscreen_var, fg_color="#ff6a00").pack(side="right", padx=14)

        # Status + Setup Row
        status_card = ctk.CTkFrame(frame, fg_color="#1c2136", corner_radius=12)
        status_card.pack(fill="x", padx=16, pady=8)

        self.status_lbl = ctk.CTkLabel(status_card, text="בודק רכיבים...", font=("Segoe UI", 13), justify="right")
        self.status_lbl.pack(side="right", padx=16, pady=12)

        btn_box = ctk.CTkFrame(status_card, fg_color="transparent")
        btn_box.pack(side="left", padx=12, pady=10)

        self.dl_pcsx2_btn = ctk.CTkButton(
            btn_box, text="הורד והתקן PCSX2 4K", width=180, height=34, fg_color="#2b6cb0", hover_color="#2c5282", command=self._download_pcsx2
        )
        self.dl_pcsx2_btn.pack(side="left", padx=6)

        ctk.CTkButton(
            btn_box, text="פתח תיקיית BIOS", width=140, height=34, fg_color="#2a3252", hover_color="#38436e", command=self._open_bios_dir
        ).pack(side="left", padx=6)

        self.progress = ctk.CTkProgressBar(frame, height=10, progress_color="#ff6a00")
        self.progress.set(0)
        self.progress.pack(fill="x", padx=16, pady=(4, 8))

        # Big Launch Button
        self.launch_btn = ctk.CTkButton(
            frame,
            text="הפעל את המשחק ב-4K",
            height=52,
            font=("Segoe UI", 20, "bold"),
            fg_color="#ff6a00",
            hover_color="#e05a00",
            corner_radius=12,
            command=self._launch_game,
        )
        self.launch_btn.pack(fill="x", padx=16, pady=(4, 12))

    def _build_controls_tab(self):
        ctrl_path = resource_path(os.path.join("assets", "controls_map.png"))
        if os.path.exists(ctrl_path):
            pil_img = Image.open(ctrl_path)
            self.ctrl_ctk = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(840, 440))
            ctk.CTkLabel(self.tab_controls, image=self.ctrl_ctk, text="").pack(pady=10)

    def _build_chars_tab(self):
        box = ctk.CTkTextbox(self.tab_chars, font=("Segoe UI", 14), fg_color="#1c2136", text_color="#e6ecff", wrap="word")
        box.pack(fill="both", expand=True, padx=16, pady=16)
        info = (
            "פתיחת כל 42 הדמויות במשחק (Naruto: Ultimate Ninja 3)\n"
            "====================================================\n\n"
            "1. פתיחה אוטומטית (מומלץ):\n"
            "   סמן 'פתח את כל 42 הדמויות' במסך הראשי. הלאנצ'ר יוצר קובץ צ'יט (SLUS-21727_EE3737A4.pnach)\n"
            "   שפותח את כל הדמויות במצב קרב (Duel/VS) ובמצב משימות מההפעלה הראשונה.\n\n"
            "2. קוד סודי מובנה של המשחק (בתפריט הראשי):\n"
            "   החזק R1 + R2 (Shift + Q) ולחץ: Square, Triangle, Square, Triangle\n"
            "   לאחר מכן החזק L1 + L2 (1 + 2) ולחץ: ימינה, למעלה, ימינה, למעלה\n"
            "   ולבסוף לחץ L3 + R3 (F1 + F2) יחד.\n\n"
            "3. תרגום וטקסטורות HD בעברית:\n"
            "   הלאנצ'ר מפעיל אוטומטית את תמיכת LoadTextureReplacements ב-PCSX2 בתיקייה:\n"
            "   pcsx2/textures/SLUS-21727/replacements/\n"
            "   תוכל להוסיף לשם קבצי PNG מתורגמים לשיפור ממשק המשחק ב-4K.\n"
        )
        box.insert("1.0", info)
        box.configure(state="disabled")

    def _browse_iso(self):
        path = filedialog.askopenfilename(
            title="בחר קובץ ISO של Naruto: Ultimate Ninja 3",
            filetypes=[("PS2 ISO / CHD", "*.iso *.chd *.cso"), ("All Files", "*.*")],
        )
        if path:
            self.iso_var.set(path)
            self._save_settings()
            self._refresh_status()

    def _open_bios_dir(self):
        bios_dir = os.path.join(self.pcsx2_dir, "bios")
        os.makedirs(bios_dir, exist_ok=True)
        os.startfile(bios_dir)

    def _refresh_status(self):
        iso_ok = os.path.exists(self.iso_var.get().strip())
        pcsx2_ok = bool(self._find_pcsx2_exe())
        bios_ok = self._has_bios()

        parts = [
            f"{'✔' if iso_ok else '✖'} קובץ ISO",
            f"{'✔' if pcsx2_ok else '✖'} אמולטור PCSX2",
            f"{'✔' if bios_ok else '⚠'} קובץ PS2 BIOS (נדרש להפעלה)",
        ]
        self.status_lbl.configure(text="   |   ".join(parts))
        if pcsx2_ok:
            self.dl_pcsx2_btn.configure(text="עדכן / התקן מחדש PCSX2")

    def _download_pcsx2(self):
        self.dl_pcsx2_btn.configure(state="disabled", text="מוריד PCSX2...")
        threading.Thread(target=self._download_pcsx2_worker, daemon=True).start()

    def _download_pcsx2_worker(self):
        try:
            os.makedirs(self.pcsx2_dir, exist_ok=True)
            archive_path = os.path.join(self.pcsx2_dir, "pcsx2.7z")

            with requests.get(PCSX2_RELEASE_URL, stream=True, timeout=30) as r:
                r.raise_for_status()
                total = int(r.headers.get("content-length", 0))
                done = 0
                with open(archive_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1024 * 128):
                        if chunk:
                            f.write(chunk)
                            done += len(chunk)
                            if total > 0:
                                self.after(0, lambda p=done / total: self.progress.set(p * 0.8))

            self.after(0, lambda: self.dl_pcsx2_btn.configure(text="מחלץ קבצים..."))

            seven_z = r"C:\Program Files\7-Zip\7z.exe"
            if not os.path.exists(seven_z):
                seven_z = os.path.join(self.pcsx2_dir, "7zr.exe")
                if not os.path.exists(seven_z):
                    r2 = requests.get(SEVEN_ZR_URL, timeout=30)
                    r2.raise_for_status()
                    with open(seven_z, "wb") as f:
                        f.write(r2.content)

            subprocess.run([seven_z, "x", archive_path, f"-o{self.pcsx2_dir}", "-y"], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
            if os.path.exists(archive_path):
                os.remove(archive_path)

            self.after(0, lambda: self.progress.set(1.0))
            self.after(0, self._refresh_status)
            self.after(0, lambda: messagebox.showinfo("הושלם", "PCSX2 4K הותקן בהצלחה!\nאל תשכח להניח קובץ PS2 BIOS בתיקיית pcsx2/bios."))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("שגיאה", f"התקנת PCSX2 נכשלה:\n{e}"))
        finally:
            self.after(0, lambda: self.dl_pcsx2_btn.configure(state="normal", text="הורד והתקן PCSX2 4K"))

    def _launch_game(self):
        iso_path = self.iso_var.get().strip()
        if not iso_path or not os.path.exists(iso_path):
            messagebox.showwarning("חסר קובץ ISO", "אנא בחר את קובץ ה-ISO של Naruto - Ultimate Ninja 3.")
            return

        pcsx2_exe = self._find_pcsx2_exe()
        if not pcsx2_exe:
            messagebox.showwarning("חסר PCSX2", "PCSX2 לא נמצא. לחץ על 'הורד והתקן PCSX2 4K' תחילה.")
            return

        if not self._has_bios():
            res = messagebox.askyesno(
                "חסר קובץ BIOS",
                "לא נמצא קובץ PS2 BIOS בתיקיית pcsx2/bios.\nהאם לפתוח את תיקיית ה-BIOS עכשיו כדי להוסיף קובץ BIOS?",
            )
            if res:
                self._open_bios_dir()
            return

        res_map = {
            "4K Ultra HD (2160p - 6x)": 6,
            "2K QHD (1440p - 4x)": 4,
            "Full HD (1080p - 3x)": 3,
        }
        upscale = res_map.get(self.res_var.get(), 6)
        sel_input = self.input_var.get()
        if "מקלדת ועכבר" in sel_input:
            input_mode = "keyboard_mouse"
        elif "מקלדת בלבד" in sel_input:
            input_mode = "keyboard_only"
        else:
            input_mode = "controller"

        self._save_settings()
        write_pcsx2_config(
            pcsx2_dir=os.path.dirname(pcsx2_exe),
            upscale_multiplier=upscale,
            input_mode=input_mode,
            widescreen=self.widescreen_var.get(),
            unlock_all=self.unlock_var.get(),
            fullscreen=self.fullscreen_var.get(),
        )

        cmd = [pcsx2_exe]
        if self.fullscreen_var.get():
            cmd.append("-fullscreen")
        cmd.extend(["--", iso_path])
        subprocess.Popen(cmd, cwd=os.path.dirname(pcsx2_exe))


if __name__ == "__main__":
    app = NarutoLauncherApp()
    app.mainloop()
