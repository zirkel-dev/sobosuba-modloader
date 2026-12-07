# SoboLoader ZIP-Format

Eine Mod ist eine ZIP-Datei mit genau einer `manifest.json` sowie den Dateien, auf die sie verweist. ZIP-Einträge und Manifestpfade verwenden `/` als Trennzeichen. `source` bezeichnet den Ort im ZIP, `target` den Ort relativ zu `app_userdata/sobosuba`.

```json
{
  "id": "my_first_mod",
  "name": "My First Mod",
  "version": "1.0.0",
  "game_version": "1.3.11",
  "author": "Your name",
  "bootstrap": "styles/my_first_mod_bootstrap.tres",
  "files": [
    {
      "source": "package/my_first_mod_bootstrap.tres",
      "target": "styles/my_first_mod_bootstrap.tres"
    },
    {
      "source": "package/my_first_mod.gd",
      "target": "my_first_mod/my_first_mod.gd"
    }
  ]
}
```

`id` darf nur ASCII-Buchstaben, Ziffern, `_` und `-` enthalten. `game_version` muss derzeit mit `1.3` beginnen. `bootstrap` muss auf eines der `target`-Felder zeigen und eine `.tres`-Datei im Ordner `styles/` sein. Jede Datei im `files`-Array muss im ZIP vorhanden sein.

Die `.tres`-Datei muss den von sobosuba für die angegebene Spielversion erwarteten Mod-Start ausführen. Das Paketformat liefert selbst keine neue Laufzeit-API und kompiliert oder übersetzt keine Mods. Inhalte im Benutzerordner werden beim Spielstart von Godot ausgeführt; installiere nur Mods, deren Quelle du kennst.

