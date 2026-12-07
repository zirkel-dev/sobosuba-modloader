extends MenuScreen

const MENU_BUTTON := preload("res://ui/button/sobo_menu_button.tscn")
const LANG_FILE := "user://modloader/game_language.txt"

static var _status_dialog: AcceptDialog


static func install(tree: SceneTree) -> void:
	while Menu._0 == null:
		await tree.process_frame
	if not Menu._0.is_node_ready():
		await Menu._0.ready

	_save_game_language()
	var game_menu = Menu._0
	var settings_screen: MenuScreen = game_menu.get_settings_screen()
	var reference_button: Control = settings_screen.get("input_btn")
	if reference_button == null:
		push_warning("SoboLoader: settings menu landmark was not found")
		return

	var button_parent := reference_button.get_parent()
	if button_parent.has_node("SoboLoaderButton"):
		return

	var button: SoboMenuButton = MENU_BUTTON.instantiate()
	button.name = "SoboLoaderButton"
	button.label.text = _text("menu")
	button.tooltip_text = _text("tooltip")
	button.release_press.connect(func() -> void:
		_save_game_language()
		button.label.text = _text("menu")
		button.tooltip_text = _text("tooltip")
		_show_status(tree))
	button_parent.add_child(button)
	button_parent.move_child(button, reference_button.get_index() + 1)
	var half_height := button.get_combined_minimum_size().y / 2.0
	button_parent.offset_top += half_height
	button_parent.offset_bottom += half_height


static func _save_game_language() -> void:
	var folder := DirAccess.open("user://")
	if folder:
		folder.make_dir_recursive("modloader")
	var file := FileAccess.open(LANG_FILE, FileAccess.WRITE)
	if file:
		file.store_string(TranslationServer.get_locale())


static func _show_status(tree: SceneTree) -> void:
	if not is_instance_valid(_status_dialog):
		_status_dialog = AcceptDialog.new()
		_status_dialog.name = "SoboLoaderStatus"
		_status_dialog.theme = load("res://ui/theme.tres")
		tree.root.add_child(_status_dialog)
	_status_dialog.title = _text("title")
	_status_dialog.dialog_text = _make_status_text()
	_status_dialog.popup_centered(Vector2i(640, 480))


static func _make_status_text() -> String:
	var lines: PackedStringArray = [_text("installed")]
	var file := FileAccess.open("user://modloader/state.json", FileAccess.READ)
	if file == null:
		lines.append(_text("none"))
		lines.append("")
		lines.append(_text("manage"))
		return "\n".join(lines)

	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		lines.append(_text("none"))
		lines.append("")
		lines.append(_text("manage"))
		return "\n".join(lines)

	var mods: Dictionary = parsed
	if mods.has("mods") and typeof(mods["mods"]) == TYPE_DICTIONARY:
		mods = mods["mods"]
	if mods.is_empty():
		lines.append(_text("none"))
	else:
		for mod_id: String in mods.keys():
			var details: Dictionary = mods[mod_id]
			var label: String = str(details.get("name", mod_id))
			var manifest_file := FileAccess.open("user://modloader/packages/%s/manifest.json" % mod_id, FileAccess.READ)
			if manifest_file:
				var manifest: Variant = JSON.parse_string(manifest_file.get_as_text())
				if typeof(manifest) == TYPE_DICTIONARY:
					label = str(manifest.get("name", label))
			var status_key := "enabled" if bool(details.get("enabled", false)) else "disabled"
			lines.append("• %s — %s" % [label, _text(status_key)])
	lines.append("")
	lines.append(_text("manage"))
	return "\n".join(lines)


static func _text(key: String) -> String:
	var locale := TranslationServer.get_locale().to_lower()
	var language := locale.substr(0, 2)
	if locale.begins_with("zh_tw") or locale.begins_with("zh-hant"):
		language = "zh_tw"
	elif locale.begins_with("zh"):
		language = "zh_cn"

	var words := {
		"en": {"menu":"SoboLoader", "tooltip":"Show installed mods", "title":"SoboLoader", "installed":"Installed mods:", "none":"No mods are installed.", "manage":"Use SoboLoader on your desktop to install or change mods. Changes take effect after restarting the game.", "enabled":"Enabled", "disabled":"Disabled"},
		"de": {"menu":"SoboLoader", "tooltip":"Installierte Mods anzeigen", "title":"SoboLoader", "installed":"Installierte Mods:", "none":"Keine Mods installiert.", "manage":"Installiere und verwalte Mods mit SoboLoader auf dem Desktop. Änderungen gelten nach einem Neustart des Spiels.", "enabled":"Aktiv", "disabled":"Inaktiv"},
		"cs": {"menu":"SoboLoader", "tooltip":"Zobrazit nainstalované mody", "title":"SoboLoader", "installed":"Nainstalované mody:", "none":"Nejsou nainstalovány žádné mody.", "manage":"Mody instalujte a spravujte v desktopovém SoboLoaderu. Změny se projeví po restartu hry.", "enabled":"Zapnuto", "disabled":"Vypnuto"},
		"es": {"menu":"SoboLoader", "tooltip":"Ver mods instalados", "title":"SoboLoader", "installed":"Mods instalados:", "none":"No hay mods instalados.", "manage":"Instala y administra mods con SoboLoader en el escritorio. Los cambios se aplican al reiniciar el juego.", "enabled":"Activado", "disabled":"Desactivado"},
		"it": {"menu":"SoboLoader", "tooltip":"Mostra le mod installate", "title":"SoboLoader", "installed":"Mod installate:", "none":"Nessuna mod installata.", "manage":"Installa e gestisci le mod con SoboLoader sul desktop. Le modifiche avranno effetto al riavvio del gioco.", "enabled":"Attiva", "disabled":"Disattiva"},
		"ja": {"menu":"SoboLoader", "tooltip":"インストール済みのMODを表示", "title":"SoboLoader", "installed":"インストール済みMOD:", "none":"インストール済みのMODはありません。", "manage":"デスクトップ版SoboLoaderでMODをインストール・管理できます。変更はゲームの再起動後に反映されます。", "enabled":"有効", "disabled":"無効"},
		"pl": {"menu":"SoboLoader", "tooltip":"Pokaż zainstalowane mody", "title":"SoboLoader", "installed":"Zainstalowane mody:", "none":"Brak zainstalowanych modów.", "manage":"Instaluj i zarządzaj modami w SoboLoaderze na komputerze. Zmiany zaczną działać po ponownym uruchomieniu gry.", "enabled":"Włączony", "disabled":"Wyłączony"},
		"ru": {"menu":"SoboLoader", "tooltip":"Показать установленные моды", "title":"SoboLoader", "installed":"Установленные моды:", "none":"Моды не установлены.", "manage":"Устанавливайте моды и управляйте ими в SoboLoader на компьютере. Изменения вступят в силу после перезапуска игры.", "enabled":"Включён", "disabled":"Выключен"},
		"sr": {"menu":"SoboLoader", "tooltip":"Prikaži instalirane modove", "title":"SoboLoader", "installed":"Instalirani modovi:", "none":"Nema instaliranih modova.", "manage":"Instaliraj i upravljaj modovima u desktop aplikaciji SoboLoader. Promene stupaju na snagu nakon ponovnog pokretanja igre.", "enabled":"Uključen", "disabled":"Isključen"},
		"zh_cn": {"menu":"SoboLoader", "tooltip":"显示已安装的模组", "title":"SoboLoader", "installed":"已安装的模组：", "none":"没有已安装的模组。", "manage":"请在桌面版 SoboLoader 中安装和管理模组。更改将在重启游戏后生效。", "enabled":"已启用", "disabled":"已停用"},
		"zh_tw": {"menu":"SoboLoader", "tooltip":"顯示已安裝的模組", "title":"SoboLoader", "installed":"已安裝的模組：", "none":"沒有已安裝的模組。", "manage":"請在桌面版 SoboLoader 中安裝和管理模組。變更將在重新啟動遊戲後生效。", "enabled":"已啟用", "disabled":"已停用"}
	}
	var catalog: Dictionary = words.get(language, words["en"])
	return str(catalog.get(key, words["en"].get(key, key)))

