# SoboLoader-Ingame-Menü

Dieses Modpaket ist für sobosuba 1.3.11. Nach der Installation und Aktivierung fügt es beim Start unter **Einstellungen** den Punkt **Mods** ein. Dort siehst du die installierten Mods und ob sie aktiv sind. Die Texte wechseln mit der in sobosuba eingestellten Sprache (Deutsch, Englisch, Tschechisch, Spanisch, Italienisch, Japanisch, Polnisch, Russisch, Serbisch sowie vereinfachtes und traditionelles Chinesisch).

Der Mod liest `user://modloader/state.json` und die Paketmanifeste. Die aktuelle Locale wird nach `user://modloader/game_language.txt` geschrieben, damit die Desktop-Verwaltung sie beim nächsten Start übernehmen kann.

Aktivierung/Deaktivierung geschieht in der Desktop-App. Der Spielstart lädt Bootstraps; Änderungen an den Dateien während einer laufenden Partie werden daher erst beim Neustart wirksam.

## Dateien

- `ingame_menu.gd` wartet auf das sobosuba-Menü und hängt den Menüpunkt an die Einstellungen.
- `bootstrap.tres` lädt das Skript beim Start aus dem Godot-Benutzerdatenordner.
- `manifest.json` beschreibt das Paket für den SoboLoader-Installer.

Das Spiel muss separat installiert sein. Dieses Paket enthält keine Spieldateien.

