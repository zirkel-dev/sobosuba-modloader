from __future__ import annotations

import json
import os
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


APP_NAME = "SoboLoader"
GAME_ID = "sobosuba"
MANAGED = "modloader"


def user_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        return base / "Godot" / "app_userdata" / GAME_ID
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/Godot/app_userdata" / GAME_ID
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "godot/app_userdata" / GAME_ID


def safe_relative(raw: str) -> Path:
    path = PurePosixPath(raw.replace("\\", "/"))
    if path.is_absolute() or not path.parts or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"Ungültiger relativer Pfad: {raw}")
    if ":" in path.parts[0]:
        raise ValueError(f"Laufwerkpfade sind nicht erlaubt: {raw}")
    return Path(*path.parts)


class SoboLoader(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("SoboLoader")
        self.geometry("760x500")
        self.minsize(620, 400)
        self.data_dir = user_data_dir()
        self.store = self.data_dir / MANAGED / "packages"
        self.state_file = self.data_dir / MANAGED / "state.json"
        self.language = self._read_game_language()
        self.state: dict[str, dict] = self._read_state()
        self._build_ui()
        self._ensure_builtin_menu(force_enable="--setup" in sys.argv)
        self.refresh()

    def _read_game_language(self) -> str:
        try:
            raw = (self.data_dir / MANAGED / "game_language.txt").read_text(encoding="utf-8").strip().lower()
        except OSError:
            raw = "de"
        if raw.startswith(("zh_tw", "zh-hant")):
            return "zh_tw"
        if raw.startswith("zh"):
            return "zh_cn"
        code = raw[:2]
        return code if code in {"de", "en", "cs", "es", "it", "ja", "pl", "ru", "sr"} else "en"

    def tr(self, key: str) -> str:
        words = {
            "de": {"subtitle":"Mods für sobosuba verwalten", "userdata":"Godot-Benutzerdaten:", "install":"ZIP installieren…", "enable":"Aktivieren", "disable":"Deaktivieren", "open":"Datenordner öffnen", "ready":"Bereit", "installed":"Installiert", "replace_title":"Mod ersetzen?", "replace":"{name} ist bereits installiert. Ersetzen?", "done_title":"Installiert", "done":"{name} wurde installiert. Du kannst den Mod jetzt aktivieren.", "pick":"Mod-ZIP auswählen", "zip":"ZIP-Modpakete", "choose":"Wähle zuerst einen Mod aus der Liste aus.", "choose_title":"Mod auswählen", "failed":"Installation fehlgeschlagen", "action_failed":"Aktion fehlgeschlagen", "status":"{count} Modpaket(e) · Ziel: sobosuba 1.3.x"},
            "en": {"subtitle":"Manage mods for sobosuba", "userdata":"Godot user data:", "install":"Install ZIP…", "enable":"Enable", "disable":"Disable", "open":"Open data folder", "ready":"Ready", "installed":"Installed", "replace_title":"Replace mod?", "replace":"{name} is already installed. Replace it?", "done_title":"Installed", "done":"{name} was installed. You can enable it now.", "pick":"Select a mod ZIP", "zip":"ZIP mod packages", "choose":"Select a mod from the list first.", "choose_title":"Select a mod", "failed":"Installation failed", "action_failed":"Action failed", "status":"{count} mod package(s) · Target: sobosuba 1.3.x"},
            "cs": {"subtitle":"Spravovat mody pro sobosuba", "userdata":"Uživatelská data Godot:", "install":"Instalovat ZIP…", "enable":"Zapnout", "disable":"Vypnout", "open":"Otevřít datovou složku", "ready":"Připraveno", "installed":"Nainstalováno", "replace_title":"Nahradit mod?", "replace":"{name} už je nainstalován. Nahradit?", "done_title":"Nainstalováno", "done":"{name} byl nainstalován. Nyní jej můžeš zapnout.", "pick":"Vyber ZIP modu", "zip":"ZIP balíčky modů", "choose":"Nejprve vyber mod ze seznamu.", "choose_title":"Vybrat mod", "failed":"Instalace selhala", "action_failed":"Akce selhala", "status":"{count} balíčků modů · Cíl: sobosuba 1.3.x"},
            "es": {"subtitle":"Gestionar mods de sobosuba", "userdata":"Datos de usuario de Godot:", "install":"Instalar ZIP…", "enable":"Activar", "disable":"Desactivar", "open":"Abrir carpeta de datos", "ready":"Listo", "installed":"Instalado", "replace_title":"¿Reemplazar mod?", "replace":"{name} ya está instalado. ¿Reemplazarlo?", "done_title":"Instalado", "done":"{name} se instaló. Ya puedes activarlo.", "pick":"Selecciona un ZIP de mod", "zip":"Paquetes de mods ZIP", "choose":"Primero selecciona un mod de la lista.", "choose_title":"Seleccionar mod", "failed":"Error de instalación", "action_failed":"Error en la acción", "status":"{count} paquete(s) de mods · Objetivo: sobosuba 1.3.x"},
            "it": {"subtitle":"Gestisci le mod di sobosuba", "userdata":"Dati utente Godot:", "install":"Installa ZIP…", "enable":"Attiva", "disable":"Disattiva", "open":"Apri cartella dati", "ready":"Pronto", "installed":"Installata", "replace_title":"Sostituire la mod?", "replace":"{name} è già installata. Sostituirla?", "done_title":"Installata", "done":"{name} è stata installata. Ora puoi attivarla.", "pick":"Seleziona uno ZIP mod", "zip":"Pacchetti mod ZIP", "choose":"Seleziona prima una mod dall’elenco.", "choose_title":"Seleziona mod", "failed":"Installazione non riuscita", "action_failed":"Azione non riuscita", "status":"{count} pacchetti mod · Destinazione: sobosuba 1.3.x"},
            "ja": {"subtitle":"sobosubaのMODを管理", "userdata":"Godotユーザーデータ:", "install":"ZIPをインストール…", "enable":"有効化", "disable":"無効化", "open":"データフォルダーを開く", "ready":"準備完了", "installed":"インストール済み", "replace_title":"MODを置き換えますか？", "replace":"{name}はすでにインストールされています。置き換えますか？", "done_title":"インストール完了", "done":"{name}をインストールしました。有効化できます。", "pick":"MODのZIPを選択", "zip":"ZIP MODパッケージ", "choose":"まずリストからMODを選択してください。", "choose_title":"MODを選択", "failed":"インストールに失敗しました", "action_failed":"操作に失敗しました", "status":"MODパッケージ{count}個 · 対象: sobosuba 1.3.x"},
            "pl": {"subtitle":"Zarządzaj modami do sobosuba", "userdata":"Dane użytkownika Godot:", "install":"Zainstaluj ZIP…", "enable":"Włącz", "disable":"Wyłącz", "open":"Otwórz folder danych", "ready":"Gotowe", "installed":"Zainstalowano", "replace_title":"Zastąpić mod?", "replace":"{name} jest już zainstalowany. Zastąpić?", "done_title":"Zainstalowano", "done":"Zainstalowano {name}. Możesz go teraz włączyć.", "pick":"Wybierz ZIP moda", "zip":"Pakiety modów ZIP", "choose":"Najpierw wybierz mod z listy.", "choose_title":"Wybierz mod", "failed":"Instalacja nie powiodła się", "action_failed":"Operacja nie powiodła się", "status":"Pakiety modów: {count} · Cel: sobosuba 1.3.x"},
            "ru": {"subtitle":"Управление модами для sobosuba", "userdata":"Пользовательские данные Godot:", "install":"Установить ZIP…", "enable":"Включить", "disable":"Отключить", "open":"Открыть папку данных", "ready":"Готово", "installed":"Установлен", "replace_title":"Заменить мод?", "replace":"{name} уже установлен. Заменить?", "done_title":"Установлен", "done":"{name} установлен. Теперь его можно включить.", "pick":"Выберите ZIP-файл мода", "zip":"ZIP-пакеты модов", "choose":"Сначала выберите мод из списка.", "choose_title":"Выбрать мод", "failed":"Не удалось установить", "action_failed":"Действие не выполнено", "status":"Пакетов модов: {count} · Цель: sobosuba 1.3.x"},
            "sr": {"subtitle":"Upravljaj modovima za sobosuba", "userdata":"Godot korisnički podaci:", "install":"Instaliraj ZIP…", "enable":"Uključi", "disable":"Isključi", "open":"Otvori fasciklu sa podacima", "ready":"Spremno", "installed":"Instalirano", "replace_title":"Zameniti mod?", "replace":"{name} je već instaliran. Zameniti?", "done_title":"Instalirano", "done":"{name} je instaliran. Sada ga možeš uključiti.", "pick":"Izaberi ZIP moda", "zip":"ZIP paketi modova", "choose":"Prvo izaberi mod sa spiska.", "choose_title":"Izaberi mod", "failed":"Instalacija nije uspela", "action_failed":"Radnja nije uspela", "status":"Broj mod paketa: {count} · Cilj: sobosuba 1.3.x"},
            "zh_cn": {"subtitle":"管理 sobosuba 模组", "userdata":"Godot 用户数据：", "install":"安装 ZIP…", "enable":"启用", "disable":"停用", "open":"打开数据文件夹", "ready":"就绪", "installed":"已安装", "replace_title":"替换模组？", "replace":"{name} 已安装。要替换吗？", "done_title":"已安装", "done":"已安装 {name}。现在可以启用。", "pick":"选择模组 ZIP", "zip":"ZIP 模组包", "choose":"请先从列表中选择一个模组。", "choose_title":"选择模组", "failed":"安装失败", "action_failed":"操作失败", "status":"模组包数量：{count} · 目标：sobosuba 1.3.x"},
            "zh_tw": {"subtitle":"管理 sobosuba 模組", "userdata":"Godot 使用者資料：", "install":"安裝 ZIP…", "enable":"啟用", "disable":"停用", "open":"開啟資料資料夾", "ready":"就緒", "installed":"已安裝", "replace_title":"取代模組？", "replace":"{name} 已安裝。要取代嗎？", "done_title":"已安裝", "done":"已安裝 {name}。現在可以啟用。", "pick":"選擇模組 ZIP", "zip":"ZIP 模組包", "choose":"請先從清單選擇一個模組。", "choose_title":"選擇模組", "failed":"安裝失敗", "action_failed":"操作失敗", "status":"模組包數量：{count} · 目標：sobosuba 1.3.x"}
        }
        return words.get(self.language, words["en"]).get(key, key)

    def _read_state(self) -> dict[str, dict]:
        try:
            state = json.loads(self.state_file.read_text(encoding="utf-8"))
            return state if isinstance(state, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _save_state(self) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(self.state, indent=2, ensure_ascii=False), encoding="utf-8")

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="SoboLoader", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(root, text=self.tr("subtitle"), foreground="#666").pack(anchor="w", pady=(0, 12))

        path_row = ttk.Frame(root)
        path_row.pack(fill="x", pady=(0, 10))
        ttk.Label(path_row, text=self.tr("userdata")).pack(side="left")
        self.path_label = ttk.Label(path_row, text=str(self.data_dir), foreground="#555")
        self.path_label.pack(side="left", padx=(8, 0))

        columns = ("name", "version", "status")
        self.table = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
        self.table.heading("name", text="Mod")
        self.table.heading("version", text="Version")
        self.table.heading("status", text="Status")
        self.table.column("name", width=320)
        self.table.column("version", width=110, anchor="center")
        self.table.column("status", width=140, anchor="center")
        self.table.pack(fill="both", expand=True)

        buttons = ttk.Frame(root)
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(buttons, text=self.tr("install"), command=self.install_zip).pack(side="left")
        ttk.Button(buttons, text=self.tr("enable"), command=lambda: self.set_enabled(True)).pack(side="left", padx=6)
        ttk.Button(buttons, text=self.tr("disable"), command=lambda: self.set_enabled(False)).pack(side="left")
        ttk.Button(buttons, text=self.tr("open"), command=self.open_data_dir).pack(side="right")
        self.status = ttk.Label(root, text=self.tr("ready"), foreground="#555")
        self.status.pack(anchor="w", pady=(8, 0))

    def refresh(self) -> None:
        self.table.delete(*self.table.get_children())
        self.store.mkdir(parents=True, exist_ok=True)
        for folder in sorted(self.store.iterdir()):
            manifest_path = folder / "manifest.json"
            if not folder.is_dir() or not manifest_path.is_file():
                continue
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                mod_id = manifest["id"]
                name = manifest.get("name", mod_id)
                version = str(manifest.get("version", "?"))
            except (OSError, json.JSONDecodeError, KeyError, TypeError):
                continue
            enabled = bool(self.state.get(mod_id, {}).get("enabled"))
            self.table.insert("", "end", iid=mod_id, values=(name, version, "Aktiv" if enabled else "Inaktiv"))
        self.status.configure(text=self.tr("status").format(count=len(self.table.get_children())))

    def install_zip(self) -> None:
        archive = filedialog.askopenfilename(title=self.tr("pick"), filetypes=[(self.tr("zip"), "*.zip")])
        if not archive:
            return
        try:
            manifest = self._install_archive(Path(archive))
            messagebox.showinfo(self.tr("done_title"), self.tr("done").format(name=manifest['name']))
        except (OSError, ValueError, KeyError, zipfile.BadZipFile, json.JSONDecodeError) as error:
            messagebox.showerror(self.tr("failed"), str(error))

    def _install_archive(self, archive: Path) -> dict:
        manifest, payload_files = self._inspect_zip(archive)
        mod_id = manifest["id"]
        destination = self.store / mod_id
        if destination.exists() and self.state.get(mod_id, {}).get("enabled"):
            self._deactivate(mod_id)
        staging = self.store / (mod_id + ".installing")
        shutil.rmtree(staging, ignore_errors=True)
        staging.mkdir(parents=True)
        for archive_name, relative in payload_files:
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(archive) as zf, zf.open(archive_name) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
        (staging / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        shutil.rmtree(destination, ignore_errors=True)
        staging.rename(destination)
        self.state.setdefault(mod_id, {"enabled": False})["enabled"] = False
        self._save_state()
        self.refresh()
        return manifest

    def _ensure_builtin_menu(self, force_enable: bool = False) -> None:
        archive = Path(sys.executable).with_name("SoboLoader-0.2.0.zip")
        if not archive.is_file():
            archive = Path(__file__).resolve().parent / "outputs" / "SoboLoader-0.2.0.zip"
        mod_id = "soboloader"
        installed = (self.store / mod_id / "manifest.json").is_file()
        try:
            if archive.is_file() and (force_enable or not installed):
                self._install_archive(archive)
                installed = True
                force_enable = True
            if installed and force_enable and not self.state.get(mod_id, {}).get("enabled"):
                self._activate(mod_id, replace_owned_files=True)
                self.state.setdefault(mod_id, {})["enabled"] = True
                self._save_state()
        except (OSError, ValueError, KeyError, zipfile.BadZipFile, json.JSONDecodeError) as error:
            self.status.configure(text=f"{self.tr('action_failed')}: {error}")

    def _inspect_zip(self, archive: Path) -> tuple[dict, list[tuple[str, Path]]]:
        with zipfile.ZipFile(archive) as zf:
            names = zf.namelist()
            manifest_names = [name for name in names if PurePosixPath(name).name == "manifest.json"]
            if len(manifest_names) != 1:
                raise ValueError("Das ZIP muss genau eine manifest.json enthalten.")
            manifest = json.loads(zf.read(manifest_names[0]).decode("utf-8"))
            mod_id = manifest.get("id", "")
            if not mod_id or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for ch in mod_id):
                raise ValueError("manifest.json braucht eine sichere, eindeutige id.")
            if not str(manifest.get("game_version", "")).startswith("1.3"):
                raise ValueError("Dieses erste SoboLoader-Release unterstützt Modpakete für sobosuba 1.3.x.")
            files = manifest.get("files")
            bootstrap = manifest.get("bootstrap")
            if not isinstance(files, list) or not files or not isinstance(bootstrap, str):
                raise ValueError("manifest.json braucht 'files' (Liste) und 'bootstrap' (Pfad in files).")
            payload: list[tuple[str, Path]] = []
            seen: set[str] = set()
            for entry in files:
                if not isinstance(entry, dict) or not isinstance(entry.get("source"), str) or not isinstance(entry.get("target"), str):
                    raise ValueError("Jeder files-Eintrag braucht source und target.")
                source_name = entry["source"]
                source_relative = safe_relative(source_name)
                target = safe_relative(entry["target"])
                if source_name not in names or source_name.endswith("/"):
                    raise ValueError(f"Datei fehlt im ZIP: {source_name}")
                if target.as_posix() in seen:
                    raise ValueError(f"Zielpfad doppelt: {target}")
                seen.add(target.as_posix())
                payload.append((source_name, source_relative))
            bootstrap_rel = safe_relative(bootstrap)
            if bootstrap_rel.as_posix() not in seen or bootstrap_rel.parts[0] != "styles" or bootstrap_rel.suffix != ".tres":
                raise ValueError("bootstrap muss auf eine .tres-Datei unter styles/ zeigen, die auch in files eingetragen ist.")
            if manifest.get("name") is None:
                manifest["name"] = mod_id
            return manifest, payload

    def set_enabled(self, enabled: bool) -> None:
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo(self.tr("choose_title"), self.tr("choose"))
            return
        mod_id = selection[0]
        try:
            if enabled:
                self._activate(mod_id)
            else:
                self._deactivate(mod_id)
            self.state.setdefault(mod_id, {})["enabled"] = enabled
            self._save_state()
            self.refresh()
        except (OSError, ValueError, json.JSONDecodeError) as error:
            messagebox.showerror(self.tr("action_failed"), str(error))

    def _load_manifest(self, mod_id: str) -> dict:
        folder = self.store / mod_id
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        for item in manifest["files"]:
            safe_relative(item["target"])
        return manifest

    def _activate(self, mod_id: str, replace_owned_files: bool = False) -> None:
        manifest = self._load_manifest(mod_id)
        boot = safe_relative(manifest["bootstrap"]).as_posix()
        enabled_targets = {row["target"] for mid, state in self.state.items() if mid != mod_id and state.get("enabled") for row in self._load_manifest(mid)["files"]}
        targets = [row["target"] for row in manifest["files"]]
        clashes = sorted(set(targets) & enabled_targets)
        if clashes:
            raise ValueError("Zielpfad bereits von einem anderen aktiven Mod belegt: " + ", ".join(clashes))
        for entry in manifest["files"]:
            relative = safe_relative(entry["target"])
            source = self.store / mod_id / safe_relative(entry["source"])
            if not source.is_file():
                raise ValueError(f"Installierte Moddatei fehlt: {entry['source']}")
            target = self.data_dir / relative
            if target.exists() and not self.state.get(mod_id, {}).get("enabled") and not replace_owned_files:
                raise ValueError(f"Zieldatei existiert bereits; nichts wurde überschrieben: {relative}")
        for entry in manifest["files"]:
            relative = safe_relative(entry["target"])
            target = self.data_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.store / mod_id / safe_relative(entry["source"]), target)
        if not (self.data_dir / safe_relative(boot)).is_file():
            raise ValueError("Bootstrap-Datei wurde nicht installiert.")

    def _deactivate(self, mod_id: str) -> None:
        manifest = self._load_manifest(mod_id)
        for entry in manifest["files"]:
            target = self.data_dir / safe_relative(entry["target"])
            if target.is_file():
                target.unlink()
        styles = self.data_dir / "styles"
        if styles.exists():
            for parent in sorted((path for path in styles.rglob("*") if path.is_dir()), reverse=True):
                try:
                    parent.rmdir()
                except OSError:
                    pass

    def open_data_dir(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(self.data_dir)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.spawnlp(os.P_NOWAIT, "open", "open", str(self.data_dir))
            else:
                os.spawnlp(os.P_NOWAIT, "xdg-open", "xdg-open", str(self.data_dir))
        except OSError as error:
            messagebox.showerror("Ordner öffnen", str(error))


if __name__ == "__main__":
    SoboLoader().mainloop()

