import os
import configparser


PNACH_HEADER = "gametitle=Naruto - Ultimate Ninja 3 (U)(SLUS-21727)\n\n"
PNACH_WIDESCREEN = (
    "[Widescreen 16:9]\n"
    "gsaspectratio=16:9\n"
    "description=Widescreen Hack (NTSC-U by Arapapa)\n"
    "patch=1,EE,20B60B54,word,3f400000\n\n"
)
PNACH_UNLOCK_ALL = (
    "[Unlock All Characters (Duel & Mission)]\n"
    "description=Unlocks all 42 playable characters immediately in VS/Duel and Mission modes\n"
    "patch=1,EE,20278708,extended,24020003\n"
    "patch=1,EE,20278754,extended,24020003\n\n"
)


def write_pcsx2_config(
    pcsx2_dir: str,
    upscale_multiplier: int = 6,
    input_mode: str = "keyboard_mouse",
    widescreen: bool = True,
    unlock_all: bool = True,
    fullscreen: bool = True,
):
    """Write PCSX2.ini, cheats pnach, and texture pack directories."""
    inis_dir = os.path.join(pcsx2_dir, "inis")
    cheats_dir = os.path.join(pcsx2_dir, "cheats")
    gamesettings_dir = os.path.join(pcsx2_dir, "gamesettings")
    tex_dir = os.path.join(pcsx2_dir, "textures", "SLUS-21727", "replacements")
    bios_dir = os.path.join(pcsx2_dir, "bios")

    for d in (inis_dir, cheats_dir, gamesettings_dir, tex_dir, bios_dir):
        os.makedirs(d, exist_ok=True)

    # Mark portable mode for PCSX2 Qt
    portable_flag = os.path.join(pcsx2_dir, "portable.ini")
    if not os.path.exists(portable_flag):
        with open(portable_flag, "w", encoding="utf-8") as f:
            f.write("")

    # Write PNACH
    pnach_path = os.path.join(cheats_dir, "SLUS-21727_EE3737A4.pnach")
    with open(pnach_path, "w", encoding="utf-8") as f:
        f.write(PNACH_HEADER)
        if widescreen:
            f.write(PNACH_WIDESCREEN)
        if unlock_all:
            f.write(PNACH_UNLOCK_ALL)

    # Also write CRC-only filename for compatibility
    pnach_crc_path = os.path.join(cheats_dir, "EE3737A4.pnach")
    with open(pnach_crc_path, "w", encoding="utf-8") as f:
        f.write(PNACH_HEADER)
        if widescreen:
            f.write(PNACH_WIDESCREEN)
        if unlock_all:
            f.write(PNACH_UNLOCK_ALL)

    # Write PCSX2.ini (preserving existing sections if present)
    ini_path = os.path.join(inis_dir, "PCSX2.ini")
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    if os.path.exists(ini_path):
        cfg.read(ini_path, encoding="utf-8")

    def ensure_sec(name):
        if not cfg.has_section(name):
            cfg.add_section(name)

    ensure_sec("EmuCore")
    cfg.set("EmuCore", "EnableCheats", "true")
    cfg.set("EmuCore", "EnableWideScreenPatches", "true" if widescreen else "false")

    ensure_sec("EmuCore/GS")
    cfg.set("EmuCore/GS", "Renderer", "-1")  # Auto (Vulkan / D3D12)
    cfg.set("EmuCore/GS", "upscale_multiplier", str(upscale_multiplier))
    cfg.set("EmuCore/GS", "MaxAnisotropy", "16")
    cfg.set("EmuCore/GS", "filter", "2")  # Bilinear (PS2)
    cfg.set("EmuCore/GS", "AspectRatio", "16:9" if widescreen else "4:3")
    cfg.set("EmuCore/GS", "LoadTextureReplacements", "true")
    cfg.set("EmuCore/GS", "LoadTextureReplacementsAsync", "true")
    cfg.set("EmuCore/GS", "Fullscreen", "true" if fullscreen else "false")

    ensure_sec("UI")
    cfg.set("UI", "ConfirmShutdown", "false")
    cfg.set("UI", "SetupWizardIncomplete", "false")
    cfg.set("UI", "StartFullscreen", "true" if fullscreen else "false")

    ensure_sec("InputSources")
    cfg.set("InputSources", "Keyboard", "true")
    cfg.set("InputSources", "Mouse", "true")
    cfg.set("InputSources", "SDL", "true")
    cfg.set("InputSources", "XInput", "true")

    ensure_sec("Hotkeys")
    if input_mode in ("keyboard_mouse", "keyboard_only"):
        # Prevent PCSX2 default hotkeys (Space=TogglePause, F1/F2=SaveState) from hijacking gameplay keys
        cfg.set("Hotkeys", "TogglePause", "Keyboard/Pause")
        cfg.set("Hotkeys", "SaveStateToSlot", "Keyboard/F5")
        cfg.set("Hotkeys", "NextSaveStateSlot", "Keyboard/F6")
        cfg.set("Hotkeys", "LoadStateFromSlot", "Keyboard/F7")

    ensure_sec("Pad1")
    cfg.set("Pad1", "Type", "DualShock2")
    if input_mode in ("keyboard_mouse", "keyboard_only"):
        kb_map = {
            "Up": "Keyboard/Up",
            "Down": "Keyboard/Down",
            "Left": "Keyboard/Left",
            "Right": "Keyboard/Right",
            "LUp": "Keyboard/W",
            "LDown": "Keyboard/S",
            "LLeft": "Keyboard/A",
            "LRight": "Keyboard/D",
            "RUp": "Keyboard/I",
            "RDown": "Keyboard/K",
            "RLeft": "Keyboard/J",
            "RRight": "Keyboard/L",
            "Cross": "Keyboard/Space",
            "Circle": "Pointer-0/LeftButton" if input_mode == "keyboard_mouse" else "Keyboard/J",
            "Square": "Pointer-0/RightButton" if input_mode == "keyboard_mouse" else "Keyboard/L",
            "Triangle": "Keyboard/E",
            "L1": "Keyboard/Shift",
            "R1": "Keyboard/Q",
            "L2": "Keyboard/1",
            "R2": "Keyboard/2",
            "L3": "Keyboard/F1",
            "R3": "Keyboard/F2",
            "Start": "Keyboard/Return",
            "Select": "Keyboard/Backspace",
        }
        for k, v in kb_map.items():
            cfg.set("Pad1", k, v)
    else:
        sdl_map = {
            "Up": "SDL-0/DPadUp",
            "Down": "SDL-0/DPadDown",
            "Left": "SDL-0/DPadLeft",
            "Right": "SDL-0/DPadRight",
            "LUp": "SDL-0/-LeftY",
            "LDown": "SDL-0/+LeftY",
            "LLeft": "SDL-0/-LeftX",
            "LRight": "SDL-0/+LeftX",
            "Cross": "SDL-0/A",
            "Circle": "SDL-0/B",
            "Square": "SDL-0/X",
            "Triangle": "SDL-0/Y",
            "L1": "SDL-0/LeftShoulder",
            "R1": "SDL-0/RightShoulder",
            "L2": "SDL-0/+LeftTrigger",
            "R2": "SDL-0/+RightTrigger",
            "L3": "SDL-0/LeftStick",
            "R3": "SDL-0/RightStick",
            "Start": "SDL-0/Start",
            "Select": "SDL-0/Back",
        }
        for k, v in sdl_map.items():
            cfg.set("Pad1", k, v)

    with open(ini_path, "w", encoding="utf-8") as f:
        cfg.write(f)

    # Per-game INI (forces 4K & cheats specifically for SLUS-21727)
    game_ini_path = os.path.join(gamesettings_dir, "SLUS-21727_EE3737A4.ini")
    gcfg = configparser.ConfigParser(interpolation=None)
    gcfg.optionxform = str
    gcfg.add_section("EmuCore")
    gcfg.set("EmuCore", "EnableCheats", "true")
    gcfg.set("EmuCore", "EnableWideScreenPatches", "true" if widescreen else "false")
    gcfg.add_section("EmuCore/GS")
    gcfg.set("EmuCore/GS", "upscale_multiplier", str(upscale_multiplier))
    gcfg.set("EmuCore/GS", "MaxAnisotropy", "16")
    gcfg.set("EmuCore/GS", "AspectRatio", "16:9" if widescreen else "4:3")
    gcfg.set("EmuCore/GS", "LoadTextureReplacements", "true")
    with open(game_ini_path, "w", encoding="utf-8") as f:
        gcfg.write(f)

    # Texture pack readme
    pack_readme = os.path.join(tex_dir, "README_HEBREW_PACK.txt")
    if not os.path.exists(pack_readme):
        with open(pack_readme, "w", encoding="utf-8") as f:
            f.write(
                "Naruto: Ultimate Ninja 3 (SLUS-21727) - Hebrew 4K Texture Replacement Folder\n"
                "Place dumped/translated PNG textures here to override game UI textures in 4K.\n"
            )
    return ini_path
