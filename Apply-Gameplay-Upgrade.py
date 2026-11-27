#!/usr/bin/env python3
"""Apply Codex Rivals v0.1.2 combat-balance and 3D-model upgrades."""
from __future__ import annotations
import sys
from pathlib import Path


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if new in text:
        return text
    if old in text:
        return text.replace(old, new, 1)
    raise SystemExit(f"Patch failed ({label}): expected source block not found")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python Apply-Gameplay-Upgrade.py <CodexRivals-project-folder>")
    root = Path(sys.argv[1]).resolve()
    fighter_path = root / "scripts" / "fighter.gd"
    game_path = root / "scripts" / "game.gd"
    test_path = root / "tests" / "smoke_test.gd"
    if not fighter_path.is_file() or not game_path.is_file() or not test_path.is_file():
        raise SystemExit("The supplied folder is not a complete Codex Rivals source project")

    fighter = fighter_path.read_text(encoding="utf-8")
    game = game_path.read_text(encoding="utf-8")

    # Casual combat: higher player/allied health, less durable enemies,
    # slower and less accurate bots, less bot damage, regeneration and spawn protection.
    if 'var spawn_protect_timer := 0.0\n' not in fighter:
        fighter = replace_once(
            fighter,
            'var bot_cached_target: ArenaFighter\n',
            'var bot_cached_target: ArenaFighter\nvar spawn_protect_timer := 0.0\n',
            "spawn protection state",
        )
    fighter = replace_once(
        fighter,
        'team = team_id\n\tcallsign = name_tag\n',
        'team = team_id\n\tcallsign = name_tag\n\tif is_local:\n\t\tmax_health = 190.0\n\telif game.match_mode == "TDM":\n\t\tmax_health = 178.0 if team_id % 2 == 0 else 150.0\n\telse:\n\t\tmax_health = 165.0\n\thealth = max_health\n\tspawn_protect_timer = 4.0 if is_local else 2.8\n\tbot_fire_timer = 1.25 if is_bot else 0.7\n',
        "combat health setup",
    )
    fighter = replace_once(
        fighter,
        '\tfire_cooldown = maxf(0.0, fire_cooldown - delta)\n',
        '\tspawn_protect_timer = maxf(0.0, spawn_protect_timer - delta)\n\tfire_cooldown = maxf(0.0, fire_cooldown - delta)\n',
        "spawn protection timer",
    )
    fighter = replace_once(
        fighter,
        'if health < max_health and Time.get_ticks_msec() * 0.001 - last_damage_time > 5.5:\n\t\thealth = minf(max_health, health + 8.0 * delta)',
        'if health < max_health and Time.get_ticks_msec() * 0.001 - last_damage_time > 2.8:\n\t\thealth = minf(max_health, health + 18.0 * delta)',
        "health regeneration",
    )
    fighter = replace_once(
        fighter,
        '\t\tbot_target_refresh = 0.08\n',
        '\t\tbot_target_refresh = 0.20\n',
        "calmer AI target refresh",
    )
    fighter = replace_once(
        fighter,
        '\tif is_local:\n\t\tgame.on_player_damaged(amount, attacker)',
        '\tif is_local:\n\t\tgame.on_player_damaged(applied_damage, attacker)',
        "report reduced incoming damage accurately",
    )
    fighter = replace_once(
        fighter,
        '\tif bot_fire_timer <= 0.0 and distance < float(WEAPONS[current_weapon].range) * 0.82:\n',
        '\tif bot_fire_timer <= 0.0 and distance < float(WEAPONS[current_weapon].range) * 0.78:\n',
        "bot engagement range",
    )
    fighter = replace_once(
        fighter,
        '\t\tif angle < 0.33:\n\t\t\t_try_fire(target)\n\t\t\tbot_fire_timer = float(WEAPONS[current_weapon].rate) * rng.randf_range(2.2, 4.4)\n\t\telse:\n\t\t\tbot_fire_timer = 0.16',
        '\t\tif angle < 0.19:\n\t\t\t_try_fire(target)\n\t\t\tbot_fire_timer = float(WEAPONS[current_weapon].rate) * rng.randf_range(4.8, 6.8)\n\t\telse:\n\t\t\tbot_fire_timer = 0.24',
        "bot aim and fire cadence",
    )
    fighter = replace_once(
        fighter,
        'var spread := float(weapon.spread)\n',
        'var spread := float(weapon.spread) * (2.2 if is_bot else 1.0)\n',
        "bot shot spread",
    )
    fighter = replace_once(
        fighter,
        'func apply_hit(amount: float, attacker: ArenaFighter) -> void:\n\tif dead or attacker == self or attacker.team == team:\n\t\treturn\n\thealth = maxf(0.0, health - amount)\n\tlast_damage_time = Time.get_ticks_msec() * 0.001',
        'func apply_hit(amount: float, attacker: ArenaFighter) -> void:\n\tif dead or attacker == self or attacker.team == team or spawn_protect_timer > 0.0:\n\t\treturn\n\tvar applied_damage := amount * (0.52 if attacker.is_bot else 1.0)\n\thealth = maxf(0.0, health - applied_damage)\n\tlast_damage_time = Time.get_ticks_msec() * 0.001',
        "AI damage reduction and spawn protection",
    )
    fighter = replace_once(
        fighter,
        '\trespawn_timer = 2.4\n\tvelocity = Vector3.ZERO',
        '\trespawn_timer = 2.4\n\tspawn_protect_timer = 2.5\n\tvelocity = Vector3.ZERO',
        "respawn shield",
    )
    fighter = replace_once(
        fighter,
        'const WEAPONS := [\n\t{"name":"VANGUARD AR", "damage":22.0,',
        'const WEAPONS := [\n\t{"name":"VANGUARD AR", "damage":26.0,',
        "player assault rifle damage",
    )

    # Visible third-person weapon for AI actors and the intro operative.
    fighter = replace_once(
        fighter,
        '\telse:\n\t\tbody_root.visible = true\n\tyaw = rotation.y',
        '\telse:\n\t\tbody_root.visible = true\n\t\t_create_world_weapon()\n\tyaw = rotation.y',
        "third-person weapon attachment",
    )
    world_weapon = '''func _create_world_weapon() -> void:
\tweapon_root = Node3D.new()
\tweapon_root.name = "WorldWeapon"
\tweapon_root.position = Vector3(0.34, 0.84, -0.24)
\tbody_root.add_child(weapon_root)
\t_build_weapon_mesh()

'''
    fighter = replace_once(
        fighter,
        'func _build_weapon_mesh() -> void:\n',
        world_weapon + 'func _build_weapon_mesh() -> void:\n',
        "world weapon builder",
    )

    # Add modular hard-surface detail to helmet, chest rig, pack, arms and legs.
    detail_block = '''
\t# Additional hard-surface detail: comms, layered rig, utility pouches and leg protection.
\t_make_box(body_root, "HelmetEarL", Vector3(0.12, 0.19, 0.20), Vector3(-0.265, 1.86, 0.02), armor_dark)
\t_make_box(body_root, "HelmetEarR", Vector3(0.12, 0.19, 0.20), Vector3(0.265, 1.86, 0.02), armor_dark)
\t_make_box(body_root, "HelmetBrow", Vector3(0.44, 0.055, 0.12), Vector3(0, 1.78, -0.22), trim)
\t_make_box(body_root, "VisorLeftSensor", Vector3(0.045, 0.07, 0.025), Vector3(-0.13, 1.75, -0.229), game.mat_visor)
\t_make_box(body_root, "VisorRightSensor", Vector3(0.045, 0.07, 0.025), Vector3(0.13, 1.75, -0.229), game.mat_visor)
\t_make_cylinder(body_root, "PackAntenna", 0.018, 0.44, Vector3(0.16, 1.69, 0.30), armor_dark)
\t_make_box(body_root, "PackRadioPanel", Vector3(0.30, 0.24, 0.045), Vector3(0, 1.24, 0.355), armor)
\t_make_box(body_root, "RadioScreen", Vector3(0.17, 0.10, 0.018), Vector3(0, 1.28, 0.382), visor)
\t_make_box(body_root, "ChestRigTop", Vector3(0.52, 0.11, 0.10), Vector3(0, 1.49, -0.16), armor_dark)
\tfor pouch_x in [-0.19, 0.0, 0.19]:
\t\t_make_box(body_root, "ChestMagazinePouch", Vector3(0.15, 0.19, 0.12), Vector3(pouch_x, 1.06, -0.255), armor)
\t\t_make_box(body_root, "ChestPouchLatch", Vector3(0.09, 0.035, 0.025), Vector3(pouch_x, 1.12, -0.324), trim)
\t_make_box(body_root, "BeltBuckle", Vector3(0.18, 0.13, 0.055), Vector3(0, 0.75, -0.205), trim)
\t_make_box(body_root, "UtilityPouchL", Vector3(0.19, 0.24, 0.18), Vector3(-0.38, 0.77, -0.03), armor_dark)
\t_make_box(body_root, "UtilityPouchR", Vector3(0.19, 0.24, 0.18), Vector3(0.38, 0.77, -0.03), armor_dark)
\t_make_box(body_root, "ThighPlateL", Vector3(0.29, 0.34, 0.12), Vector3(-0.20, 0.64, -0.16), armor_dark)
\t_make_box(body_root, "ThighPlateR", Vector3(0.29, 0.34, 0.12), Vector3(0.20, 0.64, -0.16), armor_dark)
\t_make_box(body_root, "ShinGuardL", Vector3(0.24, 0.28, 0.12), Vector3(-0.19, 0.28, -0.18), armor)
\t_make_box(body_root, "ShinGuardR", Vector3(0.24, 0.28, 0.12), Vector3(0.19, 0.28, -0.18), armor)
\t_make_box(body_root, "BootSoleL", Vector3(0.30, 0.055, 0.44), Vector3(-0.19, 0.035, -0.075), armor_dark)
\t_make_box(body_root, "BootSoleR", Vector3(0.30, 0.055, 0.44), Vector3(0.19, 0.035, -0.075), armor_dark)
\tvar chest_strap := _make_box(body_root, "ChestHarnessStrap", Vector3(0.09, 0.56, 0.055), Vector3(0.28, 1.28, -0.285), armor_dark)
\tchest_strap.rotation.z = -0.20
\tfor arm in [arm_l, arm_r]:
\t\t_make_box(arm, "ElbowGuard", Vector3(0.25, 0.17, 0.26), Vector3(0, -0.36, -0.03), armor)
\t\t_make_box(arm, "Glove", Vector3(0.24, 0.15, 0.22), Vector3(0, -0.59, -0.07), armor_dark)
\t\t_make_box(arm, "GloveKnucklePlate", Vector3(0.18, 0.045, 0.10), Vector3(0, -0.57, -0.16), trim)
'''
    fighter = replace_once(
        fighter,
        '\t_make_box(body_root, "TeamMark", Vector3(0.22, 0.16, 0.025), Vector3(0, 1.45, 0.345), trim)\n',
        '\t_make_box(body_root, "TeamMark", Vector3(0.22, 0.16, 0.025), Vector3(0, 1.45, 0.345), trim)\n' + detail_block,
        "operative model detail pass",
    )

    # Add readable weapon hardware to the AR, shotgun and DMR.
    fighter = replace_once(
        fighter,
        '\t\t_make_box(weapon_root, "RifleSight", Vector3(0.08, 0.13, 0.09), Vector3(0, 0.19, -0.18), glow)\n',
        '\t\t_make_box(weapon_root, "RifleSight", Vector3(0.08, 0.13, 0.09), Vector3(0, 0.19, -0.18), glow)\n'
        '\t\t_make_box(weapon_root, "RifleGrip", Vector3(0.13, 0.23, 0.16), Vector3(0, -0.18, 0.15), dark)\n'
        '\t\t_make_box(weapon_root, "RifleTriggerGuard", Vector3(0.17, 0.045, 0.16), Vector3(0, -0.16, -0.12), glow)\n'
        '\t\t_make_box(weapon_root, "RifleEjectionPort", Vector3(0.025, 0.075, 0.17), Vector3(0.108, 0.015, -0.04), dark)\n'
        '\t\t_make_box(weapon_root, "RifleSideRail", Vector3(0.035, 0.08, 0.28), Vector3(0.105, -0.01, -0.34), glow)\n'
        '\t\t_make_box(weapon_root, "RifleChargingHandle", Vector3(0.07, 0.07, 0.18), Vector3(-0.105, 0.12, 0.12), dark)\n'
        '\t\tfor rail_index in range(4):\n'
        '\t\t\t_make_box(weapon_root, "RifleHandguardRib", Vector3(0.19, 0.025, 0.035), Vector3(0, 0.065, -0.25 - rail_index * 0.065), dark)\n',
        "assault rifle detail pass",
    )
    fighter = replace_once(
        fighter,
        '\t\t_make_box(weapon_root, "ShotgunSight", Vector3(0.09, 0.12, 0.08), Vector3(0, 0.15, -0.18), glow)\n',
        '\t\t_make_box(weapon_root, "ShotgunSight", Vector3(0.09, 0.12, 0.08), Vector3(0, 0.15, -0.18), glow)\n'
        '\t\t_make_box(weapon_root, "ShotgunGrip", Vector3(0.14, 0.23, 0.18), Vector3(0, -0.17, 0.14), dark)\n'
        '\t\t_make_box(weapon_root, "ShotgunShellCarrier", Vector3(0.30, 0.11, 0.09), Vector3(0.17, -0.02, 0.05), weapon_mat)\n'
        '\t\tfor shell_index in range(3):\n'
        '\t\t\t_make_cylinder(weapon_root, "ShotgunShell", 0.035, 0.13, Vector3(0.17, -0.01, -0.04 - shell_index * 0.07), glow, PI / 2.0)\n'
        '\t\t_make_box(weapon_root, "ShotgunPumpRib", Vector3(0.22, 0.035, 0.04), Vector3(0, 0.06, -0.31), glow)\n',
        "shotgun detail pass",
    )
    fighter = replace_once(
        fighter,
        '\t\t_make_box(weapon_root, "DMRMag", Vector3(0.12, 0.20, 0.13), Vector3(0, -0.16, 0.06), dark)\n',
        '\t\t_make_box(weapon_root, "DMRMag", Vector3(0.12, 0.20, 0.13), Vector3(0, -0.16, 0.06), dark)\n'
        '\t\t_make_box(weapon_root, "DMRBipodMount", Vector3(0.17, 0.06, 0.14), Vector3(0, -0.12, -0.42), glow)\n'
        '\t\t_make_box(weapon_root, "DMRBipodLegL", Vector3(0.045, 0.28, 0.045), Vector3(-0.13, -0.28, -0.45), dark)\n'
        '\t\t_make_box(weapon_root, "DMRBipodLegR", Vector3(0.045, 0.28, 0.045), Vector3(0.13, -0.28, -0.45), dark)\n'
        '\t\t_make_box(weapon_root, "DMRBoltHandle", Vector3(0.07, 0.07, 0.19), Vector3(0.13, 0.03, 0.11), glow)\n'
        '\t\t_make_cylinder(weapon_root, "DMRScopeFrontGlass", 0.07, 0.035, Vector3(0, 0.17, -0.22), game.mat_visor, PI / 2.0)\n',
        "marksman rifle detail pass",
    )
    fighter_path.write_text(fighter, encoding="utf-8")

    # Build the rotating armed operative showcase into the intro and Arsenal.
    game = replace_once(
        game,
        'var menu_camera: Camera3D\n',
        'var menu_camera: Camera3D\nvar menu_showcase: ArenaFighter\n',
        "menu showcase reference",
    )
    game = replace_once(
        game,
        '\tmenu_camera.look_at(Vector3(0, 2, 0), Vector3.UP)\n',
        '\tmenu_camera.look_at(Vector3(0, 2, 0), Vector3.UP)\n'
        '\t_add_static_box("OperativeShowcasePlatform", Vector3(4.0, 0.42, 4.0), Vector3(7.0, 0.21, -2.0), mat_dark, false)\n'
        '\tvar stage_rim := MeshInstance3D.new()\n'
        '\tstage_rim.name = "OperativeShowcaseGlowRing"\n'
        '\tvar stage_rim_mesh := CylinderMesh.new()\n'
        '\tstage_rim_mesh.top_radius = 2.12\n'
        '\tstage_rim_mesh.bottom_radius = 2.12\n'
        '\tstage_rim_mesh.height = 0.07\n'
        '\tstage_rim.mesh = stage_rim_mesh\n'
        '\tstage_rim.position = Vector3(7.0, 0.45, -2.0)\n'
        '\tstage_rim.material_override = mat_pad\n'
        '\tarena_root.add_child(stage_rim)\n'
        '\tmenu_showcase = ArenaFighter.new()\n'
        '\tmenu_showcase.name = "IntroOperativeShowcase"\n'
        '\tmenu_showcase.position = Vector3(7.0, 0.43, -2.0)\n'
        '\tmenu_showcase.rotation.y = 0.18\n'
        '\tmenu_showcase.process_mode = Node.PROCESS_MODE_DISABLED\n'
        '\tarena_root.add_child(menu_showcase)\n'
        '\tmenu_showcase.setup(self, false, false, 0, "VOLT")\n'
        '\tmenu_showcase.process_mode = Node.PROCESS_MODE_DISABLED\n',
        "3D intro operative showcase",
    )
    game = replace_once(
        game,
        '\tif get_tree().paused:\n\t\treturn\n\tif menu_camera and not match_running:',
        '\tif get_tree().paused:\n\t\treturn\n\tif menu_showcase and is_instance_valid(menu_showcase) and menu_showcase.visible and not match_running:\n\t\tmenu_showcase.rotation.y += delta * 0.24\n\tif menu_camera and not match_running:',
        "rotating intro model",
    )
    game = replace_once(
        game,
        '\tmenu_overlay.visible = true\n\tmenu_panel.custom_minimum_size = Vector2(620, 590)\n\t_clear_menu()\n\t_add_menu_header("CODEX  /  RIVALS"',
        '\tmenu_overlay.visible = true\n\tif menu_showcase and is_instance_valid(menu_showcase):\n\t\tmenu_showcase.visible = true\n\tmenu_panel.custom_minimum_size = Vector2(620, 590)\n\t_clear_menu()\n\t_add_menu_header("CODEX  /  RIVALS"',
        "show operative on home screen",
    )
    game = replace_once(
        game,
        '\tmenu_overlay.visible = true\n\tmenu_panel.custom_minimum_size = Vector2(620, 590)\n\t_clear_menu()\n\t_add_menu_header("ARSENAL"',
        '\tmenu_overlay.visible = true\n\tif menu_showcase and is_instance_valid(menu_showcase):\n\t\tmenu_showcase.visible = true\n\t\tmenu_showcase.current_weapon = selected_arsenal\n\t\tmenu_showcase._build_weapon_mesh()\n\tmenu_panel.custom_minimum_size = Vector2(620, 590)\n\t_clear_menu()\n\t_add_menu_header("ARSENAL"',
        "arsenal 3D weapon preview",
    )
    game = replace_once(
        game,
        '\tmenu_overlay.visible = false\n\thud_root.visible = true\n',
        '\tmenu_overlay.visible = false\n\tif menu_showcase and is_instance_valid(menu_showcase):\n\t\tmenu_showcase.visible = false\n\thud_root.visible = true\n',
        "hide menu preview during match",
    )
    game = replace_once(
        game,
        '\tif hud_health:\n\t\thud_health.value = player.health\n',
        '\tif hud_health:\n\t\thud_health.max_value = player.max_health\n\t\thud_health.value = player.health\n',
        "scale HUD health bar to current max health",
    )
    game = replace_once(
        game,
        'var score := distance + rng.randf_range(0.0, 150.0)\n',
        'var target_pressure := 0\n\t\tfor other in actors:\n\t\t\tif is_instance_valid(other) and other != bot and other.is_bot and not other.dead and other.bot_cached_target == candidate:\n\t\t\t\ttarget_pressure += 1\n\t\tvar score := distance + float(target_pressure) * 12000.0 + rng.randf_range(0.0, 90.0)\n',
        "spread bot target pressure",
    )
    game = replace_once(
        game,
        '"Full-auto rifle  •  22 damage  •  30-round magazine"',
        '"Full-auto rifle  •  26 damage  •  30-round magazine"',
        "updated arsenal rifle description",
    )
    game = replace_once(
        game,
        'VERSION 0.1.1',
        'VERSION 0.1.2',
        "game version footer",
    )
    game_path.write_text(game, encoding="utf-8")

    # A complete, deterministic smoke test for the balance and model changes.
    tests = r'''extends SceneTree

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
	if not _check(game.menu_showcase != null and game.menu_showcase.visible, "3D intro operative preview did not appear"):
		return
	if not _check(game.menu_showcase.weapon_root != null and game.menu_showcase.weapon_root.get_child_count() >= 15, "intro operative weapon model is missing detail meshes"):
		return
	if not _check(game.menu_showcase.body_root.get_child_count() >= 35, "intro operative armor model is missing detail meshes"):
		return
	game.selected_arsenal = 2
	game._show_arsenal()
	if not _check(game.menu_showcase.current_weapon == 2, "arsenal did not switch the 3D preview to the selected weapon"):
		return
	game._show_home()

	game._start_match("TDM")
	await process_frame
	if not _check(not game.menu_showcase.visible, "intro preview should hide during gameplay"):
		return
	if not _check(game.player != null and game.player.camera != null, "player or first-person camera was not created"):
		return
	if not _check(game.player.camera.current, "player camera was not made current after deployment"):
		return
	if not _check(game.player.process_mode == Node.PROCESS_MODE_PAUSABLE, "fighter must pause with the scene tree"):
		return
	if not _check(game.player.max_health >= 190.0, "player health was not increased for casual combat"):
		return
	if not _check(is_equal_approx(game.hud_health.max_value, game.player.max_health), "HUD health bar did not scale to the higher health pool"):
		return

	var allies: Array[ArenaFighter] = []
	var enemies: Array[ArenaFighter] = []
	for actor in game.actors:
		if actor.is_bot and actor.team == 0:
			allies.append(actor)
		elif actor.is_bot and actor.team == 1:
			enemies.append(actor)
	if not _check(allies.size() == 2 and enemies.size() == 3, "3v3 teams did not spawn the expected allied and enemy bots"):
		return
	for ally in allies:
		if not _check(ally.max_health >= 175.0, "friendly AI was not made more durable"):
			return
		if not _check(ally.weapon_root != null and ally.weapon_root.get_child_count() >= 15, "friendly AI is missing its detailed third-person weapon model"):
			return
	for enemy in enemies:
		if not _check(enemy.max_health <= 155.0, "enemy AI difficulty reduction was not applied"):
			return

	# Two opponents focus one teammate; the next target query must distribute pressure.
	enemies[0].bot_cached_target = game.player
	enemies[1].bot_cached_target = game.player
	var distributed_target: ArenaFighter = game.find_bot_target(enemies[2])
	if not _check(distributed_target != null and distributed_target != game.player, "enemy AI still stacks all fire on the same teammate"):
		return

	var health_before: float = game.player.health
	game.player.spawn_protect_timer = 1.0
	game.player.apply_hit(22.0, enemies[0])
	if not _check(is_equal_approx(game.player.health, health_before), "spawn protection did not block initial damage"):
		return
	game.player.spawn_protect_timer = 0.0
	game.player.apply_hit(22.0, enemies[0])
	if not _check(game.player.health >= health_before - 12.0, "enemy bot damage is still too high"):
		return
	game.player.health = health_before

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

	print("SMOKE TEST PASSED: casual combat balance, AI target distribution, detailed 3D menu/arsenal models, startup, pause/resume and exit")
	quit(0)
'''
    test_path.write_text(tests, encoding="utf-8")

    # Keep the extracted source README consistent with the executable milestone.
    source_readme = root / "README.md"
    if source_readme.is_file():
        readme = source_readme.read_text(encoding="utf-8")
        readme = readme.replace("0.1.1", "0.1.2")
        if "## v0.1.2 combat and model update" not in readme:
            readme = readme.replace(
                "## Features in this build",
                "## v0.1.2 combat and model update\n\n- More forgiving combat: stronger player health, sturdier friendly AI, reduced enemy bot damage and slower/less accurate bot fire.\n- AI opponents distribute pressure instead of repeatedly focusing the same teammate.\n- Faster health recovery and brief spawn protection.\n- A rotating, armed 3D operative now appears in the intro/menu and previews the selected weapon in the Arsenal.\n- Third-person allies/enemies carry visible weapon models; operative armor and all three weapons have extra geometric detail.\n\n## Features in this build",
            )
        source_readme.write_text(readme, encoding="utf-8")

    print(f"Applied Codex Rivals v0.1.2 combat and 3D model upgrade to {root}")


if __name__ == "__main__":
    main()
