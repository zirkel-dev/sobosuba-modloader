# SoboLoader

Ein kleines, eigenständiges Mod-Verwaltungsprogramm für **sobosuba**. Es installiert Modpakete aus ZIP-Dateien in Godots Benutzerdatenordner und aktiviert sie über die von sobosuba 1.3.x gelesenen `styles/*.tres`-Bootstrap-Dateien.

Das enthaltene SoboLoader-Paket ergänzt beim Spielstart unter **Einstellungen** einen dauerhaften **SoboLoader**-Menüpunkt. Die Texte folgen der in sobosuba ausgewählten Sprache; die Desktop-App übernimmt die zuletzt vom Spiel gemeldete Sprache beim nächsten Start.

## Starten

Benötigt Python 3.10 oder neuer. Unter Windows genügt:

```powershell
python sobosuba_mod_manager.py
```

Die aktuelle **SoboLoader-Setup.exe** findest du in den [GitHub Releases](https://github.com/zirkel-dev/sobosuba-modloader/releases). Der Installer braucht keine separate Python-Installation: Er installiert den gebündelten Manager nach `%LOCALAPPDATA%\Programs\SoboLoader`, erstellt einen Startmenü-Eintrag und legt das Ingame-Menüpaket daneben ab. Öffne im Manager **ZIP installieren…**, wähle `SoboLoader-0.2.0.zip` und aktiviere SoboLoader. Der Ingame-Menüpunkt erscheint beim nächsten Start von sobosuba.

Es werden keine Zusatzpakete benötigt. Der Zielordner ist unter Windows `%APPDATA%\Godot\app_userdata\sobosuba`, unter Linux `~/.local/share/godot/app_userdata/sobosuba` (oder `$XDG_DATA_HOME/godot/app_userdata/sobosuba`).

## Modpakete

ZIP-Dateien benötigen genau eine `manifest.json`. Das Manifest benennt Dateien im ZIP (`source`) und deren relative Ziele im Godot-Benutzerdatenordner (`target`). Die Bootstrap-Datei muss als `.tres` unter `styles/` installiert werden. Beispiel und Feldbeschreibung stehen in [docs/package-format.md](docs/package-format.md).

Der Manager prüft Pfade auf Ausbrüche aus dem Zielordner und blockiert Pfadkonflikte mit anderen aktiven Mods. Er überschreibt keine bereits vorhandene Zieldatei. Deaktivieren entfernt nur die Dateien, die im Manifest dieses Mods eingetragen sind.

## Aktueller Umfang

- Ziel: sobosuba 1.3.x unter Windows, Linux und macOS.
- ZIP installieren, Mods aktivieren/deaktivieren und den Benutzerdatenordner öffnen.
- Der Ingame-Menüpunkt zeigt installierte Mods und ihren Aktivierungsstatus. Installieren und Aktivieren/Deaktivieren erfolgt in der Desktop-App und wird beim nächsten Spielstart wirksam.
- Es ist kein allgemeiner Script-Injector: Ein Mod braucht weiterhin einen für die jeweilige Spielversion gültigen sobosuba-`styles/*.tres`-Bootstrap.
- Die lokalen Spieldateien waren in der Entwicklungsumgebung nicht vorhanden, daher ist die Einbindung in einem installierten Spiel noch nicht praktisch geprüft.

Ein bestehender Community-Manager befindet sich unter [T0y-9n/sobosuba-mods](https://github.com/T0y-9n/sobosuba-mods). Dieses Projekt ist separat geschrieben und verwendet ein eigenes, dokumentiertes ZIP-Manifest.

