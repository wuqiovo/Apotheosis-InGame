# Apotheosis InGame

[中文安装说明](README_CN.md) · [Download](https://github.com/wuqiovo/Apotheosis-InGame/releases)

Play Slay the Spire 1 from Steam and ask [Apotheosis](https://github.com/StS-Apotheosis/Apotheosis) for advice or hand over a run with **P**. This unofficial mod attaches to a standard Ironclad or Silent run you start or continue yourself. It uses your normal display settings and **real saves**. Back up important runs first.

## Install

1. Subscribe to [ModTheSpire](https://steamcommunity.com/sharedfiles/filedetails/?id=1605060445) and [BaseMod](https://steamcommunity.com/sharedfiles/filedetails/?id=1605833019). Close the game and mod loader.
2. Download a **Release ZIP** for your system. Full works offline with those prerequisites installed. Lite uses curl to fetch the engine, models, NumPy and CommunicationMod on first install. Both include private Python; no development tools required.
3. Extract into `mods` beside `desktop-1.0.jar` (on Mac check `SlayTheSpire.app/Contents/Resources`). Create `mods` if necessary. Run the script inside `mods/Apotheosis-InGame/`:

| Package | System | Action |
|---|---|---|
| windows | Windows 10/11 x64 | Double-click `install.bat` |
| linux | Linux x86-64, glibc 2.28+ | `sh install.sh` |
| macos | Apple Silicon, macOS 11+ | `sh install.command` in a native terminal |

4. Launch with mods. Enable **BaseMod**, **CommunicationMod** and **Apotheosis InGame**. Start or continue a standard run. **P** toggles autoplay (initially off), **T** toggles hints, **H** toggles controls. Inference runs locally.

Windows and macOS game integration is experimental. No support for daily, custom or endless games. Multiplayer and mods changing game rules can desynchronize the AI. Disable other AI bridges, move duplicate `selfstsbridge` JARs outside `mods` and avoid other CommunicationMod clients. This mod overrides the subprocess while enabled. If stuck, toggle back to manual play or restart without the mod.

## Maintenance

To update, close the game, replace only the extracted `Apotheosis-InGame/` installer folder with the new one and run install again. A failed download or model check leaves the old installation in place. For checksum errors, re-extract a fresh package. For long Windows paths, try a shorter Steam library path.

Run the matching `uninstall` script to remove the managed JAR and `.data` directory. The installer folder, shared CommunicationMod and `Apotheosis-InGame.logs/` are retained. Delete them manually if unneeded. Logs may contain game states and local paths; redact before sharing.

## Build

Use JDK 17, Python 3.11+ and curl. Run `python scripts/build.py linux Full` (or `windows` / `macos`, `Lite` / `Full`). Output goes to `dist/`. `python tests/smoke.py linux` tests the Full package on its target system. Build-only Java API declarations are excluded from the patch. See [licenses](THIRD_PARTY_NOTICES.md).
