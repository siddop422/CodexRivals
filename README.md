# CODEX RIVALS

An original, movement-focused 3D arena shooter made with Godot 4.7.2 and the OpenGL Compatibility renderer.

**Current release: [0.1.2 — Casual Combat & 3D Model Update](https://github.com/siddop422/CodexRivals/releases/tag/v0.1.2).** This is an original game inspired by the movement and weapon feel of arena shooters. It is not a one-to-one recreation of Roblox Rivals, and it does not use that game's proprietary source, maps, characters, models, sounds, or branding.

## v0.1.2 combat and 3D model update

- More forgiving 3v3 combat: 190 player health, 178 health for friendly AI, and 150 health for enemy AI.
- Bot shots deal less damage, spread wider, and fire more slowly; opponents distribute target pressure across different teammates.
- Health regenerates sooner and faster, and new spawns have temporary protection.
- The main menu now has a rotating, armed 3D operative showcase; the Arsenal preview changes when you select a weapon.
- AI teammates and enemies carry visible third-person weapon models.
- Operative models now include layered armor, headset modules, a radio pack, magazine pouches, guards and gloves. The AR, shotgun and DMR have additional modeled parts.
- All additions are lightweight procedural meshes. No downloaded models or extra asset dependencies.

## Features in this build

- Real-time 3D first-person arena gameplay.
- Original low-poly operative model with helmet, visor, armor plates, backpack, shoulders, arms, legs and boots.
- Three modeled weapons: Vanguard AR, Breach-12 shotgun, and Longbow DMR.
- Two arena layouts with ramps, catwalks, bridges, columns, cover and spawn areas.
- Runtime-generated 64×64 tiling albedo textures and normal maps. No external asset downloads.
- Offline team skirmish (3v3 including five AI opponents) and free-for-all.
- Momentum-based movement, sprinting, jumping, crouching and sliding.
- Weapon switching, recoil, ADS, reloads, hitscan combat, damage feedback, kill feed, respawns and score tracking.
- Main menu, loadout selection, pause menu, scoreboard, HUD and graphics/control/audio settings.
- Local settings/profile persistence and synthesized sound effects.
- Windows export preset and GitHub Actions workflow for a portable Windows build.

## Get the Windows build

Open the [v0.1.2 release](https://github.com/siddop422/CodexRivals/releases/tag/v0.1.2), download `CodexRivals.exe` or `CodexRivals-Windows-Portable.zip`, extract the ZIP if you chose it, then run `CodexRivals.exe`.

## Rebuild the source archive

The compressed source archive is stored as four numbered Base64 text parts so it can be committed through the GitHub text-file API.

1. Download the repository using **Code → Download ZIP**.
2. Extract the downloaded ZIP.
3. Right-click in the extracted repository folder and open PowerShell.
4. Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\Rebuild-Source.ps1
```

The script recreates `CodexRivals-Source.tar.gz`, extracts the Godot project to `CodexRivals\`, and applies the v0.1.2 stability fixes automatically.

## Run from source

1. Install Godot **4.7.2 stable** (standard build, not .NET).
2. Run `Rebuild-Source.ps1` as described above.
3. Open `CodexRivals\project.godot` in Godot.
4. Press F6/F5 to run. For a Windows export, install the matching export templates and run `CodexRivals\Build-Windows.bat`.

## Controls

| Action | Control |
|---|---|
| Move | W A S D |
| Look | Mouse |
| Fire | Left mouse button |
| Aim down sights | Right mouse button |
| Sprint | Left Shift |
| Slide | C while moving |
| Jump | Space |
| Reload | R |
| Switch weapons | 1 / 2 / 3 |
| Scoreboard | Tab |
| Pause | Escape |

## Performance

- **Low** is recommended for integrated graphics: reduced render scale, no MSAA.
- **Balanced** is the middle preset.
- **High** enables higher render scale and 2× MSAA.

The arena uses low-poly geometry and runtime-generated 64×64 textures. Dynamic shadows are disabled by default to preserve frame rate on low-end systems.

## Current limitations

- This milestone is offline-only. The 3v3 and FFA modes use local AI opponents.
- Online matchmaking, parties, ranked progression, hero abilities, cosmetics inventory and accounts are not implemented yet.
- The Windows executable is produced by the CI workflow; download it only from a successful Actions run.

## Project structure

```text
CodexRivals/
├── project.godot
├── export_presets.cfg
├── scenes/main.tscn
├── scripts/game.gd
├── scripts/fighter.gd
├── Build-Windows.bat
└── START_CodexRivals.bat
```

## Licensing

Project code and procedurally generated runtime textures are original. Godot Engine is a separate open-source engine distributed under the MIT license.
