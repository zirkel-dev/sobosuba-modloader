extends MenuScreen

const MENU_BUTTON := preload("res://ui/button/sobo_menu_button.tscn")
const LANG_FILE := "user://modloader/game_language.txt"

static var _status_dialog: AcceptDialog

static func _log(message: String) -> void:
	var file := FileAccess.open("user://modloader/bootstrap.log", FileAccess.READ_WRITE)
	if file:
		file.seek_end()
		file.store_line(message)
		file.flush()


static func install(tree: SceneTree) -> void:
	_log("install callback entered")
	while Menu._0 == null:
		await tree.process_frame
	if not Menu._0.is_node_ready():
		await Menu._0.ready
	_log("main menu ready")

	_save_game_language()
	var game_menu = Menu._0
	var settings_screen: MenuScreen = game_menu.get_settings_screen()
	var reference_button: Control = settings_screen.get("input_btn")
	if reference_button == null:
		_log("settings input_btn landmark missing")
		push_warning("SoboLoader: settings menu landmark was not found")
		return

	var button_parent := reference_button.get_parent()
	if button_parent.has_node("SoboLoaderButton"):
		_log("button already exists")
		return

	var button: SoboMenuButton = MENU_BUTTON.instantiate()
	button.name = "SoboLoaderButton"
	button.label.text = _text("mods")
	button.tooltip_text = _text("tooltip")
	button.release_press.connect(func() -> void:
		_save_game_language()
		button.label.text = _text("mods")
		button.tooltip_text = _text("tooltip")
		_show_status(tree))
	button_parent.add_child(button)
	button_parent.move_child(button, reference_button.get_index() + 1)
	var half_height := button.get_combined_minimum_size().y / 2.0
	button_parent.offset_top += half_height
	button_parent.offset_bottom += half_height
	_log("Mods button added to settings screen")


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
		"en": {"mods":"mods", "tooltip":"Open the mods menu", "title":"Mods", "installed":"Installed mods:", "none":"No mods are installed.", "manage":"Use SoboLoader on your desktop to install or change mods. Changes take effect after restarting the game.", "enabled":"Enabled", "disabled":"Disabled"},
		"de": {"mods":"Mods", "tooltip":"Mod-Menü öffnen", "title":"Mods", "installed":"Installierte Mods:", "none":"Keine Mods installiert.", "manage":"Installiere und verwalte Mods mit SoboLoader auf dem Desktop. Änderungen gelten nach einem Neustart des Spiels.", "enabled":"Aktiv", "disabled":"Inaktiv"},
		"cs": {"mods":"Mody", "tooltip":"Otevřít nabídku modů", "title":"Mody", "installed":"Nainstalované mody:", "none":"Nejsou nainstalovány žádné mody.", "manage":"Mody instalujte a spravujte v desktopovém SoboLoaderu. Změny se projeví po restartu hry.", "enabled":"Zapnuto", "disabled":"Vypnuto"},
		"es": {"mods":"Mods", "tooltip":"Abrir el menú de mods", "title":"Mods", "installed":"Mods instalados:", "none":"No hay mods instalados.", "manage":"Instala y administra mods con SoboLoader en el escritorio. Los cambios se aplican al reiniciar el juego.", "enabled":"Activado", "disabled":"Desactivado"},
		"it": {"mods":"Mod", "tooltip":"Apri il menu delle mod", "title":"Mod", "installed":"Mod installate:", "none":"Nessuna mod installata.", "manage":"Installa e gestisci le mod con SoboLoader sul desktop. Le modifiche avranno effetto al riavvio del gioco.", "enabled":"Attiva", "disabled":"Disattiva"},
		"ja": {"mods":"MOD", "tooltip":"MODメニューを開く", "title":"MOD", "installed":"インストール済みMOD:", "none":"インストール済みMODはありません。", "manage":"デスクトップ版SoboLoaderでMODをインストール・管理できます。変更はゲームの再起動後に反映されます。", "enabled":"有効", "disabled":"無効"},
		"pl": {"mods":"Mody", "tooltip":"Otwórz menu modów", "title":"Mody", "installed":"Zainstalowane mody:", "none":"Brak zainstalowanych modów.", "manage":"Instaluj i zarządzaj modami w SoboLoaderze na komputerze. Zmiany zaczną działać po ponownym uruchomieniu gry.", "enabled":"Włączony", "disabled":"Wyłączony"},
		"ru": {"mods":"Моды", "tooltip":"Открыть меню модов", "title":"Моды", "installed":"Установленные моды:", "none":"Моды не установлены.", "manage":"Устанавливайте моды и управляйте ими в SoboLoader на компьютере. Изменения вступят в силу после перезапуска игры.", "enabled":"Включён", "disabled":"Выключен"},
		"sr": {"mods":"Modovi", "tooltip":"Otvori meni modova", "title":"Modovi", "installed":"Instalirani modovi:", "none":"Nema instaliranih modova.", "manage":"Instaliraj i upravljaj modovima u desktop aplikaciji SoboLoader. Promene stupaju na snagu nakon ponovnog pokretanja igre.", "enabled":"Uključen", "disabled":"Isključen"},
		"zh_cn": {"mods":"模组", "tooltip":"打开模组菜单", "title":"模组", "installed":"已安装的模组：", "none":"没有已安装的模组。", "manage":"请在桌面版 SoboLoader 中安装和管理模组。更改将在重启游戏后生效。", "enabled":"已启用", "disabled":"已停用"},
		"zh_tw": {"mods":"模組", "tooltip":"開啟模組選單", "title":"模組", "installed":"已安裝的模組：", "none":"沒有已安裝的模組。", "manage":"請在桌面版 SoboLoader 中安裝和管理模組。變更將在重新啟動遊戲後生效。", "enabled":"已啟用", "disabled":"已停用"}
	}
	var catalog: Dictionary = words.get(language, words["en"])
	return str(catalog.get(key, words["en"].get(key, key)))

