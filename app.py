import json
import os
import queue
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import wave
from pathlib import Path

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageOps, ImageTk


APP_TITLE = "3DS Packaging Studio"


def get_session_file() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).with_name("session.json")
    return Path(__file__).with_name("session.json")


SESSION_FILE = get_session_file()
COMMON_TOOL_DIRS = [
    Path("C:/devkitPro/tools/bin"),
    Path("C:/Program Files/3DS Tools"),
    Path("C:/Program Files (x86)/HackingToolkit9DS"),
    Path("C:/3ds"),
]

TRANSLATIONS = {
    "tr": {
        "app_title": APP_TITLE,
        "browse": "Sec",
        "save_file": "Dosya kaydet",
        "open_file": "Dosya sec",
        "no_preview": "Onizleme yok",
        "language": "Dil",
        "tool_paths": "Arac Yollari",
        "project_info": "Proje Bilgileri",
        "build_inputs": "Build Girdileri",
        "asset_tools": "Icon ve Banner Uretimi",
        "image_resizer": "Image Resizer",
        "preview": "Onizleme",
        "command_preview": "Komut Onizleme",
        "log": "Log",
        "mode": "Mod",
        "output": "Cikti",
        "title_id": "Title ID",
        "version": "Version",
        "short_title": "Kisa Baslik",
        "long_title": "Uzun Baslik",
        "publisher": "Publisher",
        "product_code": "Product Code",
        "process_name": "Process Name",
        "regions": "Regions",
        "flags": "Flags",
        "read_from_file": "Dosyadan Oku",
        "random": "Random",
        "trim_process": "8 Karaktere Indir",
        "silent_wav": "Sessiz WAV Uret",
        "generate_smdh": "SMDH Uret",
        "generate_banner": "Banner Uret",
        "resize": "Resize Et",
        "copy_to_icon": "Icona Kopyala",
        "copy_to_banner": "Bannera Kopyala",
        "icon_preset": "Icon 48x48",
        "banner_preset": "Banner 256x128",
        "copy_command": "Komutu Kopyala",
        "build_package": "Build Paket",
        "width": "Genislik",
        "height": "Yukseklik",
        "resize_mode": "Mod",
        "icon_source": "Icon PNG/JPG",
        "smdh_output": "SMDH Cikti",
        "banner_source": "Banner PNG",
        "banner_audio": "Banner WAV",
        "banner_output": "Banner Cikti",
        "resize_source": "Kaynak Resim",
        "resize_output": "Resized Cikti",
        "input_3dsx": "3DSX",
        "settings_rsf": "Settings / RSF",
        "elf": "ELF",
        "rsf": "RSF",
        "smdh": "SMDH",
        "banner": "Banner",
        "ready": "Hazir",
        "running": "Build calisiyor...",
        "completed": "Build tamamlandi",
        "failed": "Build basarisiz",
        "error": "Hata",
        "studio_started": "Studio basladi. Arac yollarini kontrol edip direkt uretime gecebilirsin.\n",
        "title_source_missing": "TitleID okunacak RSF/settings secilmedi",
        "title_source_not_found": "TitleID kaynagi bulunamadi",
        "title_read_error": "TitleID dosyasi okunamadi",
        "title_read_ok": "TitleID dosyadan okundu",
        "title_not_found": "Dosyada TitleID bulunamadi",
        "random_title_ready": "Random TitleID hazir",
        "process_fixed": "Process Name duzeltildi",
        "preset_selected": "Preset secildi: {width}x{height}",
        "image_ready": "Resim hazir",
        "copied_icon": "Resizer resmi icon alanina kopyalandi",
        "copied_banner": "Resizer resmi banner alanina kopyalandi",
        "silent_wav_ready": "Sessiz WAV hazir",
        "smdh_ready": "SMDH hazir",
        "banner_ready": "Banner hazir",
        "command_copied": "Komut panoya kopyalandi",
        "command_none": "Kopyalanacak komut yok.",
        "preview_waiting": "Gerekli dosyalari secince komutlar burada gorunecek.",
        "build_fields_missing": "Gerekli build alanlari eksik.",
        "process_too_long": "Process Name en fazla 8 karakter olabilir. Ornek: hbapp, cybercam",
        "use_elf_mode": "Bu settings dosyasi makerom RSF tipinde. Bu proje icin ELF modunu kullan.",
        "tool_not_found": "Arac bulunamadi: {path}",
        "file_not_found": "Dosya bulunamadi: {path}",
        "build_running_already": "Su anda baska bir build calisiyor.",
        "new_build": "=== Yeni Paketleme ===",
        "step": "[Adim {current}/{total}] {command}",
        "command_failed": "Komut basarisiz oldu. Exit code: {code}",
        "resize_source_missing": "Resize icin kaynak resim secilmedi.",
        "resize_output_missing": "Resize cikti yolu secilmedi.",
        "resize_invalid_size": "Genislik ve yukseklik pozitif sayi olmali.",
        "resize_failed": "Resize basarisiz: {error}",
        "audio_must_be_wav": "Banner sesi WAV olmali.",
        "save_silent_wav": "Sessiz WAV kaydet",
        "smdhtool_missing": "smdhtool bulunamadi.",
        "icon_missing": "Icon resmi secilmedi.",
        "smdh_output_missing": "SMDH cikti yolu secilmedi.",
        "smdh_failed": "SMDH uretimi basarisiz.",
        "bannertool_missing": "bannertool bulunamadi.",
        "banner_image_missing": "Banner resmi secilmedi.",
        "banner_output_missing": "Banner cikti yolu secilmedi.",
        "banner_failed": "Banner uretimi basarisiz.",
        "status_build_error": "Build hatasi",
        "title_loaded_log": "TitleID dosyadan okundu: {title_id} <- {path}\n",
        "title_missing_log": "TitleID bulunamadi: {path}\n",
        "random_title_log": "Random TitleID olusturuldu: {title_id}\n",
        "process_fixed_log": "Process Name duzeltildi: {value}\n",
        "resize_log": "Resim boyutlandirildi: {source} -> {output} ({width}x{height}, {mode})\n",
        "silent_wav_log": "Sessiz WAV olusturuldu: {path}\n",
        "smdh_log": "SMDH uretildi: {path}\n",
        "banner_log": "Banner uretildi: {path}\n",
        "icon_title": "Icon",
        "banner_title": "Banner",
    },
    "en": {
        "app_title": APP_TITLE,
        "browse": "Browse",
        "save_file": "Save file",
        "open_file": "Open file",
        "no_preview": "No preview",
        "language": "Language",
        "tool_paths": "Tool Paths",
        "project_info": "Project Settings",
        "build_inputs": "Build Inputs",
        "asset_tools": "Icon and Banner Tools",
        "image_resizer": "Image Resizer",
        "preview": "Preview",
        "command_preview": "Command Preview",
        "log": "Log",
        "mode": "Mode",
        "output": "Output",
        "title_id": "Title ID",
        "version": "Version",
        "short_title": "Short Title",
        "long_title": "Long Title",
        "publisher": "Publisher",
        "product_code": "Product Code",
        "process_name": "Process Name",
        "regions": "Regions",
        "flags": "Flags",
        "read_from_file": "Read File",
        "random": "Random",
        "trim_process": "Trim To 8",
        "silent_wav": "Create Silent WAV",
        "generate_smdh": "Build SMDH",
        "generate_banner": "Build Banner",
        "resize": "Resize",
        "copy_to_icon": "Copy To Icon",
        "copy_to_banner": "Copy To Banner",
        "icon_preset": "Icon 48x48",
        "banner_preset": "Banner 256x128",
        "copy_command": "Copy Command",
        "build_package": "Build Package",
        "width": "Width",
        "height": "Height",
        "resize_mode": "Mode",
        "icon_source": "Icon PNG/JPG",
        "smdh_output": "SMDH Output",
        "banner_source": "Banner PNG",
        "banner_audio": "Banner WAV",
        "banner_output": "Banner Output",
        "resize_source": "Source Image",
        "resize_output": "Resized Output",
        "input_3dsx": "3DSX",
        "settings_rsf": "Settings / RSF",
        "elf": "ELF",
        "rsf": "RSF",
        "smdh": "SMDH",
        "banner": "Banner",
        "ready": "Ready",
        "running": "Build running...",
        "completed": "Build completed",
        "failed": "Build failed",
        "error": "Error",
        "studio_started": "Studio started. Check the tool paths and you can package right away.\n",
        "title_source_missing": "No RSF/settings file selected to read the Title ID from",
        "title_source_not_found": "The Title ID source file could not be found",
        "title_read_error": "The Title ID file could not be read",
        "title_read_ok": "Title ID loaded from file",
        "title_not_found": "No Title ID was found in the selected file",
        "random_title_ready": "Random Title ID generated",
        "process_fixed": "Process name normalized",
        "preset_selected": "Preset selected: {width}x{height}",
        "image_ready": "Image ready",
        "copied_icon": "Resizer output copied to the icon field",
        "copied_banner": "Resizer output copied to the banner field",
        "silent_wav_ready": "Silent WAV ready",
        "smdh_ready": "SMDH ready",
        "banner_ready": "Banner ready",
        "command_copied": "Command copied to clipboard",
        "command_none": "There is no command to copy.",
        "preview_waiting": "The commands will appear here after you select the required files.",
        "build_fields_missing": "Required build fields are missing.",
        "process_too_long": "Process Name can be at most 8 characters. Example: hbapp, cybercam",
        "use_elf_mode": "This settings file looks like a makerom RSF. Use ELF mode for this project.",
        "tool_not_found": "Tool not found: {path}",
        "file_not_found": "File not found: {path}",
        "build_running_already": "Another build is already running.",
        "new_build": "=== New Packaging Run ===",
        "step": "[Step {current}/{total}] {command}",
        "command_failed": "Command failed. Exit code: {code}",
        "resize_source_missing": "No source image was selected for the resizer.",
        "resize_output_missing": "No output path was selected for the resizer.",
        "resize_invalid_size": "Width and height must be positive numbers.",
        "resize_failed": "Resize failed: {error}",
        "audio_must_be_wav": "Banner audio must be a WAV file.",
        "save_silent_wav": "Save silent WAV",
        "smdhtool_missing": "smdhtool was not found.",
        "icon_missing": "No icon image was selected.",
        "smdh_output_missing": "No SMDH output path was selected.",
        "smdh_failed": "SMDH generation failed.",
        "bannertool_missing": "bannertool was not found.",
        "banner_image_missing": "No banner image was selected.",
        "banner_output_missing": "No banner output path was selected.",
        "banner_failed": "Banner generation failed.",
        "status_build_error": "Build error",
        "title_loaded_log": "Title ID loaded from file: {title_id} <- {path}\n",
        "title_missing_log": "Title ID not found: {path}\n",
        "random_title_log": "Random Title ID generated: {title_id}\n",
        "process_fixed_log": "Process name normalized: {value}\n",
        "resize_log": "Image resized: {source} -> {output} ({width}x{height}, {mode})\n",
        "silent_wav_log": "Silent WAV created: {path}\n",
        "smdh_log": "SMDH generated: {path}\n",
        "banner_log": "Banner generated: {path}\n",
        "icon_title": "Icon",
        "banner_title": "Banner",
    },
}


class FileField(ttk.Frame):
    def __init__(self, master, app, label_key, filetypes, *, save=False):
        super().__init__(master)
        self.app = app
        self.label_key = label_key
        self.filetypes = filetypes
        self.save = save
        self.variable = tk.StringVar()

        self.label = ttk.Label(self, width=18)
        self.label.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.entry = ttk.Entry(self, textvariable=self.variable)
        self.entry.grid(row=0, column=1, sticky="ew")
        self.button = ttk.Button(self, command=self.browse)
        self.button.grid(row=0, column=2, padx=(8, 0))
        self.columnconfigure(1, weight=1)
        self.refresh_texts()

    def refresh_texts(self):
        self.label.configure(text=self.app.t(self.label_key))
        self.button.configure(text=self.app.t("browse"))

    def browse(self):
        current = self.get()
        initial_dir = str(Path(current).parent) if current else os.getcwd()
        if self.save:
            default_extension = ""
            if self.filetypes:
                for token in self.filetypes[0][1].split():
                    if token.startswith("*."):
                        default_extension = "." + token[2:]
                        break
            selected = filedialog.asksaveasfilename(
                title=self.app.t("save_file"),
                initialdir=initial_dir,
                filetypes=self.filetypes,
                defaultextension=default_extension,
            )
        else:
            selected = filedialog.askopenfilename(
                title=self.app.t("open_file"),
                initialdir=initial_dir,
                filetypes=self.filetypes,
            )
        if selected:
            self.set(selected)

    def get(self):
        return self.variable.get().strip()

    def set(self, value):
        self.variable.set(value or "")


class ImagePreview(ttk.LabelFrame):
    def __init__(self, master, app, title_key):
        self.app = app
        self.title_key = title_key
        super().__init__(master, padding=8)
        self.label = ttk.Label(self, anchor="center")
        self.label.pack(fill="both", expand=True)
        self.photo = None
        self.refresh_texts()

    def refresh_texts(self):
        self.configure(text=self.app.t(self.title_key))
        if self.photo is None:
            self.label.configure(text=self.app.t("no_preview"))

    def show(self, path, size=(220, 140)):
        try:
            with Image.open(path) as img:
                rendered = ImageOps.contain(img.convert("RGBA"), size)
            self.photo = ImageTk.PhotoImage(rendered)
            self.label.configure(image=self.photo, text="")
        except Exception:
            self.clear()

    def clear(self):
        self.photo = None
        self.label.configure(image="", text=self.app.t("no_preview"))


class BuilderApp:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1220x900")
        self.root.minsize(1080, 780)

        self.log_queue = queue.Queue()
        self.worker = None

        self.language = tk.StringVar(value="tr")
        self.mode = tk.StringVar(value="3dsx")
        self.output_kind = tk.StringVar(value="cxi")
        self.title_id = tk.StringVar(value="000400000FF40A00")
        self.app_name = tk.StringVar(value="MyHomebrew")
        self.long_title = tk.StringVar(value="MyHomebrew Application")
        self.publisher = tk.StringVar(value="Publisher")
        self.product_code = tk.StringVar(value="CTR-H-ABCDE")
        self.process_name = tk.StringVar(value="hbapp")
        self.version = tk.StringVar(value="0")
        self.regions = tk.StringVar(value="regionfree")
        self.flags = tk.StringVar(value="visible,allow3d,savedata,recordusage")
        self.resize_width = tk.StringVar(value="256")
        self.resize_height = tk.StringVar(value="128")
        self.resize_mode = tk.StringVar(value="fit")

        self.tool_vars = {
            "cxitool": tk.StringVar(value=self.find_tool(["cxitool.exe", "cixtool.exe"])),
            "makerom": tk.StringVar(value=self.find_tool(["makerom.exe"])),
            "smdhtool": tk.StringVar(value=self.find_tool(["smdhtool.exe"])),
            "bannertool": tk.StringVar(value=self.find_tool(["bannertool.exe"])),
        }

        self.field_specs = []
        self.loaded_session = {}
        self.load_session()
        self.build_ui()
        self.restore_runtime_fields()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(100, self.flush_log_queue)

    def t(self, key):
        return TRANSLATIONS.get(self.language.get(), TRANSLATIONS["en"]).get(key, key)

    def fmt(self, key, **kwargs):
        return self.t(key).format(**kwargs)

    def show_error(self, key, **kwargs):
        messagebox.showerror(APP_TITLE, self.fmt(key, **kwargs))

    def show_info(self, key, **kwargs):
        messagebox.showinfo(APP_TITLE, self.fmt(key, **kwargs))

    def show_warning(self, key, **kwargs):
        messagebox.showwarning(APP_TITLE, self.fmt(key, **kwargs))

    def find_tool(self, names):
        for name in names:
            resolved = shutil.which(name)
            if resolved:
                return resolved
        for directory in COMMON_TOOL_DIRS:
            for name in names:
                candidate = directory / name
                if candidate.exists():
                    return str(candidate)
        return ""

    def build_ui(self):
        self.root.title(self.t("app_title"))
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(4, weight=1)
        self.main = main

        self.build_tool_frame(main)
        self.build_project_frame(main)
        self.build_input_frame(main)
        self.build_asset_frame(main)
        self.build_preview_frame(main)
        self.build_actions_frame(main)
        self.apply_mode_defaults(skip_save=True)

    def read_text_file(self, path):
        for encoding in ("utf-8", "utf-8-sig", "cp1254", "latin-1"):
            try:
                return Path(path).read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue
        return Path(path).read_text(errors="ignore")

    def extract_title_id_from_text(self, text):
        full_match = re.search(r"(?i)\btitle[_\s-]*id\b\s*[:=]\s*(?:0x)?([0-9a-f]{16})\b", text)
        if full_match:
            return full_match.group(1).upper()

        compact_match = re.search(r"(?i)\btitleid\b\s*[:=]\s*(?:0x)?([0-9a-f]{16})\b", text)
        if compact_match:
            return compact_match.group(1).upper()

        unique_match = re.search(r"(?i)\bunique[_\s-]*id\b\s*[:=]\s*(?:0x)?([0-9a-f]{1,6})\b", text)
        if unique_match:
            unique_id = unique_match.group(1).upper().zfill(6)
            return f"00040000{unique_id}00"

        return ""

    def extract_unique_id_from_text(self, text):
        unique_match = re.search(r"(?i)\bunique[_\s-]*id\b\s*[:=]\s*(?:0x)?([0-9a-f]{1,6})\b", text)
        if unique_match:
            return f"0x{unique_match.group(1).upper()}"

        title_id = self.extract_title_id_from_text(text)
        if title_id and len(title_id) == 16 and title_id.startswith("00040000"):
            return f"0x{title_id[8:14].upper()}"
        return ""

    def guess_title_source_path(self):
        for key in ("rsf", "settings"):
            field = self.input_fields.get(key)
            if field and field.get():
                return field.get()
        return ""

    def is_makerom_rsf(self, path):
        if not path or not Path(path).exists():
            return False
        try:
            text = self.read_text_file(path)
        except OSError:
            return False
        return "BasicInfo:" in text or "AccessControlInfo:" in text or "SystemControlInfo:" in text

    def load_title_id_from_selected_file(self):
        source_path = self.guess_title_source_path()
        if not source_path:
            self.set_status(self.t("title_source_missing"))
            return ""
        if not Path(source_path).exists():
            self.set_status(self.t("title_source_not_found"))
            return ""

        try:
            title_id = self.extract_title_id_from_text(self.read_text_file(source_path))
        except OSError:
            self.set_status(self.t("title_read_error"))
            return ""

        if title_id:
            self.title_id.set(title_id)
            self.write_log(self.fmt("title_loaded_log", title_id=title_id, path=source_path))
            self.set_status(self.t("title_read_ok"))
        else:
            self.write_log(self.fmt("title_missing_log", path=source_path))
            self.set_status(self.t("title_not_found"))
        return title_id

    def randomize_title_id(self):
        if self.guess_title_source_path():
            self.load_title_id_from_selected_file()
        random_unique = random.randint(0x000001, 0xFFFFFF)
        new_title_id = f"00040000{random_unique:06X}00"
        self.title_id.set(new_title_id)
        self.write_log(self.fmt("random_title_log", title_id=new_title_id))
        self.set_status(self.t("random_title_ready"))

    def normalize_process_name(self):
        raw = self.process_name.get().strip()
        cleaned = re.sub(r"[^A-Za-z0-9_]", "", raw)[:8] or "hbapp"
        self.process_name.set(cleaned)
        self.write_log(self.fmt("process_fixed_log", value=cleaned))
        self.set_status(self.t("process_fixed"))
        self.save_session()

    def collect_session_data(self):
        return {
            "language": self.language.get(),
            "mode": self.mode.get(),
            "output_kind": self.output_kind.get(),
            "title_id": self.title_id.get(),
            "app_name": self.app_name.get(),
            "long_title": self.long_title.get(),
            "publisher": self.publisher.get(),
            "product_code": self.product_code.get(),
            "process_name": self.process_name.get(),
            "version": self.version.get(),
            "regions": self.regions.get(),
            "flags": self.flags.get(),
            "resize_width": self.resize_width.get(),
            "resize_height": self.resize_height.get(),
            "resize_mode": self.resize_mode.get(),
            "tools": {
                "cxitool": self.cxitool_field.get() if hasattr(self, "cxitool_field") else "",
                "makerom": self.makerom_field.get() if hasattr(self, "makerom_field") else "",
                "smdhtool": self.smdhtool_field.get() if hasattr(self, "smdhtool_field") else "",
                "bannertool": self.bannertool_field.get() if hasattr(self, "bannertool_field") else "",
            },
            "runtime_fields": {
                "icon_image": self.icon_image_field.get() if hasattr(self, "icon_image_field") else "",
                "smdh_output": self.smdh_output_field.get() if hasattr(self, "smdh_output_field") else "",
                "banner_image": self.banner_image_field.get() if hasattr(self, "banner_image_field") else "",
                "banner_audio": self.banner_audio_field.get() if hasattr(self, "banner_audio_field") else "",
                "banner_output": self.banner_output_field.get() if hasattr(self, "banner_output_field") else "",
                "resize_source": self.resize_source_field.get() if hasattr(self, "resize_source_field") else "",
                "resize_output": self.resize_output_field.get() if hasattr(self, "resize_output_field") else "",
                "input_fields": {key: field.get() for key, field in getattr(self, "input_fields", {}).items()},
            },
        }

    def save_session(self):
        try:
            SESSION_FILE.write_text(json.dumps(self.collect_session_data(), indent=2), encoding="utf-8")
        except OSError:
            pass

    def load_session(self):
        if not SESSION_FILE.exists():
            return
        try:
            self.loaded_session = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self.loaded_session = {}
            return

        for name in (
            "language",
            "mode",
            "output_kind",
            "title_id",
            "app_name",
            "long_title",
            "publisher",
            "product_code",
            "process_name",
            "version",
            "regions",
            "flags",
            "resize_width",
            "resize_height",
            "resize_mode",
        ):
            value = self.loaded_session.get(name)
            if value is not None and hasattr(self, name):
                getattr(self, name).set(value)

        tools = self.loaded_session.get("tools", {})
        for key in self.tool_vars:
            if tools.get(key):
                self.tool_vars[key].set(tools[key])

    def restore_runtime_fields(self):
        runtime = self.loaded_session.get("runtime_fields", {})
        if not runtime:
            self.set_status(self.t("ready"))
            return

        self.cxitool_field.set(self.tool_vars["cxitool"].get())
        self.makerom_field.set(self.tool_vars["makerom"].get())
        self.smdhtool_field.set(self.tool_vars["smdhtool"].get())
        self.bannertool_field.set(self.tool_vars["bannertool"].get())

        self.icon_image_field.set(runtime.get("icon_image", ""))
        self.smdh_output_field.set(runtime.get("smdh_output", ""))
        self.banner_image_field.set(runtime.get("banner_image", ""))
        self.banner_audio_field.set(runtime.get("banner_audio", ""))
        self.banner_output_field.set(runtime.get("banner_output", ""))
        self.resize_source_field.set(runtime.get("resize_source", ""))
        self.resize_output_field.set(runtime.get("resize_output", ""))

        for key, value in runtime.get("input_fields", {}).items():
            if key in self.input_fields:
                self.input_fields[key].set(value)

        self.update_icon_preview()
        self.update_banner_preview()
        self.refresh_preview()
        self.set_status(self.t("ready"))

    def on_close(self):
        self.save_session()
        self.root.destroy()

    def build_tool_frame(self, master):
        frame = ttk.LabelFrame(master, text=self.t("tool_paths"), padding=10)
        frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        frame.columnconfigure(0, weight=1)
        self.tool_frame = frame

        lang_row = ttk.Frame(frame)
        lang_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        lang_row.columnconfigure(1, weight=1)
        self.lang_label = ttk.Label(lang_row, text=self.t("language"))
        self.lang_label.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.lang_box = ttk.Combobox(lang_row, textvariable=self.language, state="readonly", values=("tr", "en"), width=8)
        self.lang_box.grid(row=0, column=1, sticky="w")
        self.lang_box.bind("<<ComboboxSelected>>", lambda _event: self.change_language())

        self.cxitool_field = FileField(frame, self, "cxitool", [("Executable", "*.exe"), ("All files", "*.*")])
        self.cxitool_field.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.cxitool_field.set(self.tool_vars["cxitool"].get())

        self.makerom_field = FileField(frame, self, "makerom", [("Executable", "*.exe"), ("All files", "*.*")])
        self.makerom_field.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.makerom_field.set(self.tool_vars["makerom"].get())

        self.smdhtool_field = FileField(frame, self, "smdhtool", [("Executable", "*.exe"), ("All files", "*.*")])
        self.smdhtool_field.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self.smdhtool_field.set(self.tool_vars["smdhtool"].get())

        self.bannertool_field = FileField(frame, self, "bannertool", [("Executable", "*.exe"), ("All files", "*.*")])
        self.bannertool_field.grid(row=4, column=0, sticky="ew")
        self.bannertool_field.set(self.tool_vars["bannertool"].get())

    def build_project_frame(self, master):
        frame = ttk.LabelFrame(master, text=self.t("project_info"), padding=10)
        frame.grid(row=1, column=0, sticky="nsew", pady=(12, 0), padx=(0, 8))
        for idx in range(4):
            frame.columnconfigure(idx, weight=1)
        self.project_frame = frame

        self.mode_label = ttk.Label(frame, text=self.t("mode"))
        self.mode_label.grid(row=0, column=0, sticky="w")
        mode_box = ttk.Combobox(frame, textvariable=self.mode, state="readonly", values=("3dsx", "elf"))
        mode_box.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        mode_box.bind("<<ComboboxSelected>>", lambda _event: self.apply_mode_defaults())

        self.output_label = ttk.Label(frame, text=self.t("output"))
        self.output_label.grid(row=0, column=1, sticky="w")
        kind_box = ttk.Combobox(frame, textvariable=self.output_kind, state="readonly", values=("cxi", "cia"))
        kind_box.grid(row=1, column=1, sticky="ew", padx=(0, 8))
        kind_box.bind("<<ComboboxSelected>>", lambda _event: self.apply_mode_defaults())

        self.title_id_label = ttk.Label(frame, text=self.t("title_id"))
        self.title_id_label.grid(row=0, column=2, sticky="w")
        title_controls = ttk.Frame(frame)
        title_controls.grid(row=1, column=2, sticky="ew", padx=(0, 8))
        title_controls.columnconfigure(0, weight=1)
        ttk.Entry(title_controls, textvariable=self.title_id).grid(row=0, column=0, sticky="ew")
        self.read_title_button = ttk.Button(title_controls, text=self.t("read_from_file"), command=self.load_title_id_from_selected_file)
        self.read_title_button.grid(row=0, column=1, padx=(8, 0))
        self.random_title_button = ttk.Button(title_controls, text=self.t("random"), command=self.randomize_title_id)
        self.random_title_button.grid(row=0, column=2, padx=(8, 0))

        self.version_label = ttk.Label(frame, text=self.t("version"))
        self.version_label.grid(row=0, column=3, sticky="w")
        ttk.Entry(frame, textvariable=self.version).grid(row=1, column=3, sticky="ew")

        self.short_title_label = ttk.Label(frame, text=self.t("short_title"))
        self.short_title_label.grid(row=2, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.app_name).grid(row=3, column=0, sticky="ew", padx=(0, 8))

        self.long_title_label = ttk.Label(frame, text=self.t("long_title"))
        self.long_title_label.grid(row=2, column=1, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.long_title).grid(row=3, column=1, sticky="ew", padx=(0, 8))

        self.publisher_label = ttk.Label(frame, text=self.t("publisher"))
        self.publisher_label.grid(row=2, column=2, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.publisher).grid(row=3, column=2, sticky="ew", padx=(0, 8))

        self.product_code_label = ttk.Label(frame, text=self.t("product_code"))
        self.product_code_label.grid(row=2, column=3, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.product_code).grid(row=3, column=3, sticky="ew")

        self.process_name_label = ttk.Label(frame, text=self.t("process_name"))
        self.process_name_label.grid(row=4, column=0, sticky="w", pady=(10, 0))
        process_controls = ttk.Frame(frame)
        process_controls.grid(row=5, column=0, sticky="ew", padx=(0, 8))
        process_controls.columnconfigure(0, weight=1)
        ttk.Entry(process_controls, textvariable=self.process_name).grid(row=0, column=0, sticky="ew")
        self.normalize_process_button = ttk.Button(process_controls, text=self.t("trim_process"), command=self.normalize_process_name)
        self.normalize_process_button.grid(row=0, column=1, padx=(8, 0))

        self.regions_label = ttk.Label(frame, text=self.t("regions"))
        self.regions_label.grid(row=4, column=1, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.regions).grid(row=5, column=1, sticky="ew", padx=(0, 8))

        self.flags_label = ttk.Label(frame, text=self.t("flags"))
        self.flags_label.grid(row=4, column=2, sticky="w", pady=(10, 0))
        ttk.Entry(frame, textvariable=self.flags).grid(row=5, column=2, columnspan=2, sticky="ew")

        for variable in (
            self.mode,
            self.output_kind,
            self.title_id,
            self.app_name,
            self.long_title,
            self.publisher,
            self.product_code,
            self.process_name,
            self.version,
            self.regions,
            self.flags,
        ):
            variable.trace_add("write", lambda *_args: self.refresh_preview())

    def build_input_frame(self, master):
        frame = ttk.LabelFrame(master, text=self.t("build_inputs"), padding=10)
        frame.grid(row=2, column=0, sticky="nsew", pady=(12, 0), padx=(0, 8))
        frame.columnconfigure(0, weight=1)
        self.input_frame = frame
        self.input_fields = {}
        self.rebuild_input_fields()

    def build_asset_frame(self, master):
        frame = ttk.LabelFrame(master, text=self.t("asset_tools"), padding=10)
        frame.grid(row=1, column=1, rowspan=2, sticky="nsew", pady=(12, 0))
        frame.columnconfigure(0, weight=1)
        self.asset_frame = frame

        self.icon_image_field = FileField(frame, self, "icon_source", [("Image", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")])
        self.icon_image_field.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.icon_image_field.variable.trace_add("write", lambda *_args: self.update_icon_preview())

        self.smdh_output_field = FileField(frame, self, "smdh_output", [("SMDH", "*.smdh"), ("All files", "*.*")], save=True)
        self.smdh_output_field.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        self.banner_image_field = FileField(frame, self, "banner_source", [("Image", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")])
        self.banner_image_field.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.banner_image_field.variable.trace_add("write", lambda *_args: self.update_banner_preview())

        self.banner_audio_field = FileField(frame, self, "banner_audio", [("WAV", "*.wav"), ("All files", "*.*")])
        self.banner_audio_field.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        self.banner_output_field = FileField(frame, self, "banner_output", [("BNR", "*.bnr"), ("All files", "*.*")], save=True)
        self.banner_output_field.grid(row=4, column=0, sticky="ew")

        button_bar = ttk.Frame(frame)
        button_bar.grid(row=5, column=0, sticky="ew", pady=(10, 0))
        button_bar.columnconfigure(0, weight=1)
        self.silent_wav_button = ttk.Button(button_bar, text=self.t("silent_wav"), command=self.create_silent_wav)
        self.silent_wav_button.grid(row=0, column=0, sticky="w")
        self.generate_smdh_button = ttk.Button(button_bar, text=self.t("generate_smdh"), command=self.generate_smdh)
        self.generate_smdh_button.grid(row=0, column=1, padx=(8, 0))
        self.generate_banner_button = ttk.Button(button_bar, text=self.t("generate_banner"), command=self.generate_banner)
        self.generate_banner_button.grid(row=0, column=2, padx=(8, 0))

        resizer = ttk.LabelFrame(frame, text=self.t("image_resizer"), padding=8)
        resizer.grid(row=6, column=0, sticky="ew", pady=(12, 0))
        resizer.columnconfigure(0, weight=1)
        resizer.columnconfigure(1, weight=1)
        self.resizer_frame = resizer

        self.resize_source_field = FileField(resizer, self, "resize_source", [("Image", "*.png *.jpg *.jpeg *.bmp *.webp"), ("All files", "*.*")])
        self.resize_source_field.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.resize_source_field.variable.trace_add("write", lambda *_args: self.update_icon_preview())
        self.resize_source_field.variable.trace_add("write", lambda *_args: self.sync_resize_output_default())

        size_row = ttk.Frame(resizer)
        size_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        size_row.columnconfigure(1, weight=1)
        size_row.columnconfigure(3, weight=1)
        self.width_label = ttk.Label(size_row, text=self.t("width"))
        self.width_label.grid(row=0, column=0, sticky="w")
        ttk.Entry(size_row, textvariable=self.resize_width, width=8).grid(row=0, column=1, sticky="ew", padx=(8, 12))
        self.height_label = ttk.Label(size_row, text=self.t("height"))
        self.height_label.grid(row=0, column=2, sticky="w")
        ttk.Entry(size_row, textvariable=self.resize_height, width=8).grid(row=0, column=3, sticky="ew", padx=(8, 0))

        mode_row = ttk.Frame(resizer)
        mode_row.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.resize_mode_label = ttk.Label(mode_row, text=self.t("resize_mode"))
        self.resize_mode_label.pack(side="left")
        ttk.Combobox(mode_row, textvariable=self.resize_mode, state="readonly", values=("fit", "contain", "stretch"), width=10).pack(side="left", padx=(8, 0))
        self.icon_preset_button = ttk.Button(mode_row, text=self.t("icon_preset"), command=lambda: self.set_resize_preset(48, 48))
        self.icon_preset_button.pack(side="left", padx=(12, 0))
        self.banner_preset_button = ttk.Button(mode_row, text=self.t("banner_preset"), command=lambda: self.set_resize_preset(256, 128))
        self.banner_preset_button.pack(side="left", padx=(8, 0))

        self.resize_output_field = FileField(resizer, self, "resize_output", [("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp"), ("All files", "*.*")], save=True)
        self.resize_output_field.grid(row=3, column=0, columnspan=2, sticky="ew")

        resize_buttons = ttk.Frame(resizer)
        resize_buttons.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        self.resize_action_button = ttk.Button(resize_buttons, text=self.t("resize"), command=self.resize_image_action)
        self.resize_action_button.pack(side="left")
        self.copy_icon_button = ttk.Button(resize_buttons, text=self.t("copy_to_icon"), command=self.copy_resizer_to_icon)
        self.copy_icon_button.pack(side="left", padx=(8, 0))
        self.copy_banner_button = ttk.Button(resize_buttons, text=self.t("copy_to_banner"), command=self.copy_resizer_to_banner)
        self.copy_banner_button.pack(side="left", padx=(8, 0))

    def build_preview_frame(self, master):
        frame = ttk.LabelFrame(master, text=self.t("preview"), padding=10)
        frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        self.preview_frame = frame

        self.icon_preview = ImagePreview(frame, self, "icon_title")
        self.icon_preview.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.banner_preview = ImagePreview(frame, self, "banner_title")
        self.banner_preview.grid(row=0, column=1, sticky="nsew")

    def build_actions_frame(self, master):
        frame = ttk.Frame(master)
        frame.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=(12, 0))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)
        self.actions_frame = frame

        self.status_var = tk.StringVar(value=self.t("ready"))
        top_bar = ttk.Frame(frame)
        top_bar.grid(row=0, column=0, sticky="ew")
        top_bar.columnconfigure(0, weight=1)
        ttk.Label(top_bar, textvariable=self.status_var).grid(row=0, column=0, sticky="w")
        self.copy_command_button = ttk.Button(top_bar, text=self.t("copy_command"), command=self.copy_command)
        self.copy_command_button.grid(row=0, column=1)
        self.build_button = ttk.Button(top_bar, text=self.t("build_package"), command=self.start_build)
        self.build_button.grid(row=0, column=2, padx=(8, 0))

        self.cmd_frame = ttk.LabelFrame(frame, text=self.t("command_preview"), padding=10)
        self.cmd_frame.grid(row=1, column=0, sticky="ew", pady=(8, 10))
        self.cmd_frame.columnconfigure(0, weight=1)

        self.preview = tk.Text(self.cmd_frame, height=5, wrap="word")
        self.preview.grid(row=0, column=0, sticky="ew")
        self.preview.configure(state="disabled")

        self.log_frame = ttk.LabelFrame(frame, text=self.t("log"), padding=10)
        self.log_frame.grid(row=2, column=0, sticky="nsew")
        self.log_frame.columnconfigure(0, weight=1)
        self.log_frame.rowconfigure(0, weight=1)

        self.log = tk.Text(self.log_frame, wrap="word")
        self.log.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self.log_frame, command=self.log.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.log.configure(yscrollcommand=scroll.set)
        self.write_log(self.t("studio_started"))

    def rebuild_input_fields(self):
        preserved = {key: field.get() for key, field in getattr(self, "input_fields", {}).items()}
        for child in self.input_frame.winfo_children():
            child.destroy()

        self.input_fields = {}
        output_ext = "*.cia" if self.output_kind.get() == "cia" else "*.cxi *.cix"
        default_output = str(Path.cwd() / f"output.{self.output_kind.get()}")

        if self.mode.get() == "3dsx":
            specs = [
                ("input_3dsx", "input_3dsx", [("3DSX", "*.3dsx"), ("All files", "*.*")], False),
                ("settings", "settings_rsf", [("Settings/RSF", "*.rsf *.cfg *.txt"), ("All files", "*.*")], False),
            ]
        else:
            specs = [
                ("elf", "elf", [("ELF", "*.elf"), ("All files", "*.*")], False),
                ("rsf", "rsf", [("RSF", "*.rsf"), ("All files", "*.*")], False),
                ("smdh", "smdh", [("SMDH", "*.smdh"), ("All files", "*.*")], False),
            ]

        specs.extend(
            [
                ("banner", "banner", [("BNR", "*.bnr"), ("All files", "*.*")], False),
                ("output", "output", [("Package", output_ext), ("All files", "*.*")], True),
            ]
        )

        for row, (key, label_key, filetypes, save) in enumerate(specs):
            field = FileField(self.input_frame, self, label_key, filetypes, save=save)
            field.grid(row=row, column=0, sticky="ew", pady=(0, 8))
            field.set(preserved.get(key, ""))
            field.variable.trace_add("write", lambda *_args: self.refresh_preview())
            self.input_fields[key] = field

        if not self.input_fields["output"].get():
            self.input_fields["output"].set(default_output)

        if hasattr(self, "smdh_output_field") and "smdh" in self.input_fields and self.smdh_output_field.get():
            self.input_fields["smdh"].set(self.smdh_output_field.get())
        if hasattr(self, "banner_output_field") and self.banner_output_field.get():
            self.input_fields["banner"].set(self.banner_output_field.get())

        for key in ("settings", "rsf"):
            if key in self.input_fields:
                self.input_fields[key].variable.trace_add("write", lambda *_args: self.load_title_id_from_selected_file())

    def apply_mode_defaults(self, skip_save=False):
        if hasattr(self, "input_frame"):
            self.rebuild_input_fields()
        self.refresh_preview()
        if not skip_save:
            self.save_session()

    def change_language(self):
        self.root.title(self.t("app_title"))
        self.tool_frame.configure(text=self.t("tool_paths"))
        self.project_frame.configure(text=self.t("project_info"))
        self.input_frame.configure(text=self.t("build_inputs"))
        self.asset_frame.configure(text=self.t("asset_tools"))
        self.preview_frame.configure(text=self.t("preview"))
        self.cmd_frame.configure(text=self.t("command_preview"))
        self.log_frame.configure(text=self.t("log"))
        self.resizer_frame.configure(text=self.t("image_resizer"))

        self.lang_label.configure(text=self.t("language"))
        self.mode_label.configure(text=self.t("mode"))
        self.output_label.configure(text=self.t("output"))
        self.title_id_label.configure(text=self.t("title_id"))
        self.version_label.configure(text=self.t("version"))
        self.short_title_label.configure(text=self.t("short_title"))
        self.long_title_label.configure(text=self.t("long_title"))
        self.publisher_label.configure(text=self.t("publisher"))
        self.product_code_label.configure(text=self.t("product_code"))
        self.process_name_label.configure(text=self.t("process_name"))
        self.regions_label.configure(text=self.t("regions"))
        self.flags_label.configure(text=self.t("flags"))
        self.read_title_button.configure(text=self.t("read_from_file"))
        self.random_title_button.configure(text=self.t("random"))
        self.normalize_process_button.configure(text=self.t("trim_process"))
        self.silent_wav_button.configure(text=self.t("silent_wav"))
        self.generate_smdh_button.configure(text=self.t("generate_smdh"))
        self.generate_banner_button.configure(text=self.t("generate_banner"))
        self.width_label.configure(text=self.t("width"))
        self.height_label.configure(text=self.t("height"))
        self.resize_mode_label.configure(text=self.t("resize_mode"))
        self.icon_preset_button.configure(text=self.t("icon_preset"))
        self.banner_preset_button.configure(text=self.t("banner_preset"))
        self.resize_action_button.configure(text=self.t("resize"))
        self.copy_icon_button.configure(text=self.t("copy_to_icon"))
        self.copy_banner_button.configure(text=self.t("copy_to_banner"))
        self.copy_command_button.configure(text=self.t("copy_command"))
        self.build_button.configure(text=self.t("build_package"))

        for field in (
            self.cxitool_field,
            self.makerom_field,
            self.smdhtool_field,
            self.bannertool_field,
            self.icon_image_field,
            self.smdh_output_field,
            self.banner_image_field,
            self.banner_audio_field,
            self.banner_output_field,
            self.resize_source_field,
            self.resize_output_field,
        ):
            field.refresh_texts()

        self.icon_preview.refresh_texts()
        self.banner_preview.refresh_texts()
        self.rebuild_input_fields()
        self.refresh_preview()
        if self.status_var.get() in (TRANSLATIONS["tr"]["ready"], TRANSLATIONS["en"]["ready"]):
            self.status_var.set(self.t("ready"))
        self.save_session()

    def write_log(self, text):
        self.log.insert("end", text)
        self.log.see("end")

    def set_status(self, text):
        self.status_var.set(text)

    def update_icon_preview(self):
        path = self.icon_image_field.get() or self.resize_source_field.get()
        if path and Path(path).exists():
            self.icon_preview.show(path, size=(220, 220))
        else:
            self.icon_preview.clear()

    def update_banner_preview(self):
        path = self.banner_image_field.get()
        if path and Path(path).exists():
            self.banner_preview.show(path, size=(320, 120))
        else:
            self.banner_preview.clear()

    def set_busy(self, busy):
        self.build_button.configure(state="disabled" if busy else "normal")

    def quote_args(self, args):
        return subprocess.list2cmdline(args)

    def copy_command(self):
        command = self.build_command_string()
        if not command:
            self.show_warning("command_none")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(command)
        self.set_status(self.t("command_copied"))

    def build_command_string(self):
        plan = self.build_build_plan()
        if not plan:
            return ""
        return "\n".join(self.quote_args(command) for command in plan)

    def refresh_preview(self):
        if not hasattr(self, "preview"):
            return
        preview_text = self.build_command_string() or self.t("preview_waiting")
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", preview_text)
        self.preview.configure(state="disabled")

    def make_icon_png(self, source_path):
        temp_dir = Path(tempfile.mkdtemp(prefix="studio_icon_"))
        out_path = temp_dir / "icon.png"
        with Image.open(source_path) as img:
            icon = ImageOps.fit(img.convert("RGBA"), (48, 48), method=Image.Resampling.LANCZOS)
            icon.save(out_path, format="PNG")
        return str(out_path), temp_dir

    def resize_image(self, source_path, output_path, width, height, mode):
        with Image.open(source_path) as img:
            rgba = img.convert("RGBA")
            if mode == "fit":
                result = ImageOps.fit(rgba, (width, height), method=Image.Resampling.LANCZOS)
            elif mode == "contain":
                result = ImageOps.contain(rgba, (width, height), method=Image.Resampling.LANCZOS)
            else:
                result = rgba.resize((width, height), Image.Resampling.LANCZOS)

            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            if Path(output_path).suffix.lower() in (".jpg", ".jpeg"):
                result.convert("RGB").save(output_path, quality=95)
            else:
                result.save(output_path)

    def set_resize_preset(self, width, height):
        self.resize_width.set(str(width))
        self.resize_height.set(str(height))
        self.sync_resize_output_default()
        self.set_status(self.fmt("preset_selected", width=width, height=height))
        self.save_session()

    def sync_resize_output_default(self):
        source = self.resize_source_field.get()
        if not source:
            return
        src = Path(source)
        suggested = str(src.with_name(f"{src.stem}_{self.resize_width.get()}x{self.resize_height.get()}.png"))
        current = self.resize_output_field.get()
        if not current or Path(current).name.startswith(f"{src.stem}_"):
            self.resize_output_field.set(suggested)

    def resize_image_action(self):
        source = self.resize_source_field.get()
        output = self.resize_output_field.get()
        if not source or not Path(source).exists():
            self.show_error("resize_source_missing")
            return
        if not output:
            self.show_error("resize_output_missing")
            return

        try:
            width = int(self.resize_width.get())
            height = int(self.resize_height.get())
            if width <= 0 or height <= 0:
                raise ValueError
        except ValueError:
            self.show_error("resize_invalid_size")
            return

        try:
            self.resize_image(source, output, width, height, self.resize_mode.get())
            self.write_log(self.fmt("resize_log", source=source, output=output, width=width, height=height, mode=self.resize_mode.get()))
            self.set_status(self.t("image_ready"))
            if width == 48 and height == 48:
                self.icon_image_field.set(output)
            if width == 256 and height == 128:
                self.banner_image_field.set(output)
            self.save_session()
        except Exception as exc:
            self.show_error("resize_failed", error=exc)

    def copy_resizer_to_icon(self):
        path = self.resize_output_field.get() or self.resize_source_field.get()
        if path:
            self.icon_image_field.set(path)
            self.set_status(self.t("copied_icon"))
            self.save_session()

    def copy_resizer_to_banner(self):
        path = self.resize_output_field.get() or self.resize_source_field.get()
        if path:
            self.banner_image_field.set(path)
            self.set_status(self.t("copied_banner"))
            self.save_session()

    def make_banner_assets(self, image_path, audio_path):
        temp_dir = Path(tempfile.mkdtemp(prefix="studio_banner_"))
        png_out = temp_dir / "banner.png"
        wav_out = temp_dir / "banner.wav"

        with Image.open(image_path) as img:
            canvas = ImageOps.fit(img.convert("RGBA"), (256, 128), method=Image.Resampling.LANCZOS)
            canvas.save(png_out, format="PNG")

        if audio_path:
            if Path(audio_path).suffix.lower() == ".wav":
                shutil.copy2(audio_path, wav_out)
            else:
                raise ValueError(self.t("audio_must_be_wav"))
        else:
            self.create_silent_wave_file(wav_out)

        return str(png_out), str(wav_out), temp_dir

    def create_silent_wave_file(self, output_path, seconds=3):
        sample_rate = 22050
        total_frames = sample_rate * seconds
        with wave.open(str(output_path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes((b"\x00\x00") * total_frames)

    def create_silent_wav(self):
        target = filedialog.asksaveasfilename(
            title=self.t("save_silent_wav"),
            initialdir=os.getcwd(),
            filetypes=[("WAV", "*.wav"), ("All files", "*.*")],
            defaultextension=".wav",
        )
        if not target:
            return
        self.create_silent_wave_file(target)
        self.banner_audio_field.set(target)
        self.write_log(self.fmt("silent_wav_log", path=target))
        self.set_status(self.t("silent_wav_ready"))

    def generate_smdh(self):
        tool = self.smdhtool_field.get()
        icon_image = self.icon_image_field.get()
        output = self.smdh_output_field.get()
        if not tool or not Path(tool).exists():
            self.show_error("smdhtool_missing")
            return
        if not icon_image or not Path(icon_image).exists():
            self.show_error("icon_missing")
            return
        if not output:
            self.show_error("smdh_output_missing")
            return

        temp_dir = None
        try:
            png_path, temp_dir = self.make_icon_png(icon_image)
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            command = [
                tool,
                "--create",
                self.app_name.get().strip() or "App",
                self.long_title.get().strip() or self.app_name.get().strip() or "Application",
                self.publisher.get().strip() or "Unknown",
                png_path,
                output,
            ]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            if result.stdout.strip():
                self.write_log(result.stdout + "\n")
            if result.stderr.strip():
                self.write_log(result.stderr + "\n")
            self.smdh_output_field.set(output)
            if "smdh" in self.input_fields:
                self.input_fields["smdh"].set(output)
            self.write_log(self.fmt("smdh_log", path=output))
            self.set_status(self.t("smdh_ready"))
            self.refresh_preview()
            self.save_session()
        except subprocess.CalledProcessError as exc:
            self.write_log((exc.stdout or "") + (exc.stderr or "") + "\n")
            self.show_error("smdh_failed")
        finally:
            if temp_dir and temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)

    def generate_banner(self):
        tool = self.bannertool_field.get()
        banner_image = self.banner_image_field.get()
        output = self.banner_output_field.get()
        if not tool or not Path(tool).exists():
            self.show_error("bannertool_missing")
            return
        if not banner_image or not Path(banner_image).exists():
            self.show_error("banner_image_missing")
            return
        if not output:
            self.show_error("banner_output_missing")
            return

        temp_dir = None
        try:
            png_path, wav_path, temp_dir = self.make_banner_assets(banner_image, self.banner_audio_field.get())
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            command = [tool, "makebanner", "-i", png_path, "-a", wav_path, "-o", output]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            if result.stdout.strip():
                self.write_log(result.stdout + "\n")
            if result.stderr.strip():
                self.write_log(result.stderr + "\n")
            self.banner_output_field.set(output)
            self.input_fields["banner"].set(output)
            self.write_log(self.fmt("banner_log", path=output))
            self.set_status(self.t("banner_ready"))
            self.refresh_preview()
            self.save_session()
        except subprocess.CalledProcessError as exc:
            self.write_log((exc.stdout or "") + (exc.stderr or "") + "\n")
            self.show_error("banner_failed")
        except ValueError as exc:
            messagebox.showerror(APP_TITLE, str(exc))
        finally:
            if temp_dir and temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)

    def build_build_plan(self):
        if "output" not in self.input_fields:
            return None
        output = self.input_fields["output"].get()
        if not output:
            return None

        if self.mode.get() == "3dsx":
            cxitool = self.cxitool_field.get()
            input_3dsx = self.input_fields["input_3dsx"].get()
            if not cxitool or not input_3dsx:
                return None

            base_command = [cxitool]
            if self.process_name.get().strip():
                base_command += ["-n", self.process_name.get().strip()]
            if self.product_code.get().strip():
                base_command += ["-c", self.product_code.get().strip()]
            if self.title_id.get().strip():
                base_command += ["-t", self.title_id.get().strip()]

            settings = self.input_fields["settings"].get()
            if settings:
                base_command += ["-s", settings]
            banner = self.input_fields["banner"].get()
            if banner:
                base_command += ["-b", banner]

            if self.output_kind.get() == "cxi":
                return [base_command + [input_3dsx, output]]

            makerom = self.makerom_field.get()
            if not makerom:
                return None
            temp_cxi = str(Path(output).with_suffix(".intermediate.cxi"))
            return [
                base_command + [input_3dsx, temp_cxi],
                [
                    makerom,
                    "-f",
                    "cia",
                    "-o",
                    output,
                    "-content",
                    f"{temp_cxi}:0:0",
                    "-ver",
                    self.version.get().strip() or "0",
                ],
            ]

        makerom = self.makerom_field.get()
        elf = self.input_fields["elf"].get()
        rsf = self.input_fields["rsf"].get()
        smdh = self.input_fields["smdh"].get()
        if not makerom or not elf or not rsf or not smdh:
            return None

        banner = self.input_fields["banner"].get()
        format_name = "cia" if self.output_kind.get() == "cia" else "ncch"
        unique_id = ""
        if Path(rsf).exists():
            try:
                unique_id = self.extract_unique_id_from_text(self.read_text_file(rsf))
            except OSError:
                unique_id = ""
        if not unique_id:
            title_id = self.title_id.get().strip().upper()
            if len(title_id) == 16 and title_id.startswith("00040000"):
                unique_id = f"0x{title_id[8:14]}"

        command = [
            makerom,
            "-f",
            format_name,
            "-o",
            output,
            "-rsf",
            rsf,
            "-elf",
            elf,
            "-icon",
            smdh,
            "-desc",
            "app:2",
            "-ver",
            self.version.get().strip() or "0",
        ]
        if banner:
            command += ["-banner", banner]
        if self.app_name.get().strip():
            command += [f"-DAPP_TITLE={self.app_name.get().strip()}"]
        if self.product_code.get().strip():
            command += [f"-DAPP_PRODUCT_CODE={self.product_code.get().strip()}"]
        if unique_id:
            command += [f"-DAPP_UNIQUE_ID={unique_id}"]
        return [command]

    def validate_plan(self):
        commands = self.build_build_plan()
        if not commands:
            raise ValueError(self.t("build_fields_missing"))

        if self.mode.get() == "3dsx":
            process_name = self.process_name.get().strip()
            if process_name and len(process_name) > 8:
                raise ValueError(self.t("process_too_long"))
            settings = self.input_fields["settings"].get()
            if settings and self.is_makerom_rsf(settings):
                raise ValueError(self.t("use_elf_mode"))

        for command in commands:
            if not Path(command[0]).exists():
                raise ValueError(self.fmt("tool_not_found", path=command[0]))

        required = []
        if self.mode.get() == "3dsx":
            required.extend([self.input_fields["input_3dsx"].get(), self.input_fields["settings"].get()])
        else:
            required.extend([self.input_fields["elf"].get(), self.input_fields["rsf"].get(), self.input_fields["smdh"].get()])
        if self.input_fields["banner"].get():
            required.append(self.input_fields["banner"].get())

        for file_path in required:
            if file_path and not Path(file_path).exists():
                raise ValueError(self.fmt("file_not_found", path=file_path))

        Path(self.input_fields["output"].get()).parent.mkdir(parents=True, exist_ok=True)
        return commands

    def start_build(self):
        if self.worker and self.worker.is_alive():
            self.show_info("build_running_already")
            return

        try:
            commands = self.validate_plan()
        except ValueError as exc:
            messagebox.showerror(APP_TITLE, str(exc))
            self.set_status(self.t("error"))
            return

        self.write_log("\n" + self.t("new_build") + "\n")
        for command in commands:
            self.write_log(self.quote_args(command) + "\n")
        self.write_log("\n")
        self.save_session()

        self.set_busy(True)
        self.set_status(self.t("running"))
        self.worker = threading.Thread(target=self.run_build, args=(commands,), daemon=True)
        self.worker.start()

    def run_build(self, commands):
        intermediate_to_delete = None
        try:
            for index, command in enumerate(commands, start=1):
                self.log_queue.put(self.fmt("step", current=index, total=len(commands), command=self.quote_args(command)) + "\n")
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    universal_newlines=True,
                )
                assert process.stdout is not None
                for line in process.stdout:
                    self.log_queue.put(line)
                return_code = process.wait()
                if return_code != 0:
                    raise RuntimeError(self.fmt("command_failed", code=return_code))
                if index == 1 and len(commands) > 1:
                    intermediate_to_delete = Path(command[-1])

            self.log_queue.put("\n" + self.t("completed") + ".\n")
            self.log_queue.put(("status", self.t("completed")))
        except Exception as exc:
            self.log_queue.put(f"\n{exc}\n")
            self.log_queue.put(("status", self.t("failed")))
        finally:
            if intermediate_to_delete and intermediate_to_delete.exists():
                intermediate_to_delete.unlink(missing_ok=True)
            self.log_queue.put(("done", None))

    def flush_log_queue(self):
        try:
            while True:
                item = self.log_queue.get_nowait()
                if isinstance(item, tuple):
                    kind, value = item
                    if kind == "status":
                        self.set_status(value)
                    elif kind == "done":
                        self.set_busy(False)
                    continue
                self.write_log(item)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.flush_log_queue)


def main():
    root = tk.Tk()
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    BuilderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
