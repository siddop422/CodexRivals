param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectPath
)

$ErrorActionPreference = 'Stop'
$ProjectPath = (Resolve-Path -LiteralPath $ProjectPath).Path
$GamePath = Join-Path $ProjectPath 'scripts/game.gd'
$FighterPath = Join-Path $ProjectPath 'scripts/fighter.gd'
$TestPath = Join-Path $ProjectPath 'tests/smoke_test.gd'

function Replace-Exact {
    param(
        [string]$Text,
        [string]$Old,
        [string]$New,
        [string]$Label
    )

    if ($Text.Contains($New)) { return $Text }
    if (-not $Text.Contains($Old)) {
        throw "Could not apply stability patch '$Label': expected source text was not found."
    }
    return $Text.Replace($Old, $New)
}

$game = [IO.File]::ReadAllText($GamePath).Replace(([char]13).ToString() + ([char]10).ToString(), ([char]10).ToString())

$old = @'
func _ready() -> void:
'@
$new = @'
func _ready() -> void:
	# Keep UI/input alive while a match is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'always-processing controller'

$old = @'
func _process(delta: float) -> void:
'@
$new = @'
func _process(delta: float) -> void:
	# The controller stays alive during pause, but match time must remain frozen.
	if get_tree().paused:
		return
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'freeze match clock during pause'

$old = @'
			_toggle_pause()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("scoreboard")
'@
$new = @'
			_toggle_pause()
			get_viewport().set_input_as_handled()
		elif match_over:
			_leave_match()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("scoreboard")
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'Escape from results screen'

$old = @'
	_add_static_box("BlueSpawnWall", Vector3(13, 3.2, 0.8), Vector3(-29, 1.6, 0), mat_glass)
	_add_static_box("RedSpawnWall", Vector3(13, 3.2, 0.8), Vector3(29, 1.6, 0), mat_glass)
'@
$new = @'
	# Keep these shields beside the spawn pads. The old X-long boxes covered the first-person spawn view.
	_add_static_box("BlueSpawnWall", Vector3(0.8, 3.2, 13), Vector3(-32, 1.6, 0), mat_glass)
	_add_static_box("RedSpawnWall", Vector3(0.8, 3.2, 13), Vector3(32, 1.6, 0), mat_glass)
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'spawn shield position'
$game = Replace-Exact -Text $game -Old 'VERSION 0.1.0' -New 'VERSION 0.1.1' -Label 'version label'

$old = @'
	_add_menu_button("BACK WITHOUT SAVING", func(): _show_home())
'@
$new = @'
	if pause_open:
		_add_menu_button("BACK TO PAUSE MENU", Callable(self, "_show_pause_menu"))
	else:
		_add_menu_button("BACK WITHOUT SAVING", func(): _show_home())
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'pause settings navigation'

$old = @'
	if menu_camera:
		menu_camera.current = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
'@
$new = @'
	if menu_camera and is_instance_valid(menu_camera):
		menu_camera.current = false
	if player and is_instance_valid(player) and player.camera:
		player.camera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'activate first-person camera'

$old = @'
	fighter.position = spawn
	add_child(fighter)
'@
$new = @'
	fighter.position = spawn
	# Fighters pause with the match; the Game controller and UI remain responsive.
	fighter.process_mode = Node.PROCESS_MODE_PAUSABLE
	if match_mode == "TDM":
		fighter.rotation.y = -PI / 2.0 if team_id % 2 == 0 else PI / 2.0
	else:
		var toward_center := Vector3(-spawn.x, 0.0, -spawn.z)
		fighter.rotation.y = atan2(-toward_center.x, -toward_center.z)
	add_child(fighter)
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'fighter pause mode and spawn facing'
$game = Replace-Exact -Text $game -Old 'Vector3(rng.randf_range(-27.0,27.0), 0.0, rng.randf_range(-27.0,27.0))' -New 'Vector3(rng.randf_range(-24.0,24.0), 0.0, rng.randf_range(-24.0,24.0))' -Label 'safe free-for-all spawn bounds'

$old = @'
func _show_pause_settings() -> void:
	_show_settings()
	_add_menu_button("BACK TO PAUSE MENU", Callable(self, "_show_pause_menu"))
'@
$new = @'
func _show_pause_settings() -> void:
	_show_settings()
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'single pause settings return button'

$old = @'
	if menu_camera:
		menu_camera.current = true
	_show_home()
'@
$new = @'
	if menu_camera and is_instance_valid(menu_camera):
		menu_camera.make_current()
	_show_home()
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'restore menu camera on exit'

$old = @'
	if menu_camera:
		menu_camera.current = true
	_clear_menu()
'@
$new = @'
	if menu_camera and is_instance_valid(menu_camera):
		menu_camera.make_current()
	_clear_menu()
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'restore menu camera on match end'

$old = @'
		menu_camera.position = Vector3(0, 16, 30)
		menu_camera.look_at(Vector3(0, 2, 0), Vector3.UP)
		arena_root.add_child(menu_camera)
'@
$new = @'
		menu_camera.position = Vector3(0, 16, 30)
		arena_root.add_child(menu_camera)
		menu_camera.look_at(Vector3(0, 2, 0), Vector3.UP)
'@
$game = Replace-Exact -Text $game -Old $old -New $new -Label 'aim menu camera after adding it to the scene tree'

[IO.File]::WriteAllText($GamePath, $game, [Text.UTF8Encoding]::new($false))

$fighter = [IO.File]::ReadAllText($FighterPath).Replace(([char]13).ToString() + ([char]10).ToString(), ([char]10).ToString())
$old = @'
var bot_fire_timer := 0.7
'@
$new = @'
var bot_fire_timer := 0.7
var bot_target_refresh := 0.0
var bot_cached_target: ArenaFighter
'@
$fighter = Replace-Exact -Text $fighter -Old $old -New $new -Label 'bot target cache fields'

$old = @'
	bot_fire_timer -= delta
	var target: ArenaFighter = game.find_bot_target(self)
'@
$new = @'
	bot_fire_timer -= delta
	# Refresh target selection at 12.5 Hz rather than scanning every actor each physics frame.
	bot_target_refresh -= delta
	if bot_target_refresh <= 0.0 or not is_instance_valid(bot_cached_target) or bot_cached_target.dead:
		bot_cached_target = game.find_bot_target(self)
		bot_target_refresh = 0.08
	var target: ArenaFighter = bot_cached_target
'@
$fighter = Replace-Exact -Text $fighter -Old $old -New $new -Label 'throttle bot target scans'
$old = @'
	var weapon := WEAPONS[current_weapon]
'@
$new = @'
	var weapon: Dictionary = WEAPONS[current_weapon]
'@
$fighter = Replace-Exact -Text $fighter -Old $old -New $new -Label 'explicit weapon dictionary type'

$old = @'
			var missing := int(WEAPONS[current_weapon].mag) - ammo[current_weapon]
'@
$new = @'
			var missing: int = int(WEAPONS[current_weapon].mag) - ammo[current_weapon]
'@
$fighter = Replace-Exact -Text $fighter -Old $old -New $new -Label 'explicit reload count type'

[IO.File]::WriteAllText($FighterPath, $fighter, [Text.UTF8Encoding]::new($false))

New-Item -ItemType Directory -Path (Split-Path -Parent $TestPath) -Force | Out-Null
$test = @'
extends SceneTree

const MAIN_SCENE := preload("res://scenes/main.tscn")

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, message: String) -> bool:
	if condition:
		return true
	push_error("SMOKE TEST FAILED: " + message)
	quit(1)
	return false

func _run() -> void:
	var game: Variant = MAIN_SCENE.instantiate()
	root.add_child(game)
	await process_frame
	if not _check(game.menu_camera != null and game.menu_camera.current, "main menu camera did not activate"):
		return
	if not _check(game.menu_overlay.visible, "main menu did not appear on startup"):
		return

	game._start_match("TDM")
	await process_frame
	if not _check(game.player != null and game.player.camera != null, "player or first-person camera was not created"):
		return
	if not _check(game.player.camera.current, "player camera was not made current after deployment"):
		return
	if not _check(absf(game.player.global_position.x + 32.0) > 1.0, "player spawned inside the blue spawn shield"):
		return
	if not _check(game.player.process_mode == Node.PROCESS_MODE_PAUSABLE, "fighter must pause with the scene tree"):
		return

	game._toggle_pause()
	await process_frame
	if not _check(paused and game.menu_overlay.visible and game.pause_open, "pause menu did not open"):
		return
	var frozen_time: float = game.match_time
	game._process(0.5)
	if not _check(is_equal_approx(game.match_time, frozen_time), "match clock advanced while paused"):
		return

	var escape := InputEventKey.new()
	escape.keycode = KEY_ESCAPE
	escape.physical_keycode = KEY_ESCAPE
	escape.pressed = true
	game._unhandled_input(escape)
	await process_frame
	if not _check(not paused and not game.pause_open, "Escape did not resume the match"):
		return

	game._toggle_pause()
	game._show_pause_settings()
	var has_pause_back := false
	for child in game.menu_box.get_children():
		if child is Button and child.text == "BACK TO PAUSE MENU":
			has_pause_back = true
	if not _check(has_pause_back, "pause settings did not provide a return-to-pause button"):
		return
	game._leave_match()
	await process_frame
	if not _check(not paused and not game.match_running and game.menu_overlay.visible, "leaving a paused match did not return to the main menu"):
		return

	print("SMOKE TEST PASSED: startup, camera, spawn, pause, Escape resume, settings navigation and exit")
	quit(0)
'@
[IO.File]::WriteAllText($TestPath, $test, [Text.UTF8Encoding]::new($false))

Write-Host "Codex Rivals stability fixes applied to $ProjectPath" -ForegroundColor Green
