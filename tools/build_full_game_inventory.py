"""Build comprehensive whole-game progress inventory and reconcile with DOL and sources."""
import ast
import glob
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from dol import Dol

EXPECTED_DOL_SHA1 = "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab"

# A few short entries are followed by larger local-code blocks without another
# exported boundary. Bound the known bodies so later code remains assembly
# coverage instead of being absorbed into these functions.
NON_GLOBAL_FUNCTION_SIZES = {
    # Cabin event span contains the runtime updater, event state machine,
    # renderer, and three short callback/return leaves.
    "func_8006B0E0": 0x108,
    "func_8006B1E8": 0x9AC,
    "func_8006BB94": 0x71C,
    "func_8006C2B0": 0x20,
    "func_8006C2D0": 0x4,
    "func_8006C2D4": 0x8,
    # Haunted event span contains setup, proximity trigger, update, render, and
       # a short null callback. The interior entry points are recovered from
    # distinct stack frames/return sites in SE_Haunted.s.
    "func_8006CD1C": 0x208,
    "func_8006CE24": 0x114,
    "func_8006CF38": 0x34,
    "func_8006CF6C": 0xD8,
    "func_8006D044": 0x10C,
    "func_8006D150": 0x8A8,
    "func_8006D9F8": 0x218,
    "func_8006DC10": 0x8,
    # Hell arena event span is four BLR-delimited routines. The original map
    # exported only the loader entry, so bound it and the three interior bodies
    # to avoid reporting a single 1,368-byte fallback for four functions.
    "LoadAndInitialiseData__7CHellSE": 0x64,
    "func_8006DC7C": 0x7C,
    "func_8006DCF8": 0xF8,
    "func_8006DDF0": 0x380,
    # Scrap renderer block: a 1,304-byte renderer is followed by its 132-byte
    # dispatcher and two 8-byte null callbacks.
    "func_80073A40": 0x518,
    "func_80073F58": 0x84,
    "func_80073FDC": 0x8,
    "func_80073FE4": 0x8,
    # Resource/cache helpers in the 2D support module; preserve the local
    # functions inside the A504â€“A85C assembly span as separate entries.
    "func_8000A504": 0x40,
    "func_8000A548": 0xDC,
    "func_8000A624": 0x94,
    "func_8000A6B8": 0x70,
    "func_8000A728": 0x4C,
    "func_8000A774": 0x84,
    "func_8000A7F8": 0x34,
    "func_8000A82C": 0x2C,
    # Cabin setup span has cleanup, initialization/update, and audio-event
    # entries before the next exported function at 0x8006A8AC.
    "LoadAndInitialiseData__8CCabinSE": 0x520,
    "func_8006A14C": 0x1A4,
    "func_8006A2F0": 0x588,
    "func_8006A878": 0x34,
    # Boxing arena span contains a resource loader, two array/event workers,
    # and four short tail entries; preserve each body as a separate candidate.
    "LoadAndInitialiseData__9CBoxingSE": 0x2C,
    "func_800697A8": 0x4C,
    "func_800697F4": 0x350,
    "func_80069B44": 0xCC,
    "func_80069C10": 0x4,
    "func_80069C14": 0x8,
    "func_80069C1C": 0x4,
    "func_80069C20": 0x4,
    "func_80069C24": 0x8,
    # Beach arena initializer is followed by cleanup, shadow, and effect entries.
    "LoadAndInitialiseData__8CBeachSE": 0x468,
    "func_80067E00": 0x98,
    "func_80067E98": 0x1B8,
    "func_80068050": 0x140,
    # func_80074404 is followed by a local Ship-arena update routine at 0x800745A0.
    "func_80074404": 0x19C,
    # Local Ship arena cleanup routine following the large initializer body.
    "func_800747F4": 0x12C,
    # Local Ship arena setup routine ending immediately before 0x800747F4.
    "func_800745A0": 0x254,
    # Local Ship arena event/collision handler ends at the exported 0x80074E1C.
    "func_80074920": 0x4FC,
    # A local animation-control entry follows this 124-byte exported routine.
    "func_800BEAA8": 124,
    "func_800BEB24": 320,
    "func_800BEC64": 248,
    "func_800BEDA4": 224,
    "func_800C5590": 164,
    "func_800C5634": 220,
    "func_800C5710": 172,
    "func_800C57C0": 176,
    "func_8007D120": 120,
    "func_8007D198": 16,
    "func_8007D1A8": 240,
    "func_8007DB54": 20,
    "func_8007F4B0": 8,
    "func_800C6FF0": 40,
    # The stereo DMA routine is followed by two local ARQ callbacks before
    # the next exported function. Keep its 340-byte body distinct.
    "func_800C1FE0": 340,
    "func_800C1E2C": 352,
    # The EXI callback entrypoints after EXIDeselect are local labels in this
    # assembly file; keep their bytes out of EXIDeselect's verified body.
    "EXIDeselect": 0x110,
}

# Recovered C replacements can remove their former assembly boundary entirely.
# Keep the DOL span for those verified replacements visible in the inventory.
VERIFIED_FUNCTION_SIZES = {
    "Process__10CKitchenSE": 2404,
    "func_800CFDB8": 64,
    "func_800D00C8": 124,
    "func_800CFDF8": 720,
    "func_800D0204": 744,
    "func_800D0774": 388,
    "func_800D08F8": 136,
    "func_800D0654": 92,
    "func_800D06B0": 180,
    "func_800D05F8": 92,
    "func_800D04FC": 252,
    "func_800C4414": 92,
    "func_800C45F0": 416,
    "func_80068444": 560,
    "func_80068F14": 148,
    "func_800696EC": 140,
    "func_800B849C": 60,
    "func_800BCB68": 556,
    "func_800BCD94": 388,
    "func_800BCF18": 72,
    "func_800BCFBC": 548,
    "func_800BD340": 124,
    "func_800BD1E0": 352,
    "func_800BD3C0": 160,
    "func_800BD464": 140,
    "func_800BD4F0": 420,
    "func_800BD694": 572,
    "func_800BE270": 160,
    "func_800BED5C": 72,
    "func_800C4220": 128,
    "func_800BEAA8": 124,
    "func_800BEB24": 320,
    "func_800BEC64": 248,
    "func_800BCF60": 60,
    "func_800BFCC8": 60,
    "func_800BFD04": 64,
    "func_800BFD44": 372,
    "func_800BFEB8": 124,
    "func_800BFF34": 60,
    "func_800BFF70": 84,
    "func_800BFFC4": 220,
    "func_800C00A0": 92,
    "func_800C015C": 80,
    "func_800C00FC": 96,
    "func_800C01D0": 108,
    "func_800C036C": 60,
    "func_800C0300": 104,
    "func_800C023C": 196,
    "func_800C0EE4": 184,
    "func_800C0E60": 92,
    "func_800C0C48": 72,
    "func_800C0BF0": 88,
    "func_800C0C90": 152,
    "func_800C78F8": 300,
    "func_800C7A24": 656,
    "func_800C7DC4": 92,
    "func_800C7E20": 176,
    "func_800C7CD0": 244,
    "func_800C82DC": 128,
    "func_800C733C": 264,
    "func_800C7298": 164,
    "func_800C7750": 64,
    "func_800C77BC": 92,
    "func_800C7818": 80,
    "func_800C1FE0": 340,
    "lbl_800C2134": 4,
    "lbl_800C2138": 116,
    "func_800C1E2C": 352,
    "lbl_800C1F8C": 84,
    "func_800A0ED4": 72,
    "func_800AEC50": 92,
    "func_800AEBD4": 76,
    "func_800B1950": 104,
    "func_800B1038": 108,
    "PSR_ClipAndAddObjectToRenderList": 460,
    "func_800BC4E4": 424,
}

# Candidate functions whose former assembly bodies have been removed. The
# inventory keeps them visible as unverified until a complete differential
# report is available.
SOURCE_ONLY_FUNCTION_SIZES = {
    "func_80068F14": 148,
    "func_80068FA8": 880,
    "func_80069318": 980,
}

# Define SDK ranges in .text
SDK_RANGES = [
    (0x80003100, 0x800034A0, "init", "CRT / Nintendo OS Bootstrap"),
    (0x800929F0, 0x800970D4, "dvd", "Nintendo Dolphin OS DVD SDK"),
    (0x800970D4, 0x80098D84, "vi", "Nintendo Dolphin OS VI SDK"),
    (0x80099038, 0x8009AA4C, "pad", "Nintendo Dolphin OS Pad SDK"),
    (0x8009AA4C, 0x8009D154, "ai_ar", "Nintendo Dolphin OS AI/AR SDK"),
    (0x800A3B3C, 0x800AB32C, "gx", "Nintendo Dolphin OS GX SDK"),
    (0x800D14E4, 0x800D1554, "gx_displaylist", "Nintendo Dolphin OS GX DisplayList"),
    (0x800D1554, 0x800E2C6C, "msl_runtime", "Metrowerks MSL C/C++ Runtime & OS"),
    # 0x800E2C6C..0x800E4C90 is game code the linker placed among the runtime: weak (compiler-generated) front-end
    # screen constructors / destructors and sound-holder destructors (fe_weak_*.cpp, snd_weak_dtors.cpp).
    (0x800E4C90, 0x800EEAC0, "msl_runtime", "Metrowerks MSL C/C++ Runtime & OS"),
]

def is_sdk_address(addr):
    for start, end, cat, name in SDK_RANGES:
        if start <= addr < end:
            return True, cat, name
    return False, None, None

def classify_subsystem(addr, name, file_path):
    if name == "func_800C1734":
        return "audio_presentation", "Music DSP Cue Voice Initialization"
    if name == "func_800C51CC":
        return "audio_presentation", "Music DSP Voice State Reset"
    if name == "func_800C1840":
        return "audio_presentation", "Music DSP Voice Teardown"
    if name == "func_800C191C":
        return "audio_presentation", "Music Engine State Reset"
    if name == "func_800C2244":
        return "audio_presentation", "DSP Block Padding Scanner"
    if name == "func_800C1FE0":
        return "audio_presentation", "Stereo Audio DMA Submission"
    if name == "func_800C1E2C":
        return "audio_presentation", "Audio Disc Block Reader"
    if name == "lbl_800C1F8C":
        return "audio_presentation", "Audio Disc Read Completion Callback"
    if name in ("lbl_800C2134", "lbl_800C2138"):
        return "audio_presentation", "ARQ DMA Completion Callback"
    is_sdk, cat, sdk_name = is_sdk_address(addr)
    if is_sdk:
        return "platform_sdk_runtime", sdk_name
    if 0x80013974 <= addr < 0x80015F54:
        return "frontend_progression", "Original Frontend Screens & Backgrounds"
    if 0x8005E70C <= addr < 0x80065BF4:
        return "audio_presentation", "COSD HUD & Pause Menus"
    if 0x8007AA0C <= addr < 0x8007BD00:
        return "audio_presentation", "CAudio Game Sound & Music Triggers"

    p_lower = file_path.lower()
    if "specialevents" in p_lower or "se_" in p_lower:
        return "world_objects_arenas", "Arena Special Events"
    if "dun_events" in p_lower or "event" in p_lower:
        return "engine_foundation", "Event System"
    if "dun_random" in p_lower or "rng" in p_lower:
        return "engine_foundation", "RNG System"
    if "dun_fade" in p_lower:
        return "engine_foundation", "Fade / Transitions"
    if "cont_main" in p_lower:
        return "engine_foundation", "Controller I/O"
    if "app_main" in p_lower or "main.cpp" in p_lower or "text_0x8000af6c" in p_lower:
        return "engine_foundation", "Main Loop / Bootstrap"
    if "app_text" in p_lower:
        return "frontend_progression", "Text / Localization"
    if "dun_vectormath" in p_lower or "math" in p_lower:
        return "math_scene", "Vector Math & Transforms"
    if 0x800AE000 <= addr < 0x800BB100:
        return "math_scene", "PSR Renderer, Character Transforms & Lighting"
    if "col_" in p_lower or "collision" in p_lower:
        return "collision_environment", "Collision Primitives"
    if "plyr_main" in p_lower or "player" in p_lower:
        return "player_combat", "Player & Combat Core"

    # Address-based classification for game-specific regions
    if 0x8001009C <= addr < 0x8002C1A0:
        return "math_scene", "Scene Hierarchy & Animation"
    if 0x8002C1A0 <= addr < 0x80034FA8:
        return "collision_environment", "Environment & Terrain Collisions"
    if 0x80034FA8 <= addr < 0x800449D8:
        return "player_combat", "Player Movement & Actions"
    if 0x800449D8 <= addr < 0x80065BF4:
        return "player_combat", "Player Combat & Attack Chains"
    if 0x80065BF4 <= addr < 0x80079644:
        return "world_objects_arenas", "Arena Logic & Objects"
    if 0x80079644 <= addr < 0x8007BD00:
        return "collision_environment", "Ray / Shadow / Environment Queries"
    if 0x8007BD00 <= addr < 0x80088000:
        return "audio_presentation", "Game Audio & Music Engine"
    if 0x80088000 <= addr < 0x800929F0:
        return "frontend_progression", "Frontend Menus & HUD"
    if 0x80098D84 <= addr < 0x80099038:
        return "audio_presentation", "Audio Driver Glue"
    if 0x8009D154 <= addr < 0x800A3B3C:
        return "math_scene", "Rendering & Display State"
    if 0x800AB32C <= addr < 0x800C6EA4:
        return "frontend_progression", "Frontend Screens & Selection"
    if 0x800C6EA4 <= addr < 0x800C7298:
        return "engine_foundation", "Heap / Memory Allocator"
    if 0x800C7298 <= addr < 0x800D14E4:
        return "frontend_progression", "Frontend Widgets & Dialogs"

    return "engine_foundation", "General Engine"

def parse_asm_functions():
    functions = []
    asm_files = sorted(glob.glob(str(ROOT / "asm/**/*.s"), recursive=True))
    for p in asm_files:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

        curr_fn = None
        curr_start = None
        curr_last = None
        for line in lines:
            # Some compiler/runtime and hardware helpers have a named local
            # entry but no .global directive. Treat those addresses as function
            # boundaries too; otherwise the previous exported routine absorbs
            # their instructions and corrupts code-size accounting.
            m_local_fn = re.match(r"^(?:func_[0-9a-fA-F]{8}|APP_GetBytesFromMemory__FPvi):\s*$", line)
            if m_local_fn and m_local_fn.group(0).split(":", 1)[0] != curr_fn:
                if curr_fn and curr_start is not None:
                    functions.append({
                        "name": curr_fn,
                        "file": rel,
                        "start": curr_start,
                        "end": curr_last + 4,
                        "size": curr_last - curr_start + 4,
                    })
                curr_fn = m_local_fn.group(0).split(":", 1)[0]
                curr_start = None
                curr_last = None
                continue
            m_glob = re.match(r"^\.global\s+(\S+)", line)
            if m_glob:
                if curr_fn and curr_start is not None:
                    functions.append({
                        "name": curr_fn,
                        "file": rel,
                        "start": curr_start,
                        "end": curr_last + 4,
                        "size": curr_last - curr_start + 4,
                    })
                curr_fn = m_glob.group(1)
                curr_start = None
                curr_last = None
                continue
            m_inst = re.search(r"/\*\s*([0-9a-fA-F]{8})\s+[0-9a-fA-F]{8}\s+.*?\*/", line)
            if m_inst and curr_fn:
                addr = int(m_inst.group(1), 16)
                if curr_start is None:
                    curr_start = addr
                curr_last = addr

        if curr_fn and curr_start is not None:
            functions.append({
                "name": curr_fn,
                "file": rel,
                "start": curr_start,
                "end": curr_last + 4,
                "size": curr_last - curr_start + 4,
            })
    return functions

# Known address mapping for verified suites
VERIFIED_FUNCTION_ADDRESSES = {
    "Process__10CKitchenSE": 0x8006ED28,
    "PSR_ReturnGeometryFromID": 0x800B6CC8,
    "func_800B19B8": 0x800B19B8,
    "func_800B1EC4": 0x800B1EC4,
    "func_800B1C78": 0x800B1C78,
    "func_800B1BE0": 0x800B1BE0,
    "func_800BEC64": 0x800BEC64,
    "func_800BEDA4": 0x800BEDA4,
    "func_800C5590": 0x800C5590,
    "func_800C5634": 0x800C5634,
    "func_800C5710": 0x800C5710,
    "func_800C57C0": 0x800C57C0,
    "func_800ABF90": 0x800ABF90,
    "func_80069778": 0x80069778,
    "func_800CC820": 0x800CC820,
    "func_800C43D4": 0x800C43D4,
    "func_800C9BD8": 0x800C9BD8,
    "func_800CD000": 0x800CD000,
    "func_800CCB84": 0x800CCB84,
    "func_800CB93C": 0x800CB93C,
    "func_800C84BC": 0x800C84BC,
    "func_800C454C": 0x800C454C,
    "func_800C3EE4": 0x800C3EE4,
    "func_800C4414": 0x800C4414,
    "func_800C45F0": 0x800C45F0,
    "func_800D04FC": 0x800D04FC,
    "func_800D05F8": 0x800D05F8,
    "func_800D0654": 0x800D0654,
    "func_800D06B0": 0x800D06B0,
    "func_800D08F8": 0x800D08F8,
    "func_800D0774": 0x800D0774,
    "func_800D0204": 0x800D0204,
    "func_800CFDF8": 0x800CFDF8,
    "func_800D00C8": 0x800D00C8,
    "func_800CFDB8": 0x800CFDB8,
    "func_800C45A4": 0x800C45A4,
    "func_800C94CC": 0x800C94CC,
    "func_800C951C": 0x800C951C,
    "func_800C9574": 0x800C9574,
    "func_800CA040": 0x800CA040,
    "func_800C16A0": 0x800C16A0,
    "func_800C1734": 0x800C1734,
    "func_800C51CC": 0x800C51CC,
    "func_800C1840": 0x800C1840,
    "func_800C191C": 0x800C191C,
    "func_800C2244": 0x800C2244,
    "func_800C1FE0": 0x800C1FE0,
    "lbl_800C2134": 0x800C2134,
    "lbl_800C2138": 0x800C2138,
    "func_800C1E2C": 0x800C1E2C,
    "lbl_800C1F8C": 0x800C1F8C,
    "func_800BBCE8": 0x800BBCE8,
    "func_8007D120": 0x8007D120,
    "func_8007DECC": 0x8007DECC,
    "func_8007D198": 0x8007D198,
    "func_8007D1A8": 0x8007D1A8,
    "func_8007DE68": 0x8007DE68,
    "func_8007DE8C": 0x8007DE8C,
    "func_800B849C": 0x800B849C,
    "func_8000FC94": 0x8000FC94,
    "func_80068F14": 0x80068F14,
    "func_800696EC": 0x800696EC,
    "func_80068FA8": 0x80068FA8,
    "func_80069318": 0x80069318,
    "func_8000C648": 0x8000C648,
    "func_8000C684": 0x8000C684,
    "func_800BF19C": 0x800BF19C,
    "func_800BF1BC": 0x800BF1BC,
    "func_8007F498": 0x8007F498,
    "func_8007F4A0": 0x8007F4A0,
    "func_8007F4A8": 0x8007F4A8,
    "func_8007F4B0": 0x8007F4B0,
    "OSRegisterVersion": 0x80088F94,
    "func_800C7790": 0x800C7790,
    "func_800C7214": 0x800C7214,
    "func_800C5354": 0x800C5354,
    "func_800C2310": 0x800C2310,
    "func_800BE468": 0x800BE468,
    "func_800ACD74": 0x800ACD74,
    "func_800ACD40": 0x800ACD40,
    "func_800ACDA4": 0x800ACDA4,
    "func_800BF4C4": 0x800BF4C4,
    "func_800C4CBC": 0x800C4CBC,
    "func_800C87D8": 0x800C87D8,
    "func_800CA08C": 0x800CA08C,
    "func_800C9BA4": 0x800C9BA4,
    "func_800C6F38": 0x800C6F38,
    "func_800C6F80": 0x800C6F80,
    "func_800C7088": 0x800C7088,
    "func_800C5384": 0x800C5384,
    "func_800C4F84": 0x800C4F84,
    "func_800C4C84": 0x800C4C84,
    "func_800C4470": 0x800C4470,
    "func_800C4CF0": 0x800C4CF0,
    "func_800C7110": 0x800C7110,
    "func_800C603C": 0x800C603C,
    "func_800C60C0": 0x800C60C0,
    "func_800C6274": 0x800C6274,
    "func_800C6C00": 0x800C6C00,
    "func_800C6C5C": 0x800C6C5C,
    "func_800C6CC0": 0x800C6CC0,
    "func_800C6D68": 0x800C6D68,
    "func_800C6E38": 0x800C6E38,
    "func_800C6FF0": 0x800C6FF0,
    "func_800C7018": 0x800C7018,
    "func_800C7060": 0x800C7060,
    "func_800CEB58": 0x800CEB58,
    "func_800CEB8C": 0x800CEB8C,
    "func_800CEBF8": 0x800CEBF8,
    "func_800CDAD4": 0x800CDAD4,
    "func_800CDB90": 0x800CDB90,
    "func_8008EAF0": 0x8008EAF0,
    "func_8008F620": 0x8008F620,
    "func_8008F668": 0x8008F668,
    "EXIProbe": 0x8008F858,
    "func_8008F8D8": 0x8008F8D8,
    "func_8008FA98": 0x8008FA98,
    "func_8008F98C": 0x8008F98C,
    "EXISelect": 0x8008FB54,
    "EXIDeselect": 0x8008FC80,
    "EXIUnlock": 0x80090408,
    "EXIInit": 0x80090140,
    "func_800904E4": 0x800904E4,
    "func_80090524": 0x80090524,
    "func_800908D4": 0x800908D4,
    "func_80090A60": 0x80090A60,
    "func_80090C1C": 0x80090C1C,
    "func_80091544": 0x80091544,
    "SIGetStatus": 0x80091A5C,
    "SISetXY": 0x80091AFC,
    "SIEnablePolling": 0x80091B68,
    "SIDisablePolling": 0x80091C04,
    "func_800CAA4C": 0x800CAA4C,
    "func_800CA6A4": 0x800CA6A4,
    "func_800CA774": 0x800CA774,
    "func_800CA14C": 0x800CA14C,
    "func_800CA200": 0x800CA200,
    "func_800CA300": 0x800CA300,
    "func_800CA5B0": 0x800CA5B0,
    "func_800CA508": 0x800CA508,
    "func_800CA0D8": 0x800CA0D8,
    "DSPCancelTask": 0x800D0B08,
    "func_800D0B48": 0x800D0B48,
    "DSPAddTask": 0x800D0A98,
    "AIGetDSPSampleRate": 0x8009AD34,
    "func_800B1AA8": 0x800B1AA8,
    "func_800C6EA4": 0x800C6EA4,
    "func_800C70D0": 0x800C70D0,
    "func_800C0DE8": 0x800C0DE8,
    "func_800C0DAC": 0x800C0DAC,
    "func_800C0D28": 0x800C0D28,
    "func_800C0D58": 0x800C0D58,
    "func_800C0D88": 0x800C0D88,
    "func_800C7888": 0x800C7888,
    "func_800C78B8": 0x800C78B8,
    "func_800C78D8": 0x800C78D8,
    # Collision & Vector Math (45 functions)
    "MATHS_VectorMagnitude__FP5Vec3F": 0x800037C0,
    "MATHS_VectorNormalise__FP5Vec3F": 0x800037F8,
    "func_80003858": 0x80003858,
    "MATHS_VectorCrossProduct__FP5Vec3FN20": 0x800038C0,
    "MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0": 0x80003918,
    "MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F": 0x80003A0C,
    "MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F": 0x80003AEC,
    "MATHS_SetMatrixToFace2FromX__FP10PSR_MATRIXP5Vec3F": 0x80003C20,
    "MATHS_SetMatrixToFace2FromY__FP10PSR_MATRIXP5Vec3F": 0x80003D54,
    "MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix": 0x80003E88,
    "MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20": 0x80003F00,
    "MATHS_NormaliseMatrix__FP10PSR_MATRIX": 0x800041C4,
    "MATHS_GetXZAngleOfVec__FP5Vec3F": 0x80004294,
    "MATHS_XZAngleToNormalisedVec__FP5Vec3Ff": 0x80004398,
    "MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0": 0x80004404,
    "func_8000445C": 0x8000445C,
    "__ml__10CRotMatrixT0": 0x800044A4,
    "Load__10CRotMatrixfffffffff": 0x8000458C,
    "SetRotation__10CRotMatrixG5Vec3Ff": 0x800045B8,
    "COL_RegisterMallocFunc__FPFUiUi_Pv": 0x80004D18,
    "COL_GetClosestPointOnLine__FP5Vec3FN30": 0x80004D24,
    "COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1": 0x80004E78,
    "COL_PointIn2DTriangle__FP5Vec2FT0": 0x80004F70,
    "COL_PointInTriangle__FP7COL_TRIP5Vec3F": 0x80005094,
    "COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf": 0x800051EC,
    "COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21": 0x80005328,
    "COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1": 0x800053F8,
    "COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb": 0x80005704,
    "COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI": 0x80006124,
    "MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf": 0x80079828,
    "MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf": 0x80079900,
    "func_8002C1A0": 0x8002C1A0,
    "IsSphereInCrusha__12CEnvironmentP10COL_SPHERE": 0x8002C234,
    "DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f": 0x8002C2D0,
    "ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3": 0x8002C414,
    "ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2": 0x80030578,
    "DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc": 0x8002C69C,
    "ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3": 0x8002C854,
    "ENV_DoPlayerCollisionTest__12CEnvironmentP10COL_SPHEREP5Vec3FT1T2T2UcT2b": 0x8002CB30,
    "DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F": 0x8002EBF4,
    "ProjectileObjectHitsOtherObject__12CEnvironmentUc": 0x80031410,
    "ENV_SetPlayersCurrentSurfaceType__FUcUc": 0x800340F0,
    "ENV_GetCurrentSurfaceType__FUc": 0x80034100,
    "ENV_GetCurrentSurfaceForce__FP5Vec3FUc": 0x80034110,
    "MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW": 0x80079B08,
    "MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff": 0x80079674,
    "MISC_RenderShadow__FP13SIMPLE_SHADOW": 0x80079B5C,
    "func_80079E4C": 0x80079E4C,
    "func_8007A04C": 0x8007A04C,
    "func_8007A3D8": 0x8007A3D8,
    "func_8007A5A8": 0x8007A5A8,
    "func_8007A30C": 0x8007A30C,
    # Weak Terrain (9 functions)
    "ResetLabLift__12CWeakTerrainff": 0x80034184,
    "CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2": 0x800341C8,
    "GetCostumeCharacter__12CWeakTerrainUcUc": 0x80034344,
    "LoadWeakTerrainGFX__12CWeakTerrainUc": 0x8003445C,
    "CreateWeakTerrainFallingObject__12CWeakTerrainUc": 0x800346EC,
    "ResetWeakTerrain__12CWeakTerrain": 0x80034758,
    "WeakenTerrainPiece__12CWeakTerrainUcUcUc": 0x800347E0,
    "ProcessWeakTerrain__12CWeakTerrain": 0x80034D3C,
    "RenderWeakTerrain__12CWeakTerrain": 0x80034F1C,
    # Events (10 functions)
    "__13CEventManager": 0x800034A0,
    "ResetClockAndQueues__13CEventManager": 0x800034E0,
    "ResetAll__13CEventManager": 0x80003508,
    "ResetEventHandlers__13CEventManager": 0x8000353C,
    "ClearDelayedQueue__13CEventManager": 0x80003564,
    "AttachEventHandler__13CEventManagerUiPFUiUiUi_v": 0x8000358C,
    "PostEvent__13CEventManagerUiUiUi": 0x80003604,
    "AddDelayedEventToQueue__13CEventManagerUiUiUiUi": 0x80003694,
    "PostEventFrameDelayed__13CEventManagerUiUiUiUi": 0x800036E8,
    "InformNewGameFrame__13CEventManager": 0x8000371C,
    # RNG (6 functions)
    "DUN_sgenrand__FUi": 0x80004980,
    "func_800049D4": 0x800049D4,
    "DUN_frand__Fv": 0x80004B70,
    "func_80004BBC": 0x80004BBC,
    "func_80004BE0": 0x80004BE0,
    "DUN_RandomNumber__Fii": 0x80004C18,
    # Asset Paths (1 function)
    "func_8000C1DC": 0x8000C1DC,
    # Player Subsystem (28 functions)
    "AnticipateHit__11CPlayerAnimf": 0x80035298,
    "DecharOnCorrectFrame__11CPlayerAnim": 0x80035380,
    "IsThrowAnimReadyToReleaseObject__11CPlayerAnim": 0x80036964,
    "IsCurrentAttackKicking__11CPlayerAnim": 0x80036A04,
    "SetCurrentAttackType__11CPlayerAnim": 0x80036A24,
    "UpdateRotateToFaceOtherPlayer__11CPlayerAnim": 0x80037BF4,
    "SpinByAngle__11CPlayerAnimf": 0x80037CE0,
    "StartRotationToFaceOtherPlayer__11CPlayerAnimf": 0x80037D40,
    "StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff": 0x80037D78,
    "StartRotationToFaceAngle__11CPlayerAnimf": 0x80037E0C,
    "IsOtherPlayerGrabable__11CPlayerAnim": 0x8003B7FC,
    "IsPlayerInvulnerable__11CPlayerAnimb": 0x8003C0AC,
    "TurnOnOffSkeletonGeometry__11CPlayerAnimb": 0x8003C168,
    "StopAudioDueToAnimation__11CPlayerAnim": 0x8003C1A8,
    "StartRobotcatIdleSound__11CPlayerAnim": 0x8003C210,
    "StopRobotcatIdleSound__11CPlayerAnim": 0x8003C29C,
    "func_8003C2F4": 0x8003C2F4,
    "func_8003C364": 0x8003C364,
    "func_8003C3B4": 0x8003C3B4,
    "Initialise__14CPlyrCollisionP15PLYR_BASIC_INFO": 0x8003C3E0,
    "func_8003C460": 0x8003C460,
    "Initialise__10CPlayerHatUcUc": 0x8003D2C4,
    "Reset__10CPlayerHat": 0x8003D3B4,
    "KnockOff__10CPlayerHat": 0x8003D410,
    "Reset__12CPlayerLightUc": 0x8003E364,
    "StartDirectionalEffectLight__12CPlayerLightP5Vec3FT1": 0x8003E86C,
    "StopDirectionalEffectLight__12CPlayerLight": 0x8003E8D4,
    "ModifyAmbientLight__12CPlayerLightP5Vec3FUc": 0x8003E8E0,
    "IsPlayerInRangeForGrab__11CPlayerAnim": 0x80038DF0,
    "func_800368C0": 0x800368C0,
    "CheckFootfalls__11CPlayerAnim": 0x8003BD9C,
    "Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc": 0x8003C958,
    "SetBlendFactorsForDesiredExpression__11CFacialAnim": 0x8003C9C4,
    "NewExpression__11CFacialAnimUc": 0x8003CA10,
    "func_8003CF44": 0x8003CF44,
    "Process__10CPlayerHat": 0x8003D50C,
    "PLYR_AddInCollisionInputs__FUlUi": 0x8003DBBC,
    "func_8003E1B0": 0x8003E1B0,
    "func_8003E338": 0x8003E338,
    "GetBytesFromMemory__FPvi": 0x8003EA80,
    "func_8003EA80": 0x8003EA80,
    "LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv": 0x8003EAC4,
    "PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION": 0x8003EAFC,
    "func_800449D8": 0x800449D8,
    "func_80044A28": 0x80044A28,
    "Initialise__13CPlayerObjectUc": 0x80044A54,
    "PickupHeadswap__13CPlayerObjectUc": 0x80044F28,
    "SetCarriedTranslation__13CPlayerObjectP5Vec3F": 0x80045164,
    "func_8004577C": 0x8004577C,
    "IsCarriedObjWeapon__13CPlayerObject": 0x800457A4,
    "IsCarriedObjOtherPlayer__13CPlayerObject": 0x800457D0,
    "PickupOtherPlayer__13CPlayerObject": 0x8004580C,
    "func_800466A0": 0x800466A0,
    "StopShocks__12CPlayerShock": 0x800466EC,
    "Start__12CPlayerShockUc": 0x80046768,
    "SHK_DisableAll__Fv": 0x80046B44,
    "ScoreBerserkPoints__12CPlayerStatsf": 0x80046FC4,
    "func_80047098": 0x80047098,
    "func_8004715C": 0x8004715C,
    "TagRechargeHealth__12CPlayerStats": 0x80047190,
    "func_80047E10": 0x80047E10,
    "func_8004664C": 0x8004664C,
    "func_80046984": 0x80046984,
    "func_80046A94": 0x80046A94,
    "SHK_Pause__Fv": 0x80046B74,
    "SHK_Unpause__Fv": 0x80046C2C,
    "func_80046CFC": 0x80046CFC,
    "EndBerserk__12CPlayerStats": 0x80046D38,
    "StartBerserk__12CPlayerStats": 0x80046E70,
    "ModifyDamageAmountByCharacterStrength__12CPlayerStatsUs": 0x8004746C,
    "func_800474FC": 0x800474FC,
    "func_80047C9C": 0x80047C9C,
    "func_80047E2C": 0x80047E2C,
    "func_80048218": 0x80048218,
    "func_800482A8": 0x800482A8,
    "func_80048D3C": 0x80048D3C,
    "func_80048DA8": 0x80048DA8,
    "Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc": 0x80048E2C,
    "SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION": 0x80048FB8,
    "func_8004909C": 0x8004909C,
    "SwapToCharredTextures__8CTexSwap": 0x800490E8,
    "SwapToAltTextures__8CTexSwap": 0x80049188,
    "SwapToAltPancakeTextures__8CTexSwap": 0x80049218,
    "UndoCharredTextures__8CTexSwap": 0x800492B8,
    "UndoAltTextures__8CTexSwap": 0x80049348,
    "Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc": 0x800493B8,
    "func_80049E34": 0x80049E34,
    "PowerupInput__12CPlayerStats": 0x80047CE8,
    "func_80047EA8": 0x80047EA8,
    "func_80048060": 0x80048060,
    "Initialise__8CPancakeP15PLYR_BASIC_INFO": 0x80046030,
    "StartPancake__8CPancake": 0x80046194,
    "PreRenderProcess__8CPancake": 0x800465B8,
    # Player Subsystems Batch 8 (16 functions)
    "func_8003CE3C": 0x8003CE3C,
    "PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc": 0x8003DBF4,
    "PLYR_CheckRightStickInput__FUcUcUc": 0x8003E028,
    "PLYR_InputGetInputs__FUcUcUc": 0x8003D9FC,
    "UnFreezePlayer__11CPlayerAnim": 0x8003BBE0,
    "KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24": 0x8003BEC4,
    "DropCarried__13CPlayerObjectb": 0x80044B7C,
    "func_80048758": 0x80048758,
    "func_80048BF0": 0x80048BF0,
    "func_8004A0F4": 0x8004A0F4,
    "func_8004A414": 0x8004A414,
    "Reset__12CCharacterAI": 0x80049428,
    "func_80049F08": 0x80049F08,
    "func_8004A1B4": 0x8004A1B4,
    "Update__12CPlayerShock": 0x800467AC,
    "Update__12CPlayerStatsUl": 0x800471F8,
    # Batch 9 Functions (16 functions)
    "ActivateAllObjects__12CEnvironment": 0x8002F64C,
    "RenderHazards__8CHazards": 0x8002F334,
    "SwitchDeadFlamerOn__8CHazardsUc": 0x8002EB00,
    "DeactivateFlamer__8CHazardsUc": 0x8002EB20,
    "ActivateFlamer__8CHazardsUc": 0x8002EB40,
    "func_8002EBCC": 0x8002EBCC,
    "func_8002EB60": 0x8002EB60,
    "KillAllLevelFlamers__8CHazards": 0x8002E96C,
    "func_8002E490": 0x8002E490,
    "func_8002F3EC": 0x8002F3EC,
    "func_8002F434": 0x8002F434,
    "InformGeneratorsOfObjDestruction__12CEnvironmentUc": 0x8002D64C,
    "func_8002D1F4": 0x8002D1F4,
    "func_8002D2AC": 0x8002D2AC,
    "func_8004A524": 0x8004A524,
    "func_8004A5C4": 0x8004A5C4,
    # Batch 10 Functions (16 functions)
    "func_8004A664": 0x8004A664,
    "func_8004A714": 0x8004A714,
    "func_8004AA84": 0x8004AA84,
    "func_8004DB2C": 0x8004DB2C,
    "func_8004DF58": 0x8004DF58,
    "func_8004DF84": 0x8004DF84,
    "func_8004DFB0": 0x8004DFB0,
    "SetInternalVariables__4Csfx": 0x80055644,
    "func_80055614": 0x80055614,
    "Render__11CPlayerAnim": 0x8003B720,
    "func_8004DB48": 0x8004DB48,
    "func_8004AE64": 0x8004AE64,
    "func_8004A928": 0x8004A928,
    "func_8004A7C0": 0x8004A7C0,
    "PickupNearest__13CPlayerObject": 0x80044DFC,
    "ThrowCarried__13CPlayerObjectP5Vec3Ff": 0x80044FBC,
    # Batch 11 Functions (16 functions)
    "RenderObjectsDebugShit__12CEnvironment": 0x800340A8,
    "UseHeldWeapon__12CEnvironmentUc": 0x80031790,
    "HeadswapObject__12CEnvironmentUcUc": 0x80031690,
    "func_8005EFF0": 0x8005EFF0,
    "CreateElectrocutedEffect__4CsfxUc": 0x80056550,
    "func_8002FC54": 0x8002FC54,
    "func_80030354": 0x80030354,
    "func_8005FA00": 0x8005FA00,
    "DectivateAllObjects__12CEnvironment": 0x8002F658,
    "ENV_ResetSurfaces__Fv": 0x800340AC,
    "func_80030530": 0x80030530,
    "Reset__4Csfx": 0x80055F30,
    "func_8002E8EC": 0x8002E8EC,
    "CreateMystery__12CEnvironmentP5Vec3F": 0x8002E2B4,
    "CreateLaidMine__12CEnvironmentP5Vec3FN21": 0x8002E338,
    "CreateCostumeToken__12CEnvironmentP5Vec3FT1": 0x8002E3D8,
    # Batch 12 Functions (16 functions)
    "func_8007BC70": 0x8007BC70,
    "func_80079E40": 0x80079E40,
    "func_8007BCC4": 0x8007BCC4,
    "StopMusic__6CAudio": 0x8007B080,
    "IsEventActive__6CAudioPv": 0x8007B98C,
    "func_8007B9B0": 0x8007B9B0,
    "StopEvent__6CAudioPv": 0x8007B9D4,
    "StartMusic__6CAudio": 0x8007B054,
    "StopFeLevelSound__6CAudio": 0x8007ABA0,
    "StartGenericSound__6CAudioi": 0x8007B844,
    "StartCommentarySound__6CAudioi": 0x8007B878,
    "func_8007B9F8": 0x8007B9F8,
    "Pause__6CAudio": 0x8007ABD0,
    "Unpause__6CAudio": 0x8007AC10,
    "func_8007BB74": 0x8007BB74,
    "func_8007BC78": 0x8007BC78,
    # Batch 13 Functions (16 functions)
    "func_80060864": 0x80060864,
    "func_80060324": 0x80060324,
    "func_80079644": 0x80079644,
    "StopBouncingText__4COSDb": 0x8005FC78,
    "func_8007AE9C": 0x8007AE9C,
    "HowManyAvailableObjects__12CEnvironmentUc": 0x80031ECC,
    "GetBankForCharacter__6CAudioUc": 0x8007AA0C,
    "StartSting__6CAudioUc": 0x8007ADA8,
    "StartLevelSound__6CAudioi": 0x8007B7F4,
    "func_8007AA58": 0x8007AA58,
    "PushObject__12CEnvironmentUcUcP5Vec3F": 0x800316AC,
    "func_8007A9B0": 0x8007A9B0,
    "AUD_GenerateEventFromList": 0x8007B794,
    "StartSoundFromBank__6CAudioiUc": 0x8007B8AC,
    "func_8007BB14": 0x8007BB14,
    "DeactivateObject__12CEnvironmentUc": 0x80030E00,
    # Batch 14 Functions (16 functions)
    "func_8005F33C": 0x8005F33C,
    "StartFeSound__6CAudioi": 0x8007AAAC,
    "CheckAndStopBerserkCommentary__4COSD": 0x800607F4,
    "func_8007BAA4": 0x8007BAA4,
    "func_8007BA30": 0x8007BA30,
    "func_800302D4": 0x800302D4,
    "func_8007A82C": 0x8007A82C,
    "func_8007A8AC": 0x8007A8AC,
    "StartGeneralCharacterSound__6CAudioiUc": 0x8007B90C,
    "func_8007BCE4": 0x8007BCE4,
    "func_8007A92C": 0x8007A92C,
    "SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX": 0x80031708,
    "DropObject__12CEnvironmentUcP5Vec3F": 0x80031E44,
    "InitLightingEnvironment__12CEnvironmentUc": 0x8002F460,
    "func_8007AB14": 0x8007AB14,
    "func_80063548": 0x80063548,
    # Batch 15 Functions (16 functions)
    "SetMasterVolumes__6CAudioff": 0x8007AD0C,
    "IsObjectABomb__12CEnvironmentP6OBJECT": 0x80031F18,
    "FeLoad__6CAudio": 0x8007ADF8,
    "func_80056300": 0x80056300,
    "func_8002F338": 0x8002F338,
    "RenderGenericOSD__4COSD": 0x80065898,
    "func_8007BBB8": 0x8007BBB8,
    "func_8007AC50": 0x8007AC50,
    "func_8006087C": 0x8006087C,
    "LayMine__12CEnvironmentUcP5Vec3FT2f": 0x80031B60,
    "func_8007A30C": 0x8007A30C,
    "GetFadeLevel__4COSDP5Vec3FN21": 0x80060710,
    "CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc": 0x80031948,
    "DestroyClosestMines__12CEnvironmentUcP5Vec3Ff": 0x80031A54,
    "SetUpHeadImages__4COSDUcUcUc": 0x8005FA34,
    "func_80056570": 0x80056570,
    # Batch 16 Functions (16 functions)
    "UpdateFlamerPosition__8CHazardsUcP5Vec3FT2": 0x8002E9D8,
    "IsRespawnPointFree__12CEnvironmentP5Vec3F": 0x8002D520,
    "PickupObject__12CEnvironmentUcUc": 0x80031560,
    "StartBouncingText__4COSDPcT1ffbT5": 0x8005FB44,
    "func_8005F3A0": 0x8005F3A0,
    "func_8006255C": 0x8006255C,
    "RenderPauseMenu__4COSD": 0x800626AC,
    "func_8006573C": 0x8006573C,
    "ENV_HandleEvents__FUiUiUi": 0x8002F4EC,
    "LoadAndInitMusic__6CAudiob": 0x8007AEE0,
    "func_8005EE68": 0x8005EE68,
    "func_800563B0": 0x800563B0,
    "func_800623BC": 0x800623BC,
    "ProcessMysteryGeneration__12CEnvironment": 0x8002DD08,
    "RenderTeamOSD__4COSDUcUc": 0x800635DC,
    "LoadObjectRenderInfo__12CEnvironmentUcPUcUc": 0x80030380,
    # Batch 17 Functions (16 functions)
    "TIME_GetElapsedGameTime__Fv": 0x80029FF0,
    "ResetRoundTickCounter": 0x80029ED8,
    "TIME_ResetAll__Fv": 0x80029EE8,
    "func_80029EAC": 0x80029EAC,
    "SAVE_GetUnlockedCharacter__FUc": 0x800297C4,
    "APP_ResetTempMemHeap__Fv": 0x8000F4B4,
    "TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F": 0x8006FA88,
    "func_80079634": 0x80079634,
    "func_8007963C": 0x8007963C,
    "setGDS__9C2DSpriteP7PSR_GDS": 0x800101B8,
    "func_800101C0": 0x800101C0,
    "func_800101C8": 0x800101C8,
    "func_8001083C": 0x8001083C,
    "func_80010844": 0x80010844,
    "func_8001084C": 0x8001084C,
    "func_80010854": 0x80010854,
    # Batch 18 Functions (16 functions)
    "func_800091C8": 0x800091C8,
    "func_8000D23C": 0x8000D23C,
    "func_8000D240": 0x8000D240,
    "func_8000D244": 0x8000D244,
    "func_8000F504": 0x8000F504,
    "func_8000FC40": 0x8000FC40,
    "InitialiseMPEG__9CFrontEnd": 0x80014540,
    "func_80009F98": 0x80009F98,
    "func_8000A468": 0x8000A468,
    "func_8000F518": 0x8000F518,
    "func_80012AC0": 0x80012AC0,
    "func_80012AC8": 0x80012AC8,
    "func_80012B50": 0x80012B50,
    "func_8001598C": 0x8001598C,
    "func_80015994": 0x80015994,
    "func_8002C028": 0x8002C028,
    # Batch 19 Functions (16 functions)
    "func_800C71D8": 0x800C71D8,
    "func_800C71E4": 0x800C71E4,
    "func_800C7270": 0x800C7270,
    "sceSifLoadModule": 0x800C71DC,
    "func_800C71E8": 0x800C71E8,
    "func_800087C8": 0x800087C8,
    "func_80009FA0": 0x80009FA0,
    "func_8000FC34": 0x8000FC34,
    "func_800103C8": 0x800103C8,
    "func_800123A8": 0x800123A8,
    "func_8002BD94": 0x8002BD94,
    "func_800091B8": 0x800091B8,
    "func_8000F508": 0x8000F508,
    "func_80009F80": 0x80009F80,
    "func_8000A470": 0x8000A470,
    "APP_AreWeInGameMode__Fv": 0x8000C6E4,
    # Batch 20 Functions (16 functions)
    "func_8009E36C": 0x8009E36C,
    "func_800C7274": 0x800C7274,
    "func_800C7280": 0x800C7280,
    "func_800C728C": 0x800C728C,
    "func_800077D4": 0x800077D4,
    "func_8000781C": 0x8000781C,
    "func_80007838": 0x80007838,
    "func_80007854": 0x80007854,
    "func_80007870": 0x80007870,
    "func_8000788C": 0x8000788C,
    "func_800078A8": 0x800078A8,
    "func_800078C4": 0x800078C4,
    "func_80009664": 0x80009664,
    "func_8000C684": 0x8000C684,
    "func_8000916C": 0x8000916C,
    "func_800091CC": 0x800091CC,
    # Batch 21 Functions (16 functions)
    "func_8000898C": 0x8000898C,
    "func_80010E74": 0x80010E74,
    "func_800087B0": 0x800087B0,
    "func_80010E5C": 0x80010E5C,
    "func_80009D30": 0x80009D30,
    "func_8000FC44": 0x8000FC44,
    "func_80010660": 0x80010660,
    "GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc": 0x8006FA64,
    "sceGsSyncV": 0x800C71F0,
    "func_80009190": 0x80009190,
    "func_8000A074": 0x8000A074,
    "func_8000C620": 0x8000C620,
    "func_80010378": 0x80010378,
    "func_800103A0": 0x800103A0,
    "func_8009FC98": 0x8009FC98,
    "func_800C6FC8": 0x800C6FC8,
    # Batch 22 Functions (16 functions)
    "DBClose": 0x800AC010,
    "DBOpen": 0x800AC014,
    "func_800AE7A4": 0x800AE7A4,
    "func_800AECAC": 0x800AECAC,
    "func_800AEE8C": 0x800AEE8C,
    "PSR_SetFieldBlendLevel": 0x800B6AA0,
    "PSR_SetBlackAsAlpha": 0x800B6AA4,
    "func_800B6D84": 0x800B6D84,
    "PSR_SFX_SetDebugConsole": 0x800B6D88,
    "func_800B6DB4": 0x800B6DB4,
    "func_800B6DC0": 0x800B6DC0,
    "func_800B6DC4": 0x800B6DC4,
    "PSR_FlipBuffers": 0x800B9D18,
    "func_800BBCCC": 0x800BBCCC,
    "func_800BBCE4": 0x800BBCE4,
    "func_800BF4C0": 0x800BF4C0,
    # Batch 23 Functions (16 functions)
    "func_800C0368": 0x800C0368,
    "func_800C10AC": 0x800C10AC,
    "func_800C57BC": 0x800C57BC,
    "func_800CB15C": 0x800CB15C,
    "func_800CBDB0": 0x800CBDB0,
    "func_800CCA60": 0x800CCA60,
    "func_800CDC58": 0x800CDC58,
    "func_8008005C": 0x8008005C,
    "func_800AF424": 0x800AF424,
    "func_800B6A90": 0x800B6A90,
    "func_800B6A98": 0x800B6A98,
    "func_800B6DAC": 0x800B6DAC,
    "func_800B6DB8": 0x800B6DB8,
    "func_800D01DC": 0x800D01DC,
    "func_800D01F0": 0x800D01F0,
    "func_800B27B0": 0x800B27B0,
    # Batch 24 Functions (16 functions)
    "func_80088414": 0x80088414,
    "func_8008841C": 0x8008841C,
    "func_80088424": 0x80088424,
    "func_8008842C": 0x8008842C,
    "func_80088434": 0x80088434,
    "func_8008843C": 0x8008843C,
    "PPCMfmsr": 0x800883C0,
    "PPCMfhid0": 0x800883D0,
    "PPCMthid0": 0x800883D8,
    "PPCMfl2cr": 0x800883E0,
    "PPCMtdec": 0x800883F0,
    "PPCMfhid2": 0x8008848C,
    "PPCMthid2": 0x80088494,
    "PPCMtwpar": 0x8008849C,
    "PPCSetFpNonIEEEMode": 0x800884CC,
    "func_800C7868": 0x800C7868,
    "__shr2u": 0x8007FF4C,
    "func_8007FF50": 0x8007FF50,
    "func_8007FF54": 0x8007FF54,
    "__shr2i": 0x8007FF5C,
    "func_800871EC": 0x800871EC,
    "func_8008A390": 0x8008A390,
    "__DBExceptionDestination": 0x80092880,
    "func_8008BA8C": 0x8008BA8C,
    "__OSDBJump": 0x80088E04,
    # Batch 25 Functions (16 functions)
    "func_800814C8": 0x800814C8,
    "func_8007C24C": 0x8007C24C,
    "musunk_FUN_8007c2f0": 0x8007C2F0,
    "func_800C5A54": 0x800C5A54,
    "func_800BB340": 0x800BB340,
    "func_800BCF9C": 0x800BCF9C,
    "func_800BF40C": 0x800BF40C,
    "func_800BF42C": 0x800BF42C,
    "func_800BF44C": 0x800BF44C,
    "func_800C10B0": 0x800C10B0,
    "func_800B5CF8": 0x800B5CF8,
    "func_800B5D18": 0x800B5D18,
    "func_800B5D38": 0x800B5D38,
    "OSGetTick": 0x8008E860,
    "APP_Malloc__FUiUiUi": 0x8000F3B8,
    "func_800AE1A4": 0x800AE1A4,
    # Batch 26 Functions (16 functions)
    "func_8007C9BC": 0x8007C9BC,
    "func_8007C9D0": 0x8007C9D0,
    "func_800C5A78": 0x800C5A78,
    "func_800D01B4": 0x800D01B4,
    "func_800D01C8": 0x800D01C8,
    "func_800D04EC": 0x800D04EC,
    "OSInitThreadQueue": 0x8008CFE8,
    "ICFlashInvalidate": 0x80089E0C,
    "DCEnable": 0x80089CE0,
    "ICEnable": 0x80089E1C,
    "func_800B8518": 0x800B8518,
    "OSSetCurrentHeap": 0x80089940,
    "OSGetTime": 0x8008E848,
    "func_800BBCD0": 0x800BBCD0,
    "__OSGetDIConfig": 0x80088F80,
    "CHR_ReturnNumberOfFrames": 0x800AF400,
    # Batch 27 Functions (16 functions)
    "PPCMtmsr": 0x800883C8,
    "func_80085E08": 0x80085E08,
    "OSGetArenaHi": 0x80089A2C,
    "OSGetArenaLo": 0x80089A34,
    "OSSetArenaHi": 0x80089A3C,
    "OSSetArenaLo": 0x80089A44,
    "func_800CAA44": 0x800CAA44,
    "func_800CBE48": 0x800CBE48,
    "func_800CCFF0": 0x800CCFF0,
    "func_800CCFF8": 0x800CCFF8,
    "func_800CDC5C": 0x800CDC5C,
    "func_800CDC64": 0x800CDC64,
    "func_800D0764": 0x800D0764,
    "func_800D076C": 0x800D076C,
    "func_800D0A90": 0x800D0A90,
    "func_800CAA38": 0x800CAA38,
    # Batch 28 Functions (16 functions)
    "OSGetCurrentContext": 0x8008A3F4,
    "OSGetCurrentThread": 0x8008CFF8,
    "func_800B3F1C": 0x800B3F1C,
    "func_800B3F28": 0x800B3F28,
    "func_800B3F48": 0x800B3F48,
    "func_800B4B5C": 0x800B4B5C,
    "func_800B4B68": 0x800B4B68,
    "PSR_SetCurrentBackgroundTexture": 0x800B5598,
    "PSR_SetCurrentLightingEnv": 0x800B5D58,
    "func_800B65EC": 0x800B65EC,
    "func_800B6E08": 0x800B6E08,
    "func_800B7F78": 0x800B7F78,
    "func_800B82F8": 0x800B82F8,
    "func_800B9DFC": 0x800B9DFC,
    "PSR_RegisterMalloc": 0x800B9E74,
    "func_800B9F20": 0x800B9F20,
    # Batch 29 Functions (16 functions)
    "PSR_SetShadowVolumeMode": 0x800BA0B0,
    "func_800CB980": 0x800CB980,
    "func_800CC814": 0x800CC814,
    "OSCreateAlarm": 0x80089018,
    "func_800B5AF4": 0x800B5AF4,
    "func_800C78A8": 0x800C78A8,
    "func_800CA694": 0x800CA694,
    "func_800B3F34": 0x800B3F34,
    "func_800B82E4": 0x800B82E4,
    "func_800C4C70": 0x800C4C70,
    "func_800CB160": 0x800CB160,
    "func_800CA0C0": 0x800CA0C0,
    "func_800C2A4C": 0x800C2A4C,
    "__OSGetExceptionHandler": 0x80088E24,
    "__OSSetExceptionHandler": 0x80088E08,
    "__DBIsExceptionMarked": 0x80092890,
    # Batch 30 Functions (16 functions)
    "__OSSyncSram": 0x8008CA7C,
    "SITransferCommands": 0x80091AEC,
    "func_800CA2D4": 0x800CA2D4,
    "DSPCheckMailToDSP": 0x800D0980,
    "func_800D0990": 0x800D0990,
    "func_8007FACC": 0x8007FACC,
    "__OSGetInterruptHandler": 0x8008B0C8,
    "SISetCommand": 0x80091AD8,
    "DSPSendMailToDSP": 0x800D09B8,
    "DSPReadMailFromDSP": 0x800D09A0,
    "__OSSetInterruptHandler": 0x8008B0AC,
    "func_800B654C": 0x800B654C,
    "func_800C7CB4": 0x800C7CB4,
    "func_800CA2E4": 0x800CA2E4,
    "func_80090EA8": 0x80090EA8,
    "func_800CA6F8": 0x800CA6F8,
    # Batch 31 Functions (16 functions)
    "func_800CA7A8": 0x800CA7A8,
    "func_800CA7C4": 0x800CA7C4,
    "func_800CA7E0": 0x800CA7E0,
    "func_800CEC8C": 0x800CEC8C,
    "func_80080D6C": 0x80080D6C,
    "func_800C9C24": 0x800C9C24,
    "func_800CA2B4": 0x800CA2B4,
    "func_800CA6D8": 0x800CA6D8,
    "func_800CA714": 0x800CA714,
    "func_800CA734": 0x800CA734,
    "func_800CA754": 0x800CA754,
    "func_800CEAE8": 0x800CEAE8,
    "rand": 0x800827AC,
    "PSR_SetRendererMaximum": 0x800B9E50,
    "func_800CB138": 0x800CB138,
    "OSGetConsoleType": 0x800885FC,
    # Batch 32 Functions (16 functions)
    "func_8007FAB4": 0x8007FAB4,
    "func_800C01AC": 0x800C01AC,
    "func_800C0D88": 0x800C0D88,
    "PSR_SetShadowVolumeIntensity": 0x800B9FF8,
    "func_800BF4F8": 0x800BF4F8,
    "func_800C0EBC": 0x800C0EBC,
    "func_800C21AC": 0x800C21AC,
    "func_800CEB08": 0x800CEB08,
    "func_800CEB30": 0x800CEB30,
    "func_800CEC64": 0x800CEC64,
    "func_800077F0": 0x800077F0,
    "func_80008A4C": 0x80008A4C,
    "UpdateGravityVector__12CEnvironmentP5Vec3F": 0x8002C174,
    "func_800CBD84": 0x800CBD84,
    "OSClearContext": 0x8008A560,
    "DBInit": 0x80092810,
    # Batch 33 Functions (Combat, AI, Player & Animation Subsystem, 16 functions)
    "func_800627FC": 0x800627FC,
    "func_800496F8": 0x800496F8,
    "func_8004D7F4": 0x8004D7F4,
    "func_8004DBC4": 0x8004DBC4,
    "func_8004AB18": 0x8004AB18,
    "Update__11CFacialAnimb": 0x8003CA64,
    "PLYR_AddInForcedInputs__FUlfUc": 0x8003DCE4,
    "Process__8CPancakeP5Vec3FP10PSR_MATRIX": 0x8004629C,
    "FreezePlayer__11CPlayerAnimbN31": 0x8003B8C8,
    "PreRenderProcess__11CPlayerAnimb": 0x8003B4A4,
    "Reset__11CPlayerAnim": 0x8003665C,
    "Initialise__11CPlayerAnimP5Vec3FN21P15PLYR_BASIC_INFOUc": 0x800363E0,
    "Render__10CPlayerHatP10PSR_MATRIX": 0x8003D6F8,
    "func_8003CFF8": 0x8003CFF8,
    "ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb": 0x80045920,
    "func_80045C58": 0x80045C58,
    # Batch 34 Functions (Combat, OSD HUD & Attack Controllers, 16 functions)
    "ResetPowerup__12CPlayerStats": 0x80047E10,
    "func_80044A54": 0x80044A54,
    "func_800621A4": 0x800621A4,
    "Render__4COSD": 0x80065950,
    "func_80061ACC": 0x80061ACC,
    "func_8006093C": 0x8006093C,
    "func_800612E4": 0x800612E4,
    "OSD_EventHandler__FUiUiUi": 0x8005F00C,
    "RenderHead2__4COSDUc": 0x80064C18,
    "func_800488A4": 0x800488A4,
    "ProcessBouncingText__4COSD": 0x8005FCBC,
    "ProcessInputToGetNewAnim__11CPlayerAnimUlUc": 0x800394BC,
    "ComputeFadeLevels__4COSDUc": 0x80060344,
    "InitialisePauseMenu__4COSDUc": 0x80063178,
    "RenderHead1__4COSDUc": 0x80064840,
    "RenderWeaponPowerUp__4COSDUc": 0x8006512C,
    # Environment Batch 1 (Batch 33 in Environment Subsystem, 16 functions)
    "func_80008428": 0x80008428,
    "func_80008808": 0x80008808,
    "func_800089F4": 0x800089F4,
    "func_80008A20": 0x80008A20,
    "func_800087D4": 0x800087D4,
    "func_80008AB8": 0x80008AB8,
    "lbl_8006E61C": 0x8006E61C,
    "RemoveControlPoint__7CCameraUc": 0x8002B37C,
    "func_8002BFE8": 0x8002BFE8,
    "func_80007500": 0x80007500,
    "func_80007794": 0x80007794,
    "func_80008A78": 0x80008A78,
    "func_80008B58": 0x80008B58,
    "func_800089A0": 0x800089A0,
    "func_800083D0": 0x800083D0,
    "RemoveBoxingRingExtraControls__7CCamera": 0x8002C118,
    # Environment Batch 2 (Batch 34 in Environment Subsystem, 16 functions)
    "func_80008AEC": 0x80008AEC,
    "func_80008BA0": 0x80008BA0,
    "AddControlPoint__7CCameraP5Vec3FT1b": 0x8002B2E8,
    "func_800078E0": 0x800078E0,
    "CutImmediately__7CCameraf": 0x8002BE8C,
    "func_80007A1C": 0x80007A1C,
    "func_80007978": 0x80007978,
    "func_80008834": 0x80008834,
    "func_800088E0": 0x800088E0,
    "UpdateLocalControls__7CCamera": 0x8002BF24,
    "Reset__10CKitchenSE": 0x8006E554,
    "func_800082F4": 0x800082F4,
    "func_8002C030": 0x8002C030,
    "func_8002BDA0": 0x8002BDA0,
    "func_80007540": 0x80007540,
    "func_80008200": 0x80008200,
    # Environment Batch 3 (Batch 35 in Environment Subsystem, 16 functions)
    "func_80009114": 0x80009114,
    "func_80009140": 0x80009140,
    "func_80009980": 0x80009980,
    "func_800099AC": 0x800099AC,
    "func_80009D04": 0x80009D04,
    "func_80009B40": 0x80009B40,
    "func_80009F44": 0x80009F44,
    "func_800091F0": 0x800091F0,
    "func_80009A8C": 0x80009A8C,
    "func_800090C0": 0x800090C0,
    "func_8000992C": 0x8000992C,
    "func_80009A38": 0x80009A38,
    "func_80009CAC": 0x80009CAC,
    "func_80009C50": 0x80009C50,
    "func_800099D8": 0x800099D8,
    "func_80009BF0": 0x80009BF0,
    # Environment Batch 4 (Batch 36 in Environment Subsystem, 16 functions)
    "func_8002AB4C": 0x8002AB4C,
    "APP_RenderGameEnvironment__Fv": 0x8000D204,
    "func_80009FAC": 0x80009FAC,
    "func_80009ADC": 0x80009ADC,
    "func_80009B7C": 0x80009B7C,
    "func_8000974C": 0x8000974C,
    "func_80009684": 0x80009684,
    "func_8002B654": 0x8002B654,
    "SwitchOff__10CKitchenSE": 0x8006E858,
    "func_8002A6A8": 0x8002A6A8,
    "func_80009800": 0x80009800,
    "func_80007D10": 0x80007D10,
    "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21": 0x8002A090,
    "Initialise__7CCamera": 0x8002A218,
    "ObjectInRange__12CEnvironmentP5Vec3Ff": 0x80031260,
    "ProcessPropGenerators__12CEnvironment": 0x8002D6EC,
    # Batch 35 Functions (Combat, Player & Animation Subsystem, 16 functions)
    "ProcessWeaponGenerators__12CEnvironment": 0x8002D91C,
    "func_80061DA4": 0x80061DA4,
    "DetermineFinalSkeletonMatrices__11CPlayerAnim": 0x80037E1C,
    "SetPlayerLighting__12CPlayerLight": 0x8003E448,
    "func_80048318": 0x80048318,
    "PlayerHasFinishedIntro__11CPlayerAnim": 0x80037744,
    "func_8006160C": 0x8006160C,
    "ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb": 0x8003C490,
    "Reset__4COSD": 0x8005F4D8,
    "RenderHealthBar1__4COSDUc": 0x80063D4C,
    "RenderHealthBar2__4COSDUc": 0x800642BC,
    "RenderStaticOSDParts__4COSDUc": 0x80063784,
    "UpdateCarried__13CPlayerObjectP10PSR_MATRIX": 0x80045180,
    "ProcessExternalInteractions__11CPlayerAnimUc": 0x80038EBC,
    "func_80060C4C": 0x80060C4C,
    "DamagePlayer__12CPlayerStatsfb": 0x80047590,
    # Environment Batch 5 (Batch 37 in Environment Subsystem, 16 functions)
    "StartShake__7CCamerafUsUc": 0x8002AB00,
    "func_8000D248": 0x8000D248,
    "func_8000D814": 0x8000D814,
    "func_8000D748": 0x8000D748,
    "func_80070A6C": 0x80070A6C,
    "func_80070AB0": 0x80070AB0,
    "func_800700AC": 0x800700AC,
    "func_800700E4": 0x800700E4,
    "func_800701B8": 0x800701B8,
    "func_800701BC": 0x800701BC,
    "func_80007634": 0x80007634,
    "CalcThrowVelocity__12CEnvironmentP5Vec3FUc": 0x80031798,
    "func_800706C4": 0x800706C4,
    "func_8002D35C": 0x8002D35C,
    "func_80009478": 0x80009478,
    "func_8007087C": 0x8007087C,
    "ResetTextures__10CKitchenSEb": 0x8006E650,
    "ThrowObject__12CEnvironmentUcUcUcP5Vec3FT4Uc": 0x80031C28,
    "LoadAndInitialiseData__9CMarketSE": 0x80070484,
    "func_8007051C": 0x8007051C,
    "func_80070670": 0x80070670,
    "func_80009234": 0x80009234,
    # Environment Batch 6 (Batch 38 in Environment Subsystem, 16 functions)
    "func_8006E170": 0x8006E170,
    "func_8006E61C": 0x8006E61C,
    "func_8002C174": 0x8002C174,
    "func_8006FA64": 0x8006FA64,
    "func_80031690": 0x80031690,
    "func_800316AC": 0x800316AC,
    "func_80031708": 0x80031708,
    "stub_80031790": 0x80031790,
    "func_80031ECC": 0x80031ECC,
    "func_80030E00": 0x80030E00,
    "stub_8006FA88": 0x8006FA88,
    "func_80031560": 0x80031560,
    "func_8002C1A0": 0x8002C1A0,
    "func_8002C234": 0x8002C234,
    "func_80031F18": 0x80031F18,
    "func_80031B60": 0x80031B60,
    # Environment Batch 7 (Batch 39 in Environment Subsystem, 16 functions)
    "func_800795E8": 0x800795E8,
    "func_8006C540": 0x8006C540,
    "func_800779E0": 0x800779E0,
    "func_80068E7C": 0x80068E7C,
    "LoadAndInitialiseData__10CHauntedSE": 0x8006CBC4,
    "func_8006CC64": 0x8006CC64,
    "func_80076950": 0x80076950,
    "func_80076880": 0x80076880,
    "func_80074E1C": 0x80074E1C,
    "func_8006AF90": 0x8006AF90,
    "func_8007672C": 0x8007672C,
    "func_80068CF4": 0x80068CF4,
    "LoadAndInitialiseData__11CWildWestSE": 0x800775B4,
    "func_80077D08": 0x80077D08,
    "func_800773C8": 0x800773C8,
    "SCRAP_CarCubeDestroyed__FP5Vec3F": 0x8007283C,
}

# Frontend/audio recovery is kept separate from the shared player module.
VERIFIED_FUNCTION_ADDRESSES.update({
    "func_800C7750": 0x800C7750,
    "func_800C77BC": 0x800C77BC,
    "func_800C7818": 0x800C7818,
    "func_800BBEE4": 0x800BBEE4,
    "func_80027E1C": 0x80027E1C,
    "func_80017C70":0x80017C70,"func_80017CF4":0x80017CF4,"func_80018038":0x80018038,
    "func_8001812C":0x8001812C,"func_8001814C":0x8001814C,
    "func_80010040":0x80010040,"func_80010054":0x80010054,"func_8001006C":0x8001006C,"func_80010078":0x80010078,
    "StartFeSound__6CAudioi":0x8007AAAC,"StartGenericSound__6CAudioi":0x8007B844,"StartCommentarySound__6CAudioi":0x8007B878,
    "func_80017B38":0x80017B38,
    "func_8001780C":0x8001780C,"func_80017A28":0x80017A28,"func_80017A48":0x80017A48,
    "func_80016FFC":0x80016FFC,"func_80017674":0x80017674,
    "func_80016968":0x80016968,"func_80016BA8":0x80016BA8,
    "func_80016C48":0x80016C48,"func_80016DE8":0x80016DE8,
    "func_80016454":0x80016454,"func_800165D8":0x800165D8,
    "func_800166B4":0x800166B4,"func_800166F0":0x800166F0,
    "func_80016804":0x80016804,"func_80016888":0x80016888,"func_800168AC":0x800168AC,
    "func_800295DC":0x800295DC,"func_80029B8C":0x80029B8C,"func_8001609C":0x8001609C,
    "func_8001598C":0x8001598C,"func_80015994":0x80015994,"func_80015F54":0x80015F54,
    "SAVE_GetNextLevelInProgression__FUc":0x8002954C,
    "SAVE_GetNextOpponentFromLevel__FUcUc":0x8002957C,
    "SAVE_IsLevelAvailableInProgression__FUcUc":0x80029764,
    "SAVE_GetUnlockedCharacter__FUc":0x800297C4,
    "SAVE_UpdateProgression__FUc":0x800297DC,"SAVE_UnlockCostume__FUcUc":0x800299AC,
    "SAVE_IsCostumeUnlocked__FUcUc":0x80029A24,"func_80029AA0":0x80029AA0,"func_80029B14":0x80029B14,
    "SetSky__9FE_CLevelb":0x800138D0,"func_80012D44":0x80012D44,
    "func_80012B9C":0x80012B9C,"func_800627FC":0x800627FC,
    "func_80011644":0x80011644,"func_8001170C":0x8001170C,
    "func_80011D70":0x80011D70,"func_80011DD4":0x80011DD4,
    "func_8001210C":0x8001210C,"func_80012210":0x80012210,
    "func_80012240":0x80012240,"func_800122CC":0x800122CC,
    "func_80012358":0x80012358,"func_800123B4":0x800123B4,
    "func_800127E8":0x800127E8,"func_8001288C":0x8001288C,
    "func_80012988":0x80012988,"func_80012A88":0x80012A88,
    "func_80012AD0":0x80012AD0,"func_80012B58":0x80012B58,
    "func_80010700":0x80010700,"func_80010740":0x80010740,
    "__9FE_CLabel":0x80010784,"func_8001080C":0x8001080C,
    "func_80010E88":0x80010E88,"func_80010EDC":0x80010EDC,
    "func_80010F4C":0x80010F4C,"func_80011094":0x80011094,
    "func_80011194":0x80011194,"func_80011284":0x80011284,
    "func_800112E4":0x800112E4,"func_800113EC":0x800113EC,
    "func_80011420":0x80011420,"func_80011464":0x80011464,
    "func_800114A8":0x800114A8,"func_8001150C":0x8001150C,
    "func_8007C404": 0x8007C404, "ProcessBouncingText__4COSD": 0x8005FCBC,
    "func_8001009C": 0x8001009C, "setCurrentShader__9C2DSpritePc": 0x800100CC,
    "func_80010108": 0x80010108, "func_800101D0": 0x800101D0,
    "func_80010254": 0x80010254, "func_8001034C": 0x8001034C,
    "func_800103D4": 0x800103D4, "func_80010418": 0x80010418,
    "func_8001044C": 0x8001044C, "func_800104EC": 0x800104EC,
    "__11FE_CControl": 0x800105A0, "func_80010620": 0x80010620,
    "__10FE_CBitmap": 0x80010684, "func_800106D0": 0x800106D0,
    "func_8007C138": 0x8007C138, "func_8007C164": 0x8007C164,
    "func_8007C314": 0x8007C314, "AUD_EventInstanceActive": 0x8007C34C,
    "func_8007C914": 0x8007C914, "func_8007C940": 0x8007C940,
    "func_8007C974": 0x8007C974, "func_8007CA70": 0x8007CA70,
    "func_8007CACC": 0x8007CACC, "func_8007CB14": 0x8007CB14,
    "func_8007CB48": 0x8007CB48, "func_8007CCF8": 0x8007CCF8,
    "func_8007CE98": 0x8007CE98, "func_8007BE70": 0x8007BE70,
    "func_8007C684": 0x8007C684, "func_8007C7E0": 0x8007C7E0,
    "func_8007C060": 0x8007C060, "func_8007C190": 0x8007C190,
    "func_8007C3A0": 0x8007C3A0, "func_8007C584": 0x8007C584,
    "func_8007C71C": 0x8007C71C, "func_8007C890": 0x8007C890,
    "func_8007C274": 0x8007C274, "func_8007C9E4": 0x8007C9E4,
    "func_8007CFF8": 0x8007CFF8, "func_8007D088": 0x8007D088,
    "func_8007BD64": 0x8007BD64,
    "setBackground__9CFrontEnd11BACKGROUNDS": 0x80015944,
    "Shutdown__9CFrontEnd": 0x8001599C, "FE_Load__FPcUi": 0x80015A04,
    "LoadData__9CFrontEndUc": 0x800156E4,
    "LoadLoadingScreenData__9CFrontEnd": 0x80015800,
    "func_80013F80": 0x80013F80, "func_8001432C": 0x8001432C,
    "func_800143A8": 0x800143A8, "func_800143B4": 0x800143B4,
    "func_80014408": 0x80014408, "func_80014460": 0x80014460,
    "func_800144BC": 0x800144BC, "func_80014F04": 0x80014F04,
    "func_800155BC": 0x800155BC, "func_8007BF28": 0x8007BF28,
    "func_8007CBB0": 0x8007CBB0, "func_8007CD60": 0x8007CD60,
    "func_8007CED8": 0x8007CED8,
    "ProcessBerserkBar__4COSDUc": 0x80060024,
    "RenderGrabTimer__4COSDUc": 0x80064F5C,
    "RenderBombTimer__4COSDUc": 0x80065528,
    "func_8007B0A4": 0x8007B0A4, "func_8007B378": 0x8007B378,
    "func_800621A4": 0x800621A4, "Render__4COSD": 0x80065950,
    "ComputeFadeLevels__4COSDUc": 0x80060344,
    "OSD_EventHandler__FUiUiUi": 0x8005F00C,
    "func_8006093C": 0x8006093C, "func_800612E4": 0x800612E4,
    "func_80061ACC": 0x80061ACC, "Reset__4COSD": 0x8005F4D8,
    "InitialisePauseMenu__4COSDUc": 0x80063178,
    "selectNextLevel__9FE_CLevelfff": 0x80013974,
    "func_80013C78": 0x80013C78, "func_80013FC4": 0x80013FC4,
    "func_80015A94": 0x80015A94, "func_80014FC4": 0x80014FC4,
    "func_80014024": 0x80014024, "func_80014064": 0x80014064,
    "func_800141C8": 0x800141C8, "func_80015D80": 0x80015D80,
    "func_80015DC0": 0x80015DC0, "RenderHead2__4COSDUc": 0x80064C18,
    "RenderHead1__4COSDUc": 0x80064840, "RenderWeaponPowerUp__4COSDUc": 0x8006512C,
    "func_80061DA4": 0x80061DA4, "func_8006160C": 0x8006160C,
    "RenderHealthBar1__4COSDUc": 0x80063D4C, "RenderHealthBar2__4COSDUc": 0x800642BC,
    "func_80062A44": 0x80062A44, "RenderStaticOSDParts__4COSDUc": 0x80063784,
    "Initialise__9CFrontEndUcUc": 0x80014544, "func_8005E70C": 0x8005E70C,
    "func_80068444": 0x80068444,
})

def parse_verified_reports():
    verified_by_name = {}
    verified_by_addr = {}

    def ingest(json_path, suite_name):
        p = ROOT / json_path
        if not p.exists():
            return
        data = json.loads(p.read_text(encoding="utf-8"))
        if data.get("status") != "passed":
            return
        # A past pass cannot certify changed source or harness files.
        hashes = data.get("source_sha256", {})
        if not hashes or any(not (ROOT / path).exists() or
                hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != sha
                for path, sha in hashes.items()):
            return
        if suite_name == "frontend_audio_osd":
            elf = ROOT / "build/research/frontend_candidates.elf"
            if not elf.exists() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("file_server_stubs", "field_accessors", "short_asm_helpers", "controller_wrapper", "frontend_init_wrapper", "frontend_misc_init", "frontend_misc_cleanup", "frontend_register_helpers", "func_80028768", "func_8007D298", "func_80082E00", "func_800B4D64", "func_80082B58", "func_800B9E08", "func_800800F0", "func_80082EA0", "func_80082E44", "func_80080620", "memset", "strcpy", "strcat", "func_80082C90", "memcpy", "func_80082EEC", "func_80082908", "strcmp", "func_80082BC4", "func_800871F4", "func_80086BF0", "func_80086A68", "func_80086B28", "main_guard", "os_ps_init", "cache_range_helpers", "cvt_fp2unsigned", "os_register_version"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("vector_helper_wrappers", "psr_retrace_drain", "technical_data_parser"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name == "func_800ACDA4":
            elf_hashes = data.get("elf_sha256_by_path", {})
            if not elf_hashes or any(not (ROOT / path).is_file() or
                    hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest
                    for path, digest in elf_hashes.items()):
                return
        if suite_name == "engine_handle_dispatch":
            elf_hashes = data.get("elf_sha256_by_path", {})
            if not elf_hashes or any(not (ROOT / path).is_file() or
                    hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest
                    for path, digest in elf_hashes.items()):
                return
        if suite_name in ("func_800C6FF0_group", "scene_value_setters"):
            elf_hashes = data.get("elf_sha256_by_path", {})
            if not elf_hashes or any(not (ROOT / path).is_file() or
                    hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest
                    for path, digest in elf_hashes.items()):
                return
        if suite_name in ("func_800C7790", "func_800C7214", "func_800C5354", "func_800C2310", "func_800BE468", "func_800ACD74", "func_800ACD40", "func_800BF4C4", "func_800C4CBC", "func_800C87D8", "func_800CA08C", "func_800C9BA4", "func_800C5384", "func_800C4F84", "func_800C4C84", "func_800C4470", "func_800C4CF0", "func_800C7110", "func_800C603C", "func_800C60C0", "func_800C6274", "func_800C6C00", "func_800C6C5C", "func_800C6CC0", "func_800C6D68", "func_800C6E38", "func_800C6EA4", "func_800C70D0", "func_800CEB58", "func_800CEB8C", "func_800CEBF8", "func_800CDAD4", "func_800CDB90", "func_8008EAF0", "func_8008F620", "func_8008F668", "EXIProbe", "func_8008F8D8", "func_8008FA98", "func_8008F98C", "EXISelect", "EXIDeselect", "EXIUnlock", "EXIInit", "func_800904E4", "func_80090524", "func_800908D4", "func_80090A60", "func_80090C1C", "func_800C0DE8", "func_800C0DAC", "func_80060C4C", "frontend_stream_wrappers"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("resource_io_wrappers", "bootstrap_technical_data", "bootstrap_events", "app_heap_reset", "filter_invalid_inputs_full"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("func_800C7750", "func_800C77BC", "func_800C7818"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("beach_event_curve", "beach_token_installer", "beach_event_helper", "beach_state", "beach_renderer"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("kitchen_process_full_candidate", "kitchen_render", "kitchen_reset_textures", "psr_geometry_lookup", "psr_flush_transfer_queue", "psr_renderer_cursor_advance", "psr_renderer_cursor_parser", "psr_renderer_parser_composed", "psr_renderer_cursor_chain_composed", "psr_renderer_record_decode", "frontend_bootstrap_wrapper", "audio_screen_call_wrapper", "func_80069778", "func_800CC820", "func_800C43D4", "func_800C9BD8", "func_800CD000", "func_800CCB84", "func_800CB93C", "func_800C84BC", "func_800C3EE4", "func_800C454C", "func_800C45F0", "func_800C4414", "func_800D04FC", "func_800D05F8", "func_800D0654", "func_800D06B0", "func_800D08F8", "func_800D0774", "func_800D0204", "func_800CFDF8", "func_800D00C8", "func_800CFDB8", "func_800C45A4", "func_800C94CC", "func_800C951C", "func_800C9574", "func_800CA040", "func_800C16A0", "func_800C1734", "func_800C51CC", "func_800C1840", "func_800C191C", "func_800C2244", "audio_dma", "audio_reader_dma", "math_scene_candidates", "renderer_pool_candidates", "renderer_registry_candidates", "renderer_clip_add", "renderer_clip_test", "renderer_transform", "renderer_partition", "renderer_magic_guard", "event_bank_loader", "event_bank_dispatch", "event_bank_worker", "event_bank_cleanup", "event_bank_init", "event_bank_create", "event_bank_instance", "event_bank_be270", "event_bank_bed5c", "event_bank_resource_predicate", "event_bank_animation_scale", "event_bank_channel_update", "event_float_range", "event_bank_descriptor_apply", "event_renderer_scale", "event_renderer_channel", "event_renderer_vector", "event_renderer_metadata", "func_800C5480", "func_800C5504", "func_800C5AEC", "func_800C5BB0", "func_800C5EA0", "func_800C52F8", "func_800C4FBC", "func_800C4E58", "func_800C5108", "func_800C4B64", "func_800C4790", "func_800CCA64", "func_800CCE48", "func_800C4D5C"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name in ("beach_state", "audio_stream_helpers", "audio_context_restore", "audio_handle_refcount", "small_list_insert", "sram_status", "audio_hw_mmio", "player", "player_wrapper", "ppc_disable_speculation", "math_float_sign_copy", "resource_reader", "renderer_shadow_wrapper", "renderer_thunks", "hud_render", "tokenizer", "resource_cache_lookup", "resource_list_predicate", "card_control_block_setup", "engine_heap_wrapper", "frontend_state_setup", "record_string", "time_countdown", "time_frame_counter", "round_record_copy", "round_transition", "round_transition_wrapper", "object_queue_advance", "object_list_cleanup", "object_list_search", "object_list_initialize", "scene_setup_dispatch", "scene_condition_transition", "round_transition_render", "round_transition_status", "round_transition_finalize", "game_global_initialize", "scene_object_initialize", "func_80028274", "psmtx_identity", "ui_fixed_parameter_wrappers", "buffer_dispatch_wrappers", "func_80028768", "func_8007D298", "func_80082E00", "func_800B4D64", "func_80082B58", "func_800B9E08", "func_800800F0", "func_80082EA0", "func_80082E44", "func_80080620", "memset", "strcpy", "strcat", "func_80082C90", "memcpy", "func_80082EEC", "func_80082908", "strcmp", "func_80082BC4", "func_800871F4", "func_80086BF0", "func_80086A68", "func_80086B28", "main_guard", "os_ps_init", "cache_range_helpers", "cvt_fp2unsigned", "os_register_version"):
            elf = ROOT / data.get("elf_path", "")
            if not elf.is_file() or hashlib.sha256(elf.read_bytes()).hexdigest() != data.get("elf_sha256"):
                return
        if suite_name == "short_asm_helpers":
            wrapper_elf = ROOT / data.get("wrapper_elf_path", "")
            if not wrapper_elf.is_file() or hashlib.sha256(wrapper_elf.read_bytes()).hexdigest() != data.get("wrapper_elf_sha256"):
                return
        if suite_name == "four_byte_routines":
            elf_hashes = data.get("elf_sha256_by_path", {})
            if not elf_hashes or any(
                    not (ROOT / path).is_file() or
                    hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest
                    for path, digest in elf_hashes.items()):
                return
        calls_dict = data.get("calls_compared") or data.get("per_function") or {}
        for fn, calls in calls_dict.items():
            if not isinstance(calls, int) or calls <= 0:
                continue
            entry = {
                "name": fn,
                "suite": suite_name,
                "calls": calls,
                "report": json_path,
            }
            if suite_name == "kitchen_process_full_candidate":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "kitchen_render":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "kitchen_reset_textures":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_geometry_lookup":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_flush_transfer_queue":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_renderer_cursor_advance":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_renderer_cursor_chain_composed":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_renderer_cursor_parser":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_renderer_parser_composed":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "psr_renderer_record_decode":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name in ("bootstrap_technical_data", "bootstrap_events", "app_heap_reset"):
                entry["dependencies"] = list(data.get("dependency_doubles", {}).keys())
            elif suite_name == "beach_state":
                entry["dependencies"] = ["func_80068674", "func_80068A18", "func_80068CF4", "camera/audio/random/character helpers"]
            elif suite_name == "beach_renderer":
                entry["dependencies"] = list(data.get("captured_dependencies", []))
            elif suite_name in ("frontend_misc_init", "frontend_misc_cleanup"):
                entry["dependencies"] = list(data.get("dependencies_by_function", {}).get(
                    fn, data.get("dependencies", [])))
            elif suite_name == "frontend_bootstrap_wrapper":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "audio_screen_call_wrapper":
                entry["dependencies"] = ["func_800AA2E4"]
            elif suite_name == "audio_dma":
                entry["dependencies"] = list(data.get("dependencies_by_function", {}).get(fn, []))
            elif suite_name == "audio_reader_dma":
                entry["dependencies"] = list(data.get("dependencies_by_function", {}).get(fn, []))
            elif suite_name == "func_800C9574":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name in ("func_800C5AEC", "func_800C5BB0", "func_800C5EA0", "func_800C5504"):
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C52F8":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C4FBC":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C454C":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C45F0":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C4414":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800D04FC":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800D05F8":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800D0654":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800D06B0":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name in ("func_800D08F8", "func_800D0774", "func_800D0204", "func_800CFDF8", "func_800D00C8", "func_800CFDB8"):
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C3EE4":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C4E58":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C5108":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C4B64":
                entry["dependencies"] = list(data.get("dependencies", []))
            elif suite_name == "func_800C4790":
                entry["dependencies"] = list(data.get("dependencies_by_function", {}).get(fn, data.get("dependencies", [])))
            elif suite_name == "psr_retrace_drain":
                entry["dependencies"] = ["VIWaitForRetrace", "GXDrawDone"]
            elif suite_name == "technical_data_parser":
                entry["dependencies"] = [dependency["name"] for dependency in data.get("dependencies", [])]
            verified_by_name[fn] = entry
            if fn in VERIFIED_FUNCTION_ADDRESSES:
                addr = VERIFIED_FUNCTION_ADDRESSES[fn]
                entry["address"] = addr
                verified_by_addr[addr] = entry
            elif suite_name == "event_bank_channel_update":
                addr = data.get("per_function_addresses", {}).get(fn)
                if not isinstance(addr, int):
                    raise ValueError(f"{suite_name} verification has no DOL address for {fn}")
                entry["address"] = addr
                verified_by_addr[addr] = entry
            elif suite_name == "kitchen_process_full_candidate":
                addr = data.get("address")
                if not isinstance(addr, int) or addr != 0x8006ED28:
                    raise ValueError(f"{suite_name} verification has an invalid DOL address for {fn}")
                entry["address"] = addr
                verified_by_addr[addr] = entry
            elif suite_name in ("kitchen_render", "beach_event_curve", "beach_event_helper", "scene_value_setters", "func_800C6FF0_group", "four_byte_routines", "field_accessors", "short_asm_helpers", "controller_wrapper", "frontend_init_wrapper", "frontend_misc_init", "frontend_misc_cleanup", "audio_stream_helpers", "audio_context_restore", "audio_handle_refcount", "small_list_insert", "sram_status", "audio_hw_mmio", "player", "player_wrapper", "ppc_disable_speculation", "math_float_sign_copy", "resource_io_wrappers", "bootstrap_technical_data", "bootstrap_events", "app_heap_reset", "resource_reader", "renderer_shadow_wrapper", "renderer_thunks", "tokenizer", "resource_cache_lookup", "resource_list_predicate", "card_control_block_setup", "engine_heap_wrapper", "frontend_state_setup", "record_string", "time_countdown", "time_frame_counter", "round_record_copy", "round_transition", "round_transition_wrapper", "object_queue_advance", "object_list_cleanup", "object_list_search", "object_list_initialize", "scene_setup_dispatch", "scene_condition_transition", "round_transition_render", "round_transition_status", "round_transition_finalize", "game_global_initialize", "scene_object_initialize", "func_80028274", "psmtx_identity", "ui_fixed_parameter_wrappers", "buffer_dispatch_wrappers", "func_80028768", "func_8007D298", "func_80082E00", "func_800B4D64", "func_80082B58", "func_800B9E08", "func_800800F0", "func_80082EA0", "func_80082E44", "func_80080620", "memset", "strcpy", "strcat", "func_80082C90", "memcpy", "func_80082EEC", "func_80082908", "strcmp", "func_80082BC4", "func_800871F4", "func_80086BF0", "func_80086A68", "func_80086B28", "main_guard", "os_ps_init", "cache_range_helpers", "cvt_fp2unsigned", "os_register_version", "func_800C3EE4", "func_800C454C", "func_800C5480", "func_800C5504", "func_800C5AEC", "func_800C5BB0", "func_800C5EA0", "func_800C52F8", "func_800C4FBC", "func_800C4E58", "func_800C5108", "func_800C4B64", "func_800C4790", "func_800CCA64", "func_800CCE48", "func_800C4D5C"):
                addr = data.get("per_function_addresses", {}).get(fn)
                if not isinstance(addr, int):
                    raise ValueError(f"{suite_name} verification has no DOL address for {fn}")
                entry["address"] = addr
                verified_by_addr[addr] = entry

    ingest("build/research/whole-routine-func-800bfacc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bfc30-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bfa78-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bfc80-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b3fcc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cda08-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf46c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cca-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c95-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c16dc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c27ac-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cd99c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bbfe0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c5a8c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf340-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800826d0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8007fbfc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a3ad8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b28f4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ae1cc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b5b04-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ad25c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf39c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c21d4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c29dc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8007fc4c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80080824-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008e980-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b23f8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b2384-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b2570-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bb914-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008eb28-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b3f54-verification.json", "whole_routine")
    ingest("build/research/whole-routine-initcallback-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf7dc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b4048-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800898c4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80080d8c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf25c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800abfd0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008bcb0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-fun-80088fc0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c9f28-verification.json", "whole_routine")
    ingest("build/research/whole-routine-inquirycallback-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf854-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf8cc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c124c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf1dc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800abe58-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800acf24-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b9f74-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf2b8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80080064-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009f67c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c91d4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c5264-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cbdb4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c198c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800808d8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8007f67c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800befe8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf114-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b6568-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c1894-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c233c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008014c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b1b50-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c59c0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c1c6c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800d1450-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a0f84-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cceec-verification.json", "whole_routine")
    ingest("build/research/whole-routine-l2globalinvalidate-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c9350-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008dfb0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bbdec-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800801d8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bf074-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008027c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008971c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c1bcc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b8248-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c44a8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800abed8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80082334-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c53bc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-dummylen-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80080e08-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a2598-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b9bd0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009fcc0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8001fb50-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c1b00-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ba3ac-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80091c70-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c93ec-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c9264-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c1a10-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8001fc80-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800897c8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8008e9f0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c2de8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800916a8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a114c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c2cd4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800cd878-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bb360-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009e8c0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8001fd74-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800adeb0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80021850-verification.json", "whole_routine")
    ingest("build/research/whole-routine-chr-returnframe-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800823fc-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ae944-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bc040-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800bfb0c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a1018-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8002103c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b635c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800810e4-verification.json", "whole_routine")

    ingest("build/research/whole-routine-func-80084a40-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80083450-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c835c-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c2ee8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800a05f0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800b55a4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800c11a4-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009e2c0-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009ea74-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-8009e9d8-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ad0ec-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-80088140-verification.json", "whole_routine")
    ingest("build/research/whole-routine-func-800ad198-verification.json", "whole_routine")
    ingest("build/research/frontend-bootstrap-wrapper-verification.json", "frontend_bootstrap_wrapper")
    ingest("build/research/audio-screen-call-wrapper-verification.json", "audio_screen_call_wrapper")
    ingest("build/research/func-80069778-verification.json", "func_80069778")
    ingest("build/research/func-800cc820-verification.json", "func_800CC820")
    ingest("build/research/func-800c43d4-verification.json", "func_800C43D4")
    ingest("build/research/func-800c9bd8-verification.json", "func_800C9BD8")
    ingest("build/research/func-800cd000-verification.json", "func_800CD000")
    ingest("build/research/func-800ccb84-verification.json", "func_800CCB84")
    ingest("build/research/func-800cb93c-verification.json", "func_800CB93C")
    ingest("build/research/func-800c84bc-verification.json", "func_800C84BC")
    ingest("build/research/func-800c45a4-verification.json", "func_800C45A4")
    ingest("build/research/func-800C454C-verification.json", "func_800C454C")
    ingest("build/research/func-800C45F0-verification.json", "func_800C45F0")
    ingest("build/research/func-800C4414-verification.json", "func_800C4414")
    ingest("build/research/func-800D04FC-verification.json", "func_800D04FC")
    ingest("build/research/func-800D05F8-verification.json", "func_800D05F8")
    ingest("build/research/func-800D0654-verification.json", "func_800D0654")
    ingest("build/research/func-800D06B0-verification.json", "func_800D06B0")
    ingest("build/research/func-800D08F8-verification.json", "func_800D08F8")
    ingest("build/research/func-800D0774-verification.json", "func_800D0774")
    ingest("build/research/func-800D0204-verification.json", "func_800D0204")
    ingest("build/research/func-800CFDF8-verification.json", "func_800CFDF8")
    ingest("build/research/func-800D00C8-verification.json", "func_800D00C8")
    ingest("build/research/func-800CFDB8-verification.json", "func_800CFDB8")
    ingest("build/research/kitchen-render-verification.json", "kitchen_render")
    ingest("build/research/kitchen-process-full-candidate-verification.json", "kitchen_process_full_candidate")
    ingest("build/research/func-800c94cc-verification.json", "func_800C94CC")
    ingest("build/research/func-800c951c-verification.json", "func_800C951C")
    ingest("build/research/func-800c9574-verification.json", "func_800C9574")
    ingest("build/research/func-800ca040-verification.json", "func_800CA040")
    ingest("build/research/func-800c16a0-verification.json", "func_800C16A0")
    ingest("build/research/func-800c1734-verification.json", "func_800C1734")
    ingest("build/research/func-800c51cc-verification.json", "func_800C51CC")
    ingest("build/research/func-800c1840-verification.json", "func_800C1840")
    ingest("build/research/func-800c191c-verification.json", "func_800C191C")
    ingest("build/research/audio-block-scan-verification.json", "func_800C2244")
    ingest("build/research/audio-dma-verification.json", "audio_dma")
    ingest("build/research/audio-reader-dma-verification.json", "audio_reader_dma")
    ingest("build/research/collision-verification.json", "collision")
    ingest("build/research/beach-event-curve-verification.json", "beach_event_curve")
    ingest("build/research/beach-token-installer-verification.json", "beach_token_installer")
    ingest("build/research/beach-event-helper-verification.json", "beach_event_helper")
    ingest("build/research/beach-state-verification.json", "beach_state")
    ingest("build/research/beach-renderer-verification.json", "beach_renderer")
    ingest("build/research/audio-stream-helpers-verification.json", "audio_stream_helpers")
    ingest("build/research/audio-context-spr-restore-verification.json", "audio_context_restore")
    ingest("build/research/events-verification.json", "events")
    ingest("build/research/rng-verification.json", "rng")
    ingest("build/research/asset-path-verification.json", "asset_paths")
    ingest("build/research/file-server-verification.json", "file_server_stubs")
    ingest("build/research/vector-helper-wrappers-verification.json", "vector_helper_wrappers")
    ingest("build/research/psr-retrace-drain-verification.json", "psr_retrace_drain")
    ingest("build/research/technical-data-parser-verification.json", "technical_data_parser")
    ingest("build/research/resource-io-wrappers-verification.json", "resource_io_wrappers")
    ingest("build/research/bootstrap-technical-data-verification.json", "bootstrap_technical_data")
    ingest("build/research/app-handle-events-verification.json", "bootstrap_events")
    ingest("build/research/app-reset-heap-verification.json", "app_heap_reset")
    ingest("build/research/psr-bad-reader-verification.json", "resource_reader")
    ingest("build/research/renderer-shadow-wrapper-verification.json", "renderer_shadow_wrapper")
    ingest("build/research/renderer-thunks-verification.json", "renderer_thunks")
    ingest("build/research/four-byte-routines-verification.json", "four_byte_routines")
    ingest("build/research/field-accessors-verification.json", "field_accessors")
    ingest("build/research/short-asm-helpers-verification.json", "short_asm_helpers")
    ingest("build/research/tokenizer-verification.json", "tokenizer")
    ingest("build/research/resource-cache-lookup-verification.json", "resource_cache_lookup")
    ingest("build/research/resource-list-predicate-verification.json", "resource_list_predicate")
    ingest("build/research/card-control-block-setup-verification.json", "card_control_block_setup")
    ingest("build/research/engine-heap-wrapper-verification.json", "engine_heap_wrapper")
    ingest("build/research/frontend-state-setup-verification.json", "frontend_state_setup")
    ingest("build/research/record-string-verification.json", "record_string")
    ingest("build/research/time-countdown-verification.json", "time_countdown")
    ingest("build/research/time-frame-counter-verification.json", "time_frame_counter")
    ingest("build/research/round-record-copy-verification.json", "round_record_copy")
    ingest("build/research/round-transition-verification.json", "round_transition")
    ingest("build/research/round-transition-wrapper-verification.json", "round_transition_wrapper")
    ingest("build/research/object-queue-advance-verification.json", "object_queue_advance")
    ingest("build/research/object-list-cleanup-verification.json", "object_list_cleanup")
    ingest("build/research/filter-invalid-inputs-full-verification.json", "filter_invalid_inputs_full")
    ingest("build/research/object-list-search-verification.json", "object_list_search")
    ingest("build/research/object-list-initialize-verification.json", "object_list_initialize")
    ingest("build/research/scene-setup-dispatch-verification.json", "scene_setup_dispatch")
    ingest("build/research/scene-condition-transition-verification.json", "scene_condition_transition")
    ingest("build/research/round-transition-render-verification.json", "round_transition_render")
    ingest("build/research/round-transition-status-verification.json", "round_transition_status")
    ingest("build/research/round-transition-finalize-verification.json", "round_transition_finalize")
    ingest("build/research/game-global-initialize-verification.json", "game_global_initialize")
    ingest("build/research/scene-object-initialize-verification.json", "scene_object_initialize")
    ingest("build/research/func-80028274-verification.json", "func_80028274")
    ingest("build/research/psmtx-identity-verification.json", "psmtx_identity")
    ingest("build/research/ui-fixed-parameter-wrappers-verification.json", "ui_fixed_parameter_wrappers")
    ingest("build/research/buffer-dispatch-wrappers-verification.json", "buffer_dispatch_wrappers")
    ingest("build/research/func-80028768-verification.json", "func_80028768")
    ingest("build/research/func-8007D298-verification.json", "func_8007D298")
    ingest("build/research/func-80082E00-verification.json", "func_80082E00")
    ingest("build/research/func-800B4D64-verification.json", "func_800B4D64")
    ingest("build/research/func-80082B58-verification.json", "func_80082B58")
    ingest("build/research/func-800B9E08-verification.json", "func_800B9E08")
    ingest("build/research/func-800800F0-verification.json", "func_800800F0")
    ingest("build/research/func-80082EA0-verification.json", "func_80082EA0")
    ingest("build/research/func-80082E44-verification.json", "func_80082E44")
    ingest("build/research/func-80080620-verification.json", "func_80080620")
    ingest("build/research/memset-verification.json", "memset")
    ingest("build/research/strcpy-verification.json", "strcpy")
    ingest("build/research/strcat-verification.json", "strcat")
    ingest("build/research/func-80082C90-verification.json", "func_80082C90")
    ingest("build/research/memcpy-verification.json", "memcpy")
    ingest("build/research/func-80082EEC-verification.json", "func_80082EEC")
    ingest("build/research/func-80082908-verification.json", "func_80082908")
    ingest("build/research/strcmp-verification.json", "strcmp")
    ingest("build/research/func-80082BC4-verification.json", "func_80082BC4")
    ingest("build/research/func-800871F4-verification.json", "func_800871F4")
    ingest("build/research/func-80086BF0-verification.json", "func_80086BF0")
    ingest("build/research/func-80086A68-verification.json", "func_80086A68")
    ingest("build/research/func-80086B28-verification.json", "func_80086B28")
    ingest("build/research/main-guard-verification.json", "main_guard")
    ingest("build/research/os-ps-init-verification.json", "os_ps_init")
    ingest("build/research/cache-range-verification.json", "cache_range_helpers")
    ingest("build/research/cvt-fp2unsigned-verification.json", "cvt_fp2unsigned")
    ingest("build/research/os-register-version-verification.json", "os_register_version")
    ingest("build/research/func-800C7790-verification.json", "func_800C7790")
    ingest("build/research/func-800C7214-verification.json", "func_800C7214")
    ingest("build/research/func-800C5354-verification.json", "func_800C5354")
    ingest("build/research/func-800C2310-verification.json", "func_800C2310")
    ingest("build/research/func-800BE468-verification.json", "func_800BE468")
    ingest("build/research/func-800ACD74-verification.json", "func_800ACD74")
    ingest("build/research/func-800ACD40-verification.json", "func_800ACD40")
    ingest("build/research/func-800ACDA4-verification.json", "func_800ACDA4")
    ingest("build/research/func-800BF4C4-verification.json", "func_800BF4C4")
    ingest("build/research/func-800C4CBC-verification.json", "func_800C4CBC")
    ingest("build/research/func-800C87D8-verification.json", "func_800C87D8")
    ingest("build/research/func-800CA08C-verification.json", "func_800CA08C")
    ingest("build/research/func-800C9BA4-verification.json", "func_800C9BA4")
    ingest("build/research/engine-handle-dispatch-verification.json", "engine_handle_dispatch")
    ingest("build/research/func-800C5384-verification.json", "func_800C5384")
    ingest("build/research/func-800C4F84-verification.json", "func_800C4F84")
    ingest("build/research/func-800C4C84-verification.json", "func_800C4C84")
    ingest("build/research/func-800C4470-verification.json", "func_800C4470")
    ingest("build/research/func-800C4CF0-verification.json", "func_800C4CF0")
    ingest("build/research/func-800C7110-verification.json", "func_800C7110")
    ingest("build/research/func-800C603C-verification.json", "func_800C603C")
    ingest("build/research/func-800C60C0-verification.json", "func_800C60C0")
    ingest("build/research/func-800C6274-verification.json", "func_800C6274")
    ingest("build/research/func-800C6C00-verification.json", "func_800C6C00")
    ingest("build/research/func-800C6C5C-verification.json", "func_800C6C5C")
    ingest("build/research/func-800C6CC0-verification.json", "func_800C6CC0")
    ingest("build/research/func-800C6D68-verification.json", "func_800C6D68")
    ingest("build/research/func-800C6E38-verification.json", "func_800C6E38")
    ingest("build/research/func-800C6FF0-verification.json", "func_800C6FF0_group")
    ingest("build/research/func-800CEB58-verification.json", "func_800CEB58")
    ingest("build/research/func-800CEB8C-verification.json", "scene_value_setters")
    ingest("build/research/func-800CDAD4-verification.json", "func_800CDAD4")
    ingest("build/research/func-800CDB90-verification.json", "func_800CDB90")
    ingest("build/research/func-8008EAF0-verification.json", "func_8008EAF0")
    ingest("build/research/func-8008F620-verification.json", "func_8008F620")
    ingest("build/research/func-8008F668-verification.json", "func_8008F668")
    ingest("build/research/EXIProbe-verification.json", "EXIProbe")
    ingest("build/research/func-8008F8D8-verification.json", "func_8008F8D8")
    ingest("build/research/func-8008FA98-verification.json", "func_8008FA98")
    ingest("build/research/func-8008F98C-verification.json", "func_8008F98C")
    ingest("build/research/EXISelect-verification.json", "EXISelect")
    ingest("build/research/EXIDeselect-verification.json", "EXIDeselect")
    ingest("build/research/EXIUnlock-verification.json", "EXIUnlock")
    ingest("build/research/EXIInit-verification.json", "EXIInit")
    ingest("build/research/func-800904E4-verification.json", "func_800904E4")
    ingest("build/research/func-80090524-verification.json", "func_80090524")
    ingest("build/research/func-800908D4-verification.json", "func_800908D4")
    ingest("build/research/func-80090A60-verification.json", "func_80090A60")
    ingest("build/research/func-80090C1C-verification.json", "func_80090C1C")
    ingest("build/research/func-800C6EA4-verification.json", "func_800C6EA4")
    ingest("build/research/func-800C70D0-verification.json", "func_800C70D0")
    ingest("build/research/func-800C0DE8-verification.json", "func_800C0DE8")
    ingest("build/research/func-800C0DAC-verification.json", "func_800C0DAC")
    ingest("build/research/func-80060C4C-verification.json", "func_80060C4C")
    ingest("build/research/frontend-stream-wrappers-verification.json", "frontend_stream_wrappers")
    ingest("build/research/controller-wrapper-verification.json", "controller_wrapper")
    ingest("build/research/frontend-init-wrapper-verification.json", "frontend_init_wrapper")
    ingest("build/research/frontend-misc-init-verification.json", "frontend_misc_init")
    ingest("build/research/func-800C7750-verification.json", "func_800C7750")
    ingest("build/research/func-800C77BC-verification.json", "func_800C77BC")
    ingest("build/research/func-800C7818-verification.json", "func_800C7818")
    ingest("build/research/frontend-misc-cleanup-verification.json", "frontend_misc_cleanup")
    ingest("build/research/frontend-register-helpers-verification.json", "frontend_register_helpers")
    ingest("build/research/player-verification.json", "player")
    # Prefer the 720-case dedicated ResetTextures suite over the older broad
    # player report, which contains only two shallow calls for this routine.
    ingest("build/research/kitchen-reset-textures-verification.json", "kitchen_reset_textures")
    ingest("build/research/psr-geometry-lookup-verification.json", "psr_geometry_lookup")
    ingest("build/research/psr-flush-transfer-queue-verification.json", "psr_flush_transfer_queue")
    ingest("build/research/psr-renderer-cursor-advance-verification.json", "psr_renderer_cursor_advance")
    ingest("build/research/psr-renderer-cursor-chain-composed-verification.json", "psr_renderer_cursor_chain_composed")
    ingest("build/research/psr-renderer-cursor-parser-verification.json", "psr_renderer_cursor_parser")
    ingest("build/research/psr-renderer-cursor-parser-composed-verification.json", "psr_renderer_parser_composed")
    ingest("build/research/psr-renderer-record-decode-verification.json", "psr_renderer_record_decode")
    ingest("build/research/math-scene-candidates-verification.json", "math_scene_candidates")
    ingest("build/research/renderer-pool-candidates-verification.json", "renderer_pool_candidates")
    ingest("build/research/renderer-registry-candidates-verification.json", "renderer_registry_candidates")
    ingest("build/research/renderer-clip-add-verification.json", "renderer_clip_add")
    ingest("build/research/renderer-clip-test-verification.json", "renderer_clip_test")
    ingest("build/research/renderer-transform-verification.json", "renderer_transform")
    ingest("build/research/renderer-partition-verification.json", "renderer_partition")
    ingest("build/research/renderer-magic-guard-verification.json", "renderer_magic_guard")
    ingest("build/research/event-bank-loader-verification.json", "event_bank_loader")
    ingest("build/research/event-bank-dispatch-verification.json", "event_bank_dispatch")
    ingest("build/research/event-bank-worker-verification.json", "event_bank_worker")
    ingest("build/research/event-bank-cleanup-verification.json", "event_bank_cleanup")
    ingest("build/research/event-bank-init-verification.json", "event_bank_init")
    ingest("build/research/event-bank-create-verification.json", "event_bank_create")
    ingest("build/research/event-bank-instance-verification.json", "event_bank_instance")
    ingest("build/research/event-bank-be270-verification.json", "event_bank_be270")
    ingest("build/research/event-bank-bed5c-verification.json", "event_bank_bed5c")
    ingest("build/research/event-bank-resource-predicate-verification.json", "event_bank_resource_predicate")
    ingest("build/research/event-bank-animation-scale-verification.json", "event_bank_animation_scale")
    ingest("build/research/event-bank-channel-update-verification.json", "event_bank_channel_update")
    ingest("build/research/event-float-range-verification.json", "event_float_range")
    ingest("build/research/event-bank-descriptor-apply-verification.json", "event_bank_descriptor_apply")
    ingest("build/research/event-renderer-scale-verification.json", "event_renderer_scale")
    ingest("build/research/event-renderer-channel-verification.json", "event_renderer_channel")
    ingest("build/research/event-renderer-vector-verification.json", "event_renderer_vector")
    ingest("build/research/event-renderer-metadata-verification.json", "event_renderer_metadata")
    ingest("build/research/func-800C5480-verification.json", "func_800C5480")
    ingest("build/research/func-800C5504-verification.json", "func_800C5504")
    ingest("build/research/func-800C5AEC-verification.json", "func_800C5AEC")
    ingest("build/research/func-800C5BB0-verification.json", "func_800C5BB0")
    ingest("build/research/func-800C5EA0-verification.json", "func_800C5EA0")
    ingest("build/research/func-800C52F8-verification.json", "func_800C52F8")
    ingest("build/research/func-800C4FBC-verification.json", "func_800C4FBC")
    ingest("build/research/func-800C3EE4-verification.json", "func_800C3EE4")

    ingest("build/research/func-800C4E58-verification.json", "func_800C4E58")
    ingest("build/research/func-800C5108-verification.json", "func_800C5108")
    ingest("build/research/func-800C4B64-verification.json", "func_800C4B64")
    ingest("build/research/func-800C4790-verification.json", "func_800C4790")
    ingest("build/research/player-wrapper-verification.json", "player_wrapper")
    ingest("build/research/ppc-disable-speculation-verification.json", "ppc_disable_speculation")
    ingest("build/research/math-float-sign-copy-verification.json", "math_float_sign_copy")
    ingest("build/research/audio-handle-refcount-verification.json", "audio_handle_refcount")
    ingest("build/research/small-list-insert-verification.json", "small_list_insert")
    ingest("build/research/sram-status-verification.json", "sram_status")
    ingest("build/research/audio-hw-mmio-verification.json", "audio_hw_mmio")
    from engine_evidence import ingest_engine_evidence
    ingest_engine_evidence(ROOT, verified_by_name, verified_by_addr)
    ingest("build/research/frontend-verification.json", "frontend_audio_osd")
    ingest("build/research/hud-render-verification.json", "hud_render")
    ingest_verified_b(verified_by_name, verified_by_addr)

    return verified_by_name, verified_by_addr


def ingest_verified_b(verified_by_name, verified_by_addr):
    """Differential results of research/verified_b/manifest.json (tools/run_manifest.py) and the byte-exact asm
    reassembly ledger. An address is credited only when every manifest entry for it passed against unchanged files."""
    results_path = ROOT / "build/research/verified_b_results.json"
    by_addr = {}
    if results_path.exists():
        for r in json.loads(results_path.read_text(encoding="utf-8")):
            if "addr" in r:
                by_addr.setdefault(int(r["addr"], 16), []).append(r)
    for addr, runs in by_addr.items():
        if addr in verified_by_addr:
            continue
        if any(r.get("status") != "passed" or not r.get("source_sha256") or any(
                not (ROOT / path).is_file() or hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != sha
                for path, sha in r["source_sha256"].items()) for r in runs):
            continue
        entry = {
            "name": runs[0]["sym"],
            "suite": "verified_b",
            "calls": sum(r.get("cases", 0) for r in runs),
            "report": "build/research/verified_b_results.json",
            "source": runs[0]["src"],
            "address": addr,
            "dependencies": [],
        }
        verified_by_name.setdefault(entry["name"], entry)
        verified_by_addr[addr] = entry
    ledger = ROOT / "research/verified_b/asm_ledger.txt"
    if ledger.exists():
        for line in ledger.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 3:
                continue
            addr = int(parts[0], 16)
            if addr in verified_by_addr:
                continue
            entry = {"name": parts[2], "suite": "asm_reassembly", "calls": 1, "report": "research/verified_b/asm_ledger.txt",
                     "address": addr, "dependencies": []}
            verified_by_name.setdefault(entry["name"], entry)
            verified_by_addr[addr] = entry

def parse_candidate_sources():
    candidates = {}
    candidate_files = [
        ("research/collision_candidates.cpp", "collision"),
        ("research/rng_candidates.cpp", "rng"),
        ("research/event_candidates.cpp", "events"),
        ("research/asset_path_candidates.cpp", "asset_paths"),
        ("research/player_candidates.cpp", "player"),
        ("research/whole_routine_candidates.cpp", "whole_routine"),
        ("research/math_scene_candidates.cpp", "math_scene_candidates"),
        ("research/renderer_pool_candidates.cpp", "renderer_pool_candidates"),
        ("research/renderer_registry_candidates.cpp", "renderer_registry_candidates"),
        ("research/renderer_clip_add_candidates.cpp", "renderer_clip_add"),
        ("research/renderer_clip_test_candidates.cpp", "renderer_clip_test"),
        ("research/renderer_transform_candidates.cpp", "renderer_transform"),
        ("research/renderer_partition_candidates.cpp", "renderer_partition"),
        ("research/renderer_magic_guard_candidates.cpp", "renderer_magic_guard"),
        ("research/event_bank_loader_candidates.cpp", "event_bank_loader"),
        ("research/engine_candidates.cpp", "engine"),
        ("research/psr_geometry_lookup_candidate.cpp", "math_scene_candidates"),
        ("research/psr_flush_transfer_queue_candidate.cpp", "math_scene_candidates"),
        ("research/psr_renderer_cursor_advance_candidate.cpp", "math_scene_candidates"),
        ("research/psr_renderer_cursor_parser_candidate.cpp", "math_scene_candidates"),
        ("research/psr_renderer_record_decode_candidate.cpp", "math_scene_candidates"),
        ("research/engine_io_candidates.cpp", "engine_io"),
        ("research/bootstrap_candidates.cpp", "bootstrap"),
        ("research/technical_data_parser_candidates.cpp", "bootstrap"),
        ("research/app_event_candidates.cpp", "bootstrap_events"),
        ("research/app_heap_candidates.cpp", "bootstrap"),
        ("research/frontend_candidates.cpp", "frontend_audio_osd"),
        ("research/environment_candidates.cpp", "environment"),
        ("research/environment_batch08_candidates.cpp", "environment"),
        ("research/beach_event_candidates.cpp", "beach_events"),
        ("research/func_80069778_candidates.cpp", "beach_events"),
        ("research/func_800CC820_candidates.cpp", "frontend_progression"),
        ("research/func_800C43D4_candidates.cpp", "frontend_progression"),
        ("research/func_800C9BD8_candidates.cpp", "frontend_progression"),
        ("research/func_800CD000_candidates.cpp", "frontend_progression"),
        ("research/func_800CCB84_candidates.cpp", "frontend_progression"),
        ("research/func_800CB93C_candidates.cpp", "frontend_progression"),
        ("research/func_800C84BC_candidates.cpp", "frontend_progression"),
        ("research/func_800C45A4_candidates.cpp", "frontend_progression"),
        ("research/func_800C454C_candidates.cpp", "frontend_progression"),
        ("research/func_800C45F0_candidates.cpp", "frontend_progression"),
        ("research/func_800C4414_candidates.cpp", "frontend_progression"),
        ("research/func_800D04FC_candidates.cpp", "frontend_progression"),
        ("research/func_800D05F8_candidates.cpp", "frontend_progression"),
        ("research/func_800D0654_candidates.cpp", "frontend_progression"),
        ("research/func_800D06B0_candidates.cpp", "frontend_progression"),
        ("research/func_800D08F8_candidates.cpp", "frontend_progression"),
        ("research/func_800D0774_candidates.cpp", "frontend_progression"),
        ("research/func_800D0204_candidates.cpp", "frontend_progression"),
        ("research/func_800CFDF8_candidates.cpp", "frontend_progression"),
        ("research/func_800D00C8_candidates.cpp", "frontend_progression"),
        ("research/func_800CFDB8_candidates.cpp", "frontend_progression"),
        ("research/func_800C4414_candidates.cpp", "frontend_progression"),
        ("research/func_800C94CC_candidates.cpp", "frontend_progression"),
        ("research/func_800C951C_candidates.cpp", "frontend_progression"),
        ("research/func_800C9574_candidates.cpp", "frontend_progression"),
        ("research/func_800CA040_candidates.cpp", "frontend_progression"),
        ("research/func_800C52F8_candidates.cpp", "frontend_progression"),
        ("research/func_800C4FBC_candidates.cpp", "frontend_progression"),
        ("research/func_800C4E58_candidates.cpp", "frontend_progression"),
        ("research/func_800C5108_candidates.cpp", "frontend_progression"),
        ("research/func_800C4B64_candidates.cpp", "frontend_progression"),
        ("research/func_800C4790_candidates.cpp", "frontend_progression"),
        ("research/func_800CCC90_candidates.cpp", "frontend_progression"),
        ("research/func_800CCA64_candidates.cpp", "frontend_progression"),
        ("research/func_800CCE48_candidates.cpp", "frontend_progression"),
        ("research/func_800C4D5C_candidates.cpp", "frontend_progression"),
        ("research/func_800C3EE4_candidates.cpp", "frontend_progression"),
        ("research/func_800C454C_candidates.cpp", "frontend_progression"),
        ("research/func_800C45F0_candidates.cpp", "frontend_progression"),
        ("research/func_800C16A0_candidates.cpp", "frontend_progression"),
        ("research/func_800C1734_candidates.cpp", "audio_presentation"),
        ("research/func_800C51CC_candidates.cpp", "audio_presentation"),
        ("research/audio_block_scan_candidates.cpp", "audio_presentation"),
        ("research/audio_dma_candidates.cpp", "audio_presentation"),
        ("research/audio_reader_dma_candidates.cpp", "audio_presentation"),
        ("research/audio_hw_candidates.cpp", "audio"),
        ("research/audio_stream_helpers_candidates.cpp", "audio_stream_helpers"),
        ("research/kitchen_render_candidate.cpp", "kitchen_render"),
        ("research/kitchen_process_full_candidate.cpp", "kitchen_process_full_candidate"),
        ("research/audio_wrapper_candidates.cpp", "audio"),
        ("research/si_wrapper_candidates.cpp", "controller_io"),
        ("research/frontend_init_wrapper_candidates.cpp", "frontend_wrappers"),
        ("research/frontend_misc_candidates.cpp", "frontend_misc_init"),
        ("research/frontend_register_helpers.cpp", "frontend_register_helpers"),
        ("research/psmtx_identity.cpp", "psmtx_identity"),
        ("research/ui_fixed_parameter_wrappers.cpp", "ui_fixed_parameter_wrappers"),
        ("research/buffer_dispatch_wrappers.cpp", "buffer_dispatch_wrappers"),
        ("research/func_80028768_candidates.cpp", "func_80028768"),
        ("research/func_8007D298_candidates.cpp", "func_8007D298"),
        ("research/func_80082E00_candidates.cpp", "func_80082E00"),
        ("research/func_800B4D64_candidates.cpp", "func_800B4D64"),
        ("research/func_80082B58_candidates.cpp", "func_80082B58"),
        ("research/func_800B9E08_candidates.cpp", "func_800B9E08"),
        ("research/func_800800F0_candidates.cpp", "func_800800F0"),
        ("research/func_80082EA0_candidates.cpp", "func_80082EA0"),
        ("research/func_80082E44_candidates.cpp", "func_80082E44"),
        ("research/func_80080620_candidates.cpp", "func_80080620"),
        ("research/memset_candidates.cpp", "memset"),
        ("research/strcpy_candidates.cpp", "strcpy"),
        ("research/strcat_candidates.cpp", "strcat"),
        ("research/func_80082C90_candidates.cpp", "func_80082C90"),
        ("research/memcpy_candidates.cpp", "memcpy"),
        ("research/func_80082EEC_candidates.cpp", "func_80082EEC"),
        ("research/func_80082908_candidates.cpp", "func_80082908"),
        ("research/strcmp_candidates.cpp", "strcmp"),
        ("research/func_80082BC4_candidates.cpp", "func_80082BC4"),
        ("research/func_800871F4_candidates.cpp", "func_800871F4"),
        ("research/func_80086BF0_candidates.cpp", "func_80086BF0"),
        ("research/func_80086A68_candidates.cpp", "func_80086A68"),
        ("research/func_80086B28_candidates.cpp", "func_80086B28"),
        ("research/main_guard_candidates.cpp", "main_guard"),
        ("research/os_ps_init_candidates.cpp", "os_ps_init"),
        ("research/cache_range_candidates.cpp", "cache_range_helpers"),
        ("research/cvt_fp2unsigned_candidates.cpp", "cvt_fp2unsigned"),
        ("research/math_float_bits_candidates.cpp", "math"),
        ("research/os_register_candidates.cpp", "os_registers"),
        ("research/unverified_candidates.cpp", "unverified_candidates"),
    ]
    for rel_path, tag in candidate_files:
        p = ROOT / rel_path
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        # Extract function definitions
        # e.g. void func(...) or f32 MATHS_...
        # Look for symbol names
        for m in re.finditer(r"(?m)^(?:extern[ \t]+\"C\"[ \t]+)?(?:__attribute__\(\(naked\)\)[ \t]+)?(?:[\w\*\&]+[ \t]+)+[\*\& \t]*(\w+)[ \t]*\([^;\{]*\)[ \t]*\{", text):
            sym = m.group(1)
            candidates[sym] = rel_path
        if tag == "audio_stream_helpers":
            for sym in ("func_8007D120", "func_8007D198", "func_8007D1A8",
                        "func_8007DE68", "func_8007DE8C"):
                if sym in text:
                    candidates[sym] = rel_path
    return candidates

def parse_src_status():
    src_files = sorted(glob.glob(str(ROOT / "src/**/*.cpp"), recursive=True) + glob.glob(str(ROOT / "src/**/*.c"), recursive=True))
    src_info = {}
    for p in src_files:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        text = open(p, "r", encoding="utf-8", errors="ignore").read()
        lines = text.splitlines()
        has_asm = bool(re.search(r"\b(?:__asm__|asm|__asm)\b", text))
        has_if0 = "#if 0" in text

        # Parse function signatures
        fns = []
        for line in lines:
            m = re.match(r"^(?:extern\s+\"C\"\s+)?(?:[\w\*\&]+\s+)+(\w+)\s*\([^;\{]*\)", line.strip())
            if m and not line.strip().startswith("//") and not line.strip().startswith("#"):
                fns.append(m.group(1))

        src_info[rel] = {
            "lines": len(lines),
            "has_asm_blocks": has_asm,
            "has_if0_blocks": has_if0,
            "functions": fns,
        }
    return src_info

def source_address_map(candidates):
    """Resolve aliases independently of whether their latest tests passed."""
    addresses = dict(VERIFIED_FUNCTION_ADDRESSES)
    for verifier in ("verify_player.py", "verify_frontend_decomp.py", "verify_collision.py",
                     "verify_events.py", "verify_rng.py", "verify_asset_paths.py"):
        tree = ast.parse((ROOT / "tools" / verifier).read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "FUNCTIONS" for t in node.targets):
                try:
                    entries = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    continue
                addresses.update({name: value[0] for name, value in entries.items()})
    for registry in (ROOT / "research").glob("engine_batch_*.json"):
        addresses.update({row["name"]: row["address"] for row in json.loads(registry.read_text())})
    for linker in (ROOT / "research").glob("*.ld"):
        for name, value in re.findall(r"(\w+)\s*=\s*(0x[0-9a-fA-F]+)\s*;", linker.read_text()):
            if name in candidates:
                addresses.setdefault(name, int(value, 16))
    for name in candidates:
        m = re.fullmatch(r"(?:func|lbl|stub)_([0-9a-fA-F]{8})", name)
        if m:
            addresses[name] = int(m[1], 16)
    return addresses


def build_inventory():
    dol = Dol(ROOT / "baserom.dol")
    asm_functions = parse_asm_functions()
    verified_by_name, verified_by_addr = parse_verified_reports()
    candidates = parse_candidate_sources()

    # Track whether each candidate source was actually compiled into the most
    # recent relocatable original-source bundle. A passing verifier alone does
    # not establish build integration, and a stale manifest cannot establish it.
    original_build_path = ROOT / "build/original-build/original_build_manifest.json"
    original_build = {}
    if original_build_path.is_file():
        try:
            original_build = json.loads(original_build_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            original_build = {}
    build_sources = {path.replace("\\", "/"): digest
                     for path, digest in original_build.get("source_sha256", {}).items()}
    build_manifest_current = original_build.get("status") == "success" and bool(build_sources)
    if build_manifest_current:
        for source_path, recorded_hash in build_sources.items():
            disk_path = ROOT / source_path
            if (not disk_path.is_file() or
                    hashlib.sha256(disk_path.read_bytes()).hexdigest() != recorded_hash):
                build_manifest_current = False
                break

    def build_integration(candidate_location):
        if not candidate_location:
            return "no_candidate_source"
        if not build_manifest_current:
            return "build_manifest_missing_or_stale"
        source_path = candidate_location.replace("\\", "/")
        digest = build_sources.get(source_path)
        if digest and hashlib.sha256((ROOT / source_path).read_bytes()).hexdigest() == digest:
            return "compiled_into_relocatable_original_source_bundle"
        return "research_candidate_not_in_latest_bundle"

    source_addresses = source_address_map(candidates)
    candidates_by_address = {source_addresses[name]: location for name, location in candidates.items()
                             if name in source_addresses}
    # Some assembly groups lack .global at subsequently recovered entry points.
    # Split those spans so an inner recovered function is not hidden or counted twice.
    entries = {addr: name for name, addr in source_addresses.items() if name in candidates}
    entries.update({addr: row["name"] for addr, row in verified_by_addr.items()})
    split_functions = []
    for fn in asm_functions:
        boundaries = {fn["start"]: fn["name"]}
        own_size = NON_GLOBAL_FUNCTION_SIZES.get(fn["name"])
        if own_size and fn["start"] + own_size < fn["end"]:
            boundaries[fn["start"] + own_size] = f"asm_region_{fn['start'] + own_size:08X}"
        for addr, name in entries.items():
            if fn["start"] < addr < fn["end"]:
                boundaries[addr] = name
                size = NON_GLOBAL_FUNCTION_SIZES.get(name)
                if size and addr + size < fn["end"]:
                    boundaries.setdefault(addr + size, f"asm_region_{addr + size:08X}")
        starts = sorted(boundaries)
        for i, start in enumerate(starts):
            end = starts[i + 1] if i + 1 < len(starts) else fn["end"]
            split_functions.append(dict(fn, start=start, end=end, size=end-start,
                name=boundaries[start]))
    asm_functions = split_functions
    src_info = parse_src_status()

    # Build known address map for functions in src/ gaps
    src_known_functions = [
        # Events
        ("__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x800034a0, 0x40),
        ("ResetClockAndQueues__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x800034e0, 0x28),
        ("ResetAll__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x80003508, 0x34),
        ("ResetEventHandlers__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x8000353c, 0x28),
        ("ClearDelayedQueue__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x80003564, 0x28),
        ("AttachEventHandler__13CEventManagerUiPFUiUiUi_v", "src/Dundee/Misc/DUN_Events.cpp", 0x8000358c, 0x78),
        ("PostEvent__13CEventManagerUiUiUi", "src/Dundee/Misc/DUN_Events.cpp", 0x80003604, 0x90),
        ("AddDelayedEventToQueue__13CEventManagerUiUiUiUi", "src/Dundee/Misc/DUN_Events.cpp", 0x80003694, 0x54),
        ("PostEventFrameDelayed__13CEventManagerUiUiUiUi", "src/Dundee/Misc/DUN_Events.cpp", 0x800036e8, 0x34),
        ("InformNewGameFrame__13CEventManager", "src/Dundee/Misc/DUN_Events.cpp", 0x8000371c, 0xa4),
        # Vector Math (all 19 functions)
        ("MATHS_VectorMagnitude__FP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800037c0, 0x38),
        ("MATHS_VectorNormalise__FP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800037f8, 0x60),
        ("func_80003858", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003858, 0x68),
        ("MATHS_VectorCrossProduct__FP5Vec3FN20", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800038c0, 0x58),
        ("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003918, 0xf4),
        ("MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003a0c, 0xe0),
        ("MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003aec, 0x134),
        ("MATHS_SetMatrixToFace2FromX__FP10PSR_MATRIXP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003c20, 0x134),
        ("MATHS_SetMatrixToFace2FromY__FP10PSR_MATRIXP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003d54, 0x134),
        ("MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003e88, 0x78),
        ("MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80003f00, 0x2c4),
        ("MATHS_NormaliseMatrix__FP10PSR_MATRIX", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800041c4, 0xd0),
        ("MATHS_GetXZAngleOfVec__FP5Vec3F", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80004294, 0x104),
        ("MATHS_XZAngleToNormalisedVec__FP5Vec3Ff", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80004398, 0x6c),
        ("MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x80004404, 0x58),
        ("func_8000445C", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x8000445c, 0x48),
        ("__ml__10CRotMatrixT0", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800044a4, 0xe8),
        ("Load__10CRotMatrixfffffffff", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x8000458c, 0x2c),
        ("SetRotation__10CRotMatrixG5Vec3Ff", "src/Dundee/Maths/DUN_VectorMath.cpp", 0x800045b8, 0x3c8),
        # RNG (6 functions)
        ("DUN_sgenrand__FUi", "src/Dundee/Misc/DUN_Random.cpp", 0x80004980, 0x54),
        ("func_800049D4", "src/Dundee/Misc/DUN_Random.cpp", 0x800049d4, 0x19c),
        ("DUN_frand__Fv", "src/Dundee/Misc/DUN_Random.cpp", 0x80004b70, 0x4c),
        ("func_80004BBC", "src/Dundee/Misc/DUN_Random.cpp", 0x80004bbc, 0x24),
        ("func_80004BE0", "src/Dundee/Misc/DUN_Random.cpp", 0x80004be0, 0x38),
        ("DUN_RandomNumber__Fii", "src/Dundee/Misc/DUN_Random.cpp", 0x80004c18, 0x100),
        # Collision (COL_Main, COL_Triangle, COL_Sphere)
        ("COL_RegisterMallocFunc__FPFUiUi_Pv", "src/Dundee/Collision/COL_Main.cpp", 0x80004d18, 0x0c),
        ("COL_GetClosestPointOnLine__FP5Vec3FN30", "src/Dundee/Collision/COL_Triangle.cpp", 0x80004d24, 0x154),
        ("COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1", "src/Dundee/Collision/COL_Triangle.cpp", 0x80004e78, 0xf8),
        ("COL_PointIn2DTriangle__FP5Vec2FT0", "src/Dundee/Collision/COL_Triangle.cpp", 0x80004f70, 0x124),
        ("COL_PointInTriangle__FP7COL_TRIP5Vec3F", "src/Dundee/Collision/COL_Triangle.cpp", 0x80005094, 0x158),
        ("COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf", "src/Dundee/Collision/COL_Sphere.cpp", 0x800051ec, 0x13c),
        ("COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21", "src/Dundee/Collision/COL_Sphere.cpp", 0x80005328, 0xd0),
        ("COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1", "src/Dundee/Collision/COL_Sphere.cpp", 0x800053f8, 0x30c),
        ("COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb", "src/Dundee/Collision/COL_Sphere.cpp", 0x80005704, 0xa20),
        ("COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI", "src/Dundee/Collision/COL_Sphere.cpp", 0x80006124, 0x114),
        ("GetBytesFromMemory__FPvi", "src/Dundee/Player/PLYR_Loading.cpp", 0x8003ea80, 0x44),
        # Untracked gaps recovered 2026-11-01 (controller, fade, fonts, boot, main, text, PLYR_Main, DTK, GXInit)
        ("func_80006238", "src/Dundee/Io/CONT_Main.cpp", 0x80006238, 0x78),
        ("func_800062B0", "src/Dundee/Io/CONT_Main.cpp", 0x800062b0, 0xa8),
        ("func_80006358", "src/Dundee/Io/CONT_Main.cpp", 0x80006358, 0x58),
        ("func_800063B0", "src/Dundee/Io/CONT_Main.cpp", 0x800063b0, 0xa0),
        ("func_80006450", "src/Dundee/Io/CONT_Main.cpp", 0x80006450, 0x74),
        ("func_800064C4", "src/Dundee/Io/CONT_Main.cpp", 0x800064c4, 0x48),
        ("func_8000650C", "src/Dundee/Io/CONT_Main.cpp", 0x8000650c, 0x50),
        ("func_8000655C", "src/Dundee/Io/CONT_Main.cpp", 0x8000655c, 0x50),
        ("func_800065AC", "src/Dundee/Io/CONT_Main.cpp", 0x800065ac, 0x50),
        ("func_800065FC", "src/Dundee/Io/CONT_Main.cpp", 0x800065fc, 0x54),
        ("func_80006650", "src/Dundee/Io/CONT_Main.cpp", 0x80006650, 0x3c),
        ("func_8000668C", "src/Dundee/Io/CONT_Main.cpp", 0x8000668c, 0x3c),
        ("func_800066C8", "src/Dundee/Io/CONT_Main.cpp", 0x800066c8, 0x24),
        ("func_800066EC", "src/Dundee/Io/CONT_Main.cpp", 0x800066ec, 0x40),
        ("func_8000672C", "src/Dundee/Io/CONT_Main.cpp", 0x8000672c, 0x40),
        ("func_8000676C", "src/Dundee/Io/CONT_Main.cpp", 0x8000676c, 0xcc),
        ("func_80006838", "src/Dundee/Io/CONT_Main.cpp", 0x80006838, 0x24),
        ("func_8000685C", "src/Dundee/Io/CONT_Main.cpp", 0x8000685c, 0x20),
        ("func_8000687C", "src/Dundee/Io/CONT_Main.cpp", 0x8000687c, 0x18),
        ("func_80006894", "src/Dundee/Io/CONT_Main.cpp", 0x80006894, 0x24),
        ("func_800068B8", "src/Dundee/Io/CONT_Main.cpp", 0x800068b8, 0x14),
        ("func_800068CC", "src/Dundee/Io/CONT_Main.cpp", 0x800068cc, 0xac),
        ("func_80006978", "src/Dundee/Io/CONT_Main.cpp", 0x80006978, 0x2c),
        ("func_800069A4", "src/Dundee/Io/CONT_Main.cpp", 0x800069a4, 0x2c),
        ("func_800069D0", "src/Dundee/Io/CONT_Main.cpp", 0x800069d0, 0x9c),
        ("func_80006A6C", "src/Dundee/Io/CONT_Main.cpp", 0x80006a6c, 0xcc),
        ("func_80006B38", "src/Dundee/Io/CONT_Main.cpp", 0x80006b38, 0xf4),
        ("func_80006C2C", "src/Dundee/Io/CONT_Main.cpp", 0x80006c2c, 0x84),
        ("func_80006CB0", "src/Dundee/Io/CONT_Main.cpp", 0x80006cb0, 0x1c8),
        ("func_80006E78", "src/Dundee/Io/CONT_Main.cpp", 0x80006e78, 0x68),
        ("func_80006EE0", "src/Dundee/Io/CONT_Main.cpp", 0x80006ee0, 0x80),
        ("func_80006F60", "src/Dundee/Io/CONT_Main.cpp", 0x80006f60, 0x60),
        ("func_80006FC0", "src/Dundee/Io/CONT_Main.cpp", 0x80006fc0, 0x40),
        ("func_80007000", "src/Dundee/Io/CONT_Main.cpp", 0x80007000, 0x40),
        ("func_80007040", "src/Dundee/Io/CONT_Main.cpp", 0x80007040, 0x38),
        ("func_80007078", "src/Dundee/Io/CONT_Main.cpp", 0x80007078, 0x40),
        ("func_800070B8", "src/Dundee/Io/CONT_Main.cpp", 0x800070b8, 0x140),
        ("func_800071F8", "src/Dundee/Io/CONT_Main.cpp", 0x800071f8, 0x24),
        ("func_8000721C", "src/Dundee/Io/CONT_Main.cpp", 0x8000721c, 0x8),
        ("func_80007224", "src/Dundee/Io/CONT_Main.cpp", 0x80007224, 0x10),
        ("func_80007234", "src/Dundee/Io/CONT_Main.cpp", 0x80007234, 0x8),
        ("func_8000723C", "src/Dundee/Io/CONT_Main.cpp", 0x8000723c, 0x26c),
        ("func_800074A8", "src/Dundee/Io/CONT_Main.cpp", 0x800074a8, 0x58),
        ("func_80009D54", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009d54, 0x28),
        ("func_80009D7C", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009d7c, 0x1c),
        ("func_80009D98", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009d98, 0x90),
        ("func_80009E28", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009e28, 0x8),
        ("func_80009E30", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009e30, 0x24),
        ("func_80009E54", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009e54, 0x28),
        ("func_80009E7C", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009e7c, 0xc0),
        ("func_80009F3C", "src/Dundee/Misc/DUN_Fade.cpp", 0x80009f3c, 0x8),
        ("func_8000AF6C", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af6c, 0x8),
        ("func_8000AF74", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af74, 0x8),
        ("func_8000AF7C", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af7c, 0x8),
        ("func_8000AF84", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af84, 0x8),
        ("func_8000AF8C", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af8c, 0x8),
        ("func_8000AF94", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af94, 0x8),
        ("func_8000AF9C", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000af9c, 0x8),
        ("func_8000AFA4", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000afa4, 0x8),
        ("func_8000AFAC", "src/Dundee/Misc/DUN_Fonts.cpp", 0x8000afac, 0x8),
        ("func_8000CDA4", "src/Main/APP_Main.cpp", 0x8000cda4, 0x28),
        ("func_8000CDCC", "src/Main/APP_Main.cpp", 0x8000cdcc, 0x28),
        ("func_8000CDF4", "src/Main/APP_Main.cpp", 0x8000cdf4, 0x410),
        ("main", "src/Main/main.cpp", 0x8000f110, 0x4c),
        ("func_8000FFD4", "src/Dundee/Misc/TXT_Main.cpp", 0x8000ffd4, 0x6c),
        ("func_8003EB3C", "src/Game/PLYR_Main.cpp", 0x8003eb3c, 0x3ec),
        ("func_8003EF28", "src/Game/PLYR_Main.cpp", 0x8003ef28, 0xc24),
        ("func_8003FB4C", "src/Game/PLYR_Main.cpp", 0x8003fb4c, 0x68),
        ("func_8003FBB4", "src/Game/PLYR_Main.cpp", 0x8003fbb4, 0xb1c),
        ("func_800406D0", "src/Game/PLYR_Main.cpp", 0x800406d0, 0xb4),
        ("func_80040784", "src/Game/PLYR_Main.cpp", 0x80040784, 0x38),
        ("func_800407BC", "src/Game/PLYR_Main.cpp", 0x800407bc, 0x41c),
        ("func_80040BD8", "src/Game/PLYR_Main.cpp", 0x80040bd8, 0x1860),
        ("func_80042438", "src/Game/PLYR_Main.cpp", 0x80042438, 0x16c),
        ("func_800425A4", "src/Game/PLYR_Main.cpp", 0x800425a4, 0x238),
        ("func_800427DC", "src/Game/PLYR_Main.cpp", 0x800427dc, 0x300),
        ("func_80042ADC", "src/Game/PLYR_Main.cpp", 0x80042adc, 0x154),
        ("func_80042C30", "src/Game/PLYR_Main.cpp", 0x80042c30, 0x80),
        ("func_80042CB0", "src/Game/PLYR_Main.cpp", 0x80042cb0, 0x3d8),
        ("func_80043088", "src/Game/PLYR_Main.cpp", 0x80043088, 0xec),
        ("func_80043174", "src/Game/PLYR_Main.cpp", 0x80043174, 0x2c),
        ("func_800431A0", "src/Game/PLYR_Main.cpp", 0x800431a0, 0x204),
        ("func_800433A4", "src/Game/PLYR_Main.cpp", 0x800433a4, 0x90),
        ("func_80043434", "src/Game/PLYR_Main.cpp", 0x80043434, 0x1ec),
        ("func_80043620", "src/Game/PLYR_Main.cpp", 0x80043620, 0x38),
        ("func_80043658", "src/Game/PLYR_Main.cpp", 0x80043658, 0x134),
        ("func_8004378C", "src/Game/PLYR_Main.cpp", 0x8004378c, 0x88),
        ("func_80043814", "src/Game/PLYR_Main.cpp", 0x80043814, 0x110),
        ("func_80043924", "src/Game/PLYR_Main.cpp", 0x80043924, 0x40),
        ("func_80043964", "src/Game/PLYR_Main.cpp", 0x80043964, 0xa4),
        ("func_80043A08", "src/Game/PLYR_Main.cpp", 0x80043a08, 0x88),
        ("func_80043A90", "src/Game/PLYR_Main.cpp", 0x80043a90, 0x140),
        ("func_80043BD0", "src/Game/PLYR_Main.cpp", 0x80043bd0, 0x94),
        ("func_80043C64", "src/Game/PLYR_Main.cpp", 0x80043c64, 0x90),
        ("func_80043CF4", "src/Game/PLYR_Main.cpp", 0x80043cf4, 0xf4),
        ("func_80043DE8", "src/Game/PLYR_Main.cpp", 0x80043de8, 0x9c),
        ("func_80043E84", "src/Game/PLYR_Main.cpp", 0x80043e84, 0x64),
        ("func_80043EE8", "src/Game/PLYR_Main.cpp", 0x80043ee8, 0x20),
        ("func_80043F08", "src/Game/PLYR_Main.cpp", 0x80043f08, 0x70),
        ("func_80043F78", "src/Game/PLYR_Main.cpp", 0x80043f78, 0x38),
        ("func_80043FB0", "src/Game/PLYR_Main.cpp", 0x80043fb0, 0x1cc),
        ("func_8004417C", "src/Game/PLYR_Main.cpp", 0x8004417c, 0x494),
        ("func_80044610", "src/Game/PLYR_Main.cpp", 0x80044610, 0x11c),
        ("func_8004472C", "src/Game/PLYR_Main.cpp", 0x8004472c, 0x68),
        ("func_80044794", "src/Game/PLYR_Main.cpp", 0x80044794, 0x68),
        ("func_800447FC", "src/Game/PLYR_Main.cpp", 0x800447fc, 0x1dc),
        ("func_8009D154", "sdk/dtk/dtk.c", 0x8009d154, 0x84),
        ("func_8009D1D8", "sdk/dtk/dtk.c", 0x8009d1d8, 0x78),
        ("func_8009D250", "sdk/dtk/dtk.c", 0x8009d250, 0x50),
        ("func_800A8F64", "sdk/gx/GXInit.c", 0x800a8f64, 0xfc),
        ("func_800A9060", "sdk/gx/GXInit.c", 0x800a9060, 0x24),
        ("func_800A9084", "sdk/gx/GXInit.c", 0x800a9084, 0x190),
    ]

    all_functions = []
    seen_addresses = set()

    for name, src_file, start, sz in src_known_functions:
        seen_addresses.add(start)
        subsys, detail = classify_subsystem(start, name, src_file)
        v_info = verified_by_name.get(name) or verified_by_addr.get(start)
        c_file = candidates.get(name) or (candidates.get(v_info["name"]) if v_info else None) or candidates_by_address.get(start)

        status = "ASSEMBLY_FALLBACK"
        if v_info:
            status = "RECONSTRUCTED_VERIFIED"
        elif c_file:
            status = "RECONSTRUCTED_UNVERIFIED"
        else:
            status = "SOURCE_STUB_DRAFT"

        candidate_location = (v_info or {}).get("source") or c_file or ((v_info.get("source") or f"research/{v_info['suite']}_candidates.cpp") if v_info else "")
        candidate_build = build_integration(candidate_location)
        all_functions.append({
            "name": name,
            "recovered_name": v_info["name"] if v_info else name,
            "address": start,
            "address_hex": f"0x{start:08x}",
            "size": sz,
            "subsystem": subsys,
            "subsystem_detail": detail,
            "source_location": src_file,
            "candidate_location": candidate_location,
            "original_candidate_build": candidate_build,
            "status": status,
            "verification": v_info or {"status": "unverified"},
            "matching": "nonmatching_verified" if status == "RECONSTRUCTED_VERIFIED" else "unmatched",
            "dependencies": v_info.get("dependencies", []) if v_info else [],
            "next_action": ("continue_instruction_matching" if status == "RECONSTRUCTED_VERIFIED" and candidate_build == "compiled_into_relocatable_original_source_bundle" else "integrate_to_source" if status == "RECONSTRUCTED_VERIFIED" else "decompile_and_verify"),
        })

    for fn in asm_functions:
        addr = fn["start"]
        name = fn["name"]
        sz = fn["size"]
        file_path = fn["file"]

        if addr in seen_addresses:
            continue
        seen_addresses.add(addr)

        subsys, detail = classify_subsystem(addr, name, file_path)
        v_info = verified_by_name.get(name) or verified_by_addr.get(addr)
        c_file = candidates.get(name) or (candidates.get(v_info["name"]) if v_info else None) or candidates_by_address.get(addr)

        is_sdk, _, _ = is_sdk_address(addr)

        status = "ASSEMBLY_FALLBACK"
        if v_info:
            status = "RECONSTRUCTED_VERIFIED"
        elif c_file:
            status = "RECONSTRUCTED_UNVERIFIED"
        elif is_sdk:
            status = "SDK_MIDDLEWARE"

        candidate_location = (v_info or {}).get("source") or c_file or ((v_info.get("source") or f"research/{v_info['suite']}_candidates.cpp") if v_info else "")
        candidate_build = build_integration(candidate_location)
        all_functions.append({
            "name": name,
            "recovered_name": v_info["name"] if v_info else name,
            "address": addr,
            "address_hex": f"0x{addr:08x}",
            "size": sz,
            "subsystem": subsys,
            "subsystem_detail": detail,
            "source_location": file_path,
            "candidate_location": candidate_location,
            "original_candidate_build": candidate_build,
            "status": status,
            "verification": v_info or {"status": "unverified"},
            "matching": "nonmatching_verified" if status == "RECONSTRUCTED_VERIFIED" else "unmatched",
            "dependencies": v_info.get("dependencies", []) if v_info else [],
            "next_action": ("continue_instruction_matching" if status == "RECONSTRUCTED_VERIFIED" and candidate_build == "compiled_into_relocatable_original_source_bundle" else "integrate_to_source" if status == "RECONSTRUCTED_VERIFIED" else ("link_sdk_runtime" if is_sdk else "decompile_and_verify")),
        })

    # Include verified C replacements whose assembler body was removed to avoid
    # defining the same symbol twice in the original-source build.
    for addr, v_info in verified_by_addr.items():
        if addr in seen_addresses:
            continue
        name = v_info["name"]
        size = VERIFIED_FUNCTION_SIZES.get(name)
        candidate_location = candidates.get(name) or candidates_by_address.get(addr)
        if not size or not candidate_location:
            continue
        seen_addresses.add(addr)
        file_path = "asm/SpecialEvents/SE_Beach.s" if name in ("func_80068444", "func_80068F14", "func_800696EC") else ""
        subsys, detail = classify_subsystem(addr, name, file_path)
        all_functions.append({
            "name": name,
            "recovered_name": name,
            "address": addr,
            "address_hex": f"0x{addr:08x}",
            "size": size,
            "subsystem": subsys,
            "subsystem_detail": detail,
            "source_location": file_path,
            "candidate_location": candidate_location,
            "original_candidate_build": build_integration(candidate_location),
            "status": "RECONSTRUCTED_VERIFIED",
            "verification": v_info,
            "matching": "nonmatching_verified",
            "dependencies": v_info.get("dependencies", []),
            "next_action": "continue_instruction_matching",
        })

    # Retain source-only spans when their assembly body was removed for a
    # candidate replacement. Only reports accepted by parse_verified_reports
    # receive verified credit; partial candidates remain explicitly unverified.
    for name, size in SOURCE_ONLY_FUNCTION_SIZES.items():
        addr = VERIFIED_FUNCTION_ADDRESSES[name]
        if addr in seen_addresses:
            continue
        candidate_location = candidates.get(name) or candidates_by_address.get(addr)
        if not candidate_location:
            continue
        seen_addresses.add(addr)
        file_path = "asm/SpecialEvents/SE_Beach.s" if name in ("func_80068F14", "func_80068FA8", "func_80069318") else ""
        subsys, detail = classify_subsystem(addr, name, file_path)
        verification_reports = {
            "func_80068F14": ("build/research/beach-token-installer-verification.json", "empty and one-group model token paths"),
            "func_80068FA8": ("build/research/beach-state-verification.json", "37 differential cases across all six event states plus default; transition boundaries, countdown/camera predicates, roster/RNG branches, audio/camera memory, full event object and logged shared-effector calls; external helper bodies are isolated dependencies"),
            "func_80069318": ("build/research/beach-renderer-verification.json", "904 differential scenarios exhaust all event-state and per-player status byte values, exercise all representative status class pairs and state-0 token dispatch, and compare the full event object, game fixture, geometry array, matrix table, dependency call order/arguments and stack; rendering/animation backend bodies are logged capture dependencies"),
        }
        report_path, verified_scope = verification_reports[name]
        dependencies = {
            "func_80068F14": ["func_800B1B00", "func_800B1EC4"],
            "func_80068FA8": ["func_80068674", "func_80068A18", "func_80068CF4", "camera/audio/random/character helpers"],
            "func_80069318": ["func_80068190", "func_80068444", "func_80068E7C", "func_80068F14", "PSR_ClipAndAddObjectToRenderList", "MATHS_SetMatrixToFace", "CHR_ReturnFrameConstructor", "CHR_FrameInterpolate", "CHR_CalculateCharacterJoints", "MATHS_VectorTransform", "func_800B0B48", "CHR_SetDirectionalLight", "CHR_RenderSkinnedCharacterWithJointset"],
        }
        next_actions = {
            "func_80068F14": "continue_instruction_matching",
            "func_80068FA8": "verify state-2 character helper behavior and broaden RNG/resource fixtures",
            "func_80069318": "continue instruction matching",
        }
        verified_state = verified_by_name.get(name) if name in ("func_80068FA8", "func_80069318") else None
        verified_status = verified_state is not None
        all_functions.append({
            "name": name,
            "recovered_name": name,
            "address": addr,
            "address_hex": f"0x{addr:08x}",
            "size": size,
            "subsystem": subsys,
            "subsystem_detail": detail,
            "source_location": file_path,
            "candidate_location": candidate_location,
            "original_candidate_build": build_integration(candidate_location),
            "status": "RECONSTRUCTED_VERIFIED" if verified_status else "RECONSTRUCTED_UNVERIFIED",
            "verification": verified_state or {"status": "partial_differential_passed", "report": report_path, "verified_scope": verified_scope},
            "matching": "nonmatching_verified" if verified_status else "unmatched",
            "dependencies": verified_state.get("dependencies", dependencies[name]) if verified_state else dependencies[name],
            "next_action": "continue_instruction_matching" if verified_status else next_actions[name],
        })

    all_functions.sort(key=lambda x: x["address"])

    all_functions.sort(key=lambda f: f["address"])
    for left, right in zip(all_functions, all_functions[1:]):
        left["size"] = min(left["size"], right["address"] - left["address"])

    # Calculate statistics
    total_dol_code = 965056 # .init (928) + .text (964128)
    total_dol_data = 675808 # .ctors + .rodata + .data + .sdata + .sdata2
    total_dol_bss = dol.bss_size # 817908
    total_dol_bytes = total_dol_code + total_dol_data + total_dol_bss

    # Provenance is independent of recovery status: recovering a GX helper
    # must not move SDK bytes into the game-code denominator or numerator.
    sdk_code_bytes = sum(f["size"] for f in all_functions if is_sdk_address(f["address"])[0])
    game_code_bytes = total_dol_code - sdk_code_bytes

    verified_functions = [f for f in all_functions if f["status"] == "RECONSTRUCTED_VERIFIED"]
    verified_bytes = sum(f["size"] for f in verified_functions)
    verified_count = len(verified_functions)
    verified_game_bytes = sum(f["size"] for f in verified_functions
                              if not is_sdk_address(f["address"])[0])

    unverified_candidates = [f for f in all_functions if f["status"] == "RECONSTRUCTED_UNVERIFIED"]
    candidate_bytes = sum(f["size"] for f in unverified_candidates)

    src_draft_functions = [f for f in all_functions if f["status"] == "SOURCE_STUB_DRAFT"]
    src_draft_bytes = sum(f["size"] for f in src_draft_functions)

    assembly_functions = [f for f in all_functions if f["status"] == "ASSEMBLY_FALLBACK"]
    assembly_bytes = sum(f["size"] for f in assembly_functions)

    sdk_functions = [f for f in all_functions if f["status"] == "SDK_MIDDLEWARE"]
    sdk_count = len(sdk_functions)

    subsystem_breakdown = {}
    for f in all_functions:
        s = f["subsystem"]
        if s not in subsystem_breakdown:
            subsystem_breakdown[s] = {
                "total_functions": 0,
                "total_bytes": 0,
                "verified_functions": 0,
                "verified_bytes": 0,
                "assembly_functions": 0,
                "assembly_bytes": 0,
            }
        subsystem_breakdown[s]["total_functions"] += 1
        subsystem_breakdown[s]["total_bytes"] += f["size"]
        if f["status"] == "RECONSTRUCTED_VERIFIED":
            subsystem_breakdown[s]["verified_functions"] += 1
            subsystem_breakdown[s]["verified_bytes"] += f["size"]
        elif f["status"] == "ASSEMBLY_FALLBACK":
            subsystem_breakdown[s]["assembly_functions"] += 1
            subsystem_breakdown[s]["assembly_bytes"] += f["size"]

    manifest = {
        "dol_sha1": dol.sha1,
        "dol_size": len(dol.data),
        "total_dol_code_bytes": total_dol_code,
        "total_dol_data_bytes": total_dol_data,
        "total_dol_bss_bytes": total_dol_bss,
        "total_dol_image_bytes": total_dol_bytes,
        "game_specific_code_bytes": game_code_bytes,
        "sdk_code_bytes": sdk_code_bytes,
        "original_source_build": {
            "status": original_build.get("status", "missing"),
            "source_count": len(build_sources),
            "manifest_current": build_manifest_current,
            "object_path": "build/original-build/original_recovered_all.o",
            "object_sha256": original_build.get("artifacts", {}).get(
                "original_recovered_all.o", {}).get("sha256"),
            "matching_dol": False,
        },
        "summary": {
            "total_functions": len(all_functions),
            "reconstructed_verified_count": verified_count,
            "reconstructed_verified_bytes": verified_bytes,
            "reconstructed_verified_game_bytes": verified_game_bytes,
            "reconstructed_verified_sdk_bytes": verified_bytes - verified_game_bytes,
            "reconstructed_verified_game_code_pct": (verified_game_bytes / game_code_bytes) * 100.0,
            "reconstructed_verified_total_code_pct": (verified_bytes / total_dol_code) * 100.0,
            "reconstructed_unverified_count": len(unverified_candidates),
            "reconstructed_unverified_bytes": candidate_bytes,
            "source_stub_draft_count": len(src_draft_functions),
            "source_stub_draft_bytes": src_draft_bytes,
            "assembly_fallback_count": len(assembly_functions),
            "assembly_fallback_bytes": assembly_bytes,
            "sdk_middleware_count": sdk_count,
            "sdk_middleware_bytes": sum(f["size"] for f in sdk_functions),
        },
        "subsystems": subsystem_breakdown,
        "path_level_recovery": build_path_level_recovery(dol.sha1),
        "verified_reports_integrated": list(verified_by_name.keys()),
        "functions": all_functions,
    }

    return manifest


def build_path_level_recovery(current_dol_sha1):
    """Record verified path slices without misclassifying their parent routines."""
    specs = [
        {
            "name": "PSR_ClipAndAddObjectToRenderList queue classification and insertion",
            "original_path": "PSR_ClipAndAddObjectToRenderList queue/category insertion block 0x800B8BD8 through return join 0x800B8D20",
            "candidate_symbol": "PSRRenderListClassifyRecordPath",
            "source_location": "research/renderer_object_classification_path.cpp",
            "report_path": "build/research/renderer-object-classification-path-verification.json",
            "verified_cases": 720,
        },
        {
            "name": "PSR_ClipAndAddObjectToRenderList admission gate",
            "original_path": "PSR_ClipAndAddObjectToRenderList initial render-enable, child-flag and clip-check block 0x800B8B78 through continuation 0x800B8BD8 or reject epilogue 0x800B8D20",
            "candidate_symbol": "PSRClipAdmissionGatePath",
            "source_location": "research/renderer_clip_admission_path.cpp",
            "report_path": "build/research/renderer-clip-admission-path-verification.json",
            "verified_cases": 96,
        },
        {
            "name": "DoesAttackConnect contact and invulnerability gate",
            "original_path": "DoesAttackConnect post-sphere gate 0x80036DD8; a miss reaches the consumed-attempt path when target invulnerability is active",
            "candidate_symbol": "PlayerAttackContactOrInvulnerabilityGate",
            "source_location": "research/player_attack_contact_invulnerability_gate.cpp",
            "report_path": "build/research/player-attack-contact-invulnerability-gate-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "DoesAttackConnect carried-object versus socket dispatch",
            "original_path": "DoesAttackConnect carried-object dispatch 0x80036C90 through shared sphere gate 0x80036DB4",
            "candidate_symbol": "PlayerAttackCarryDispatchContactPath",
            "source_location": "research/player_attack_carry_dispatch_path.cpp; research/player_attack_socket_path.cpp; research/player_attack_contact_path.cpp",
            "report_path": "build/research/player-attack-carry-dispatch-path-verification.json",
            "verified_cases": 14274,
        },
        {
            "name": "DoesAttackConnect belly attack sphere path",
            "original_path": "DoesAttackConnect belly setup at 0x80036C58 through shared sphere gate 0x80036DB4",
            "candidate_symbol": "PlayerAttackBellyContactPath",
            "source_location": "research/player_attack_belly_path.cpp; research/player_attack_contact_path.cpp",
            "report_path": "build/research/player-attack-belly-contact-path-verification.json",
            "verified_cases": 2148,
        },
        {
            "name": "DoesAttackConnect composed animation-socket contact path",
            "original_path": "DoesAttackConnect normal animation socket and sphere gate 0x80036CFC through 0x80036DB4",
            "candidate_symbol": "PlayerAttackSocketContactPath",
            "source_location": "research/player_attack_socket_contact_path.cpp; research/player_attack_socket_path.cpp; research/player_attack_contact_path.cpp",
            "report_path": "build/research/player-attack-socket-contact-path-verification.json",
            "verified_cases": 2202,
        },
        {
            "name": "DoesAttackConnect animation-socket center/radius setup",
            "original_path": "DoesAttackConnect__11CPlayerAnim socket setup 0x80036CFC through 0x80036D34",
            "candidate_symbol": "PlayerAttackAnimationSocketSetupPath",
            "source_location": "research/player_attack_socket_path.cpp",
            "report_path": "build/research/player-attack-socket-setup-path-verification.json",
            "verified_cases": 576,
        },
        {
            "name": "DoesAttackConnect attack-chain bypass gate",
            "original_path": "DoesAttackConnect__11CPlayerAnim 0x80036B88 through 0x80036BD0",
            "candidate_symbol": "PlayerAttackComboBypassPath",
            "source_location": "research/player_attack_bypass_path.cpp",
            "report_path": "build/research/player-attack-combo-bypass-path-verification.json",
            "verified_cases": 65792,
        },
        {
            "name": "DoesAttackConnect three-dimensional sphere contact gate",
            "original_path": "DoesAttackConnect__11CPlayerAnim continuation 0x80036D34 through 0x80036DB4",
            "candidate_symbol": "PlayerAttackContactSpherePath",
            "source_location": "research/player_attack_contact_path.cpp",
            "report_path": "build/research/player-attack-contact-sphere-path-verification.json",
            "verified_cases": 1088,
        },
        {
            "name": "APP_Process common frame prefix",
            "original_path": "0x8000D8D4 to dispatch join 0x8000D95C",
            "candidate_symbol": "APP_ProcessFramePreamble__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-preamble-verification.json",
            "verified_cases": 12,
        },
        {
            "name": "APP_Process state 5 frontend stage 1 all mode branches",
            "original_path": "0x8000D8D4 through state-5 stage-1 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage1Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage1-verification.json",
            "verified_cases": 264,
        },
        {
            "name": "APP_Process state 5 frontend stage 2 match-screen load",
            "original_path": "0x8000D8D4 through state-5 stage-2 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage2Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage2-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 3 parameter dispatch",
            "original_path": "0x8000D8D4 through state-5 stage-3 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage3Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage3-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 4 resource dispatch",
            "original_path": "0x8000D8D4 through state-5 stage-4 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage4Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage4-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 5 resource load",
            "original_path": "0x8000D8D4 through state-5 stage-5 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage5Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage5-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 6 resource load",
            "original_path": "0x8000D8D4 through state-5 stage-6 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage6Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage6-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 7 team blur resources",
            "original_path": "0x8000D8D4 through state-5 stage-7 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage7Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage7-verification.json",
            "verified_cases": 24,
        },
        {
            "name": "APP_Process state 5 frontend stage 8 arena resource selection",
            "original_path": "0x8000D8D4 through state-5 stage-8 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage8Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage8-verification.json",
            "verified_cases": 28,
        },
        {
            "name": "APP_Process state 5 frontend stage 9 resource load",
            "original_path": "0x8000D8D4 through state-5 stage-9 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage9Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage9-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 5 frontend stage 10 arena special-event initialization",
            "original_path": "0x8000D8D4 through state-5 stage-10 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage10Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage10-verification.json",
            "verified_cases": 52,
        },
        {
            "name": "APP_Process state 5 frontend stage 11 team/player setup",
            "original_path": "0x8000D8D4 through state-5 stage-11 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage11Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage11-verification.json",
            "verified_cases": 648,
        },
        {
            "name": "APP_Process state 5 frontend stage 0 reset/event",
            "original_path": "0x8000D8D4 through state-5 stage-0 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage0Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stage0-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "APP_Process state-5 frontend stages 12 and 13 music/presentation setup",
            "original_path": "0x8000D8D4 through state-5 stage 12 music initialization and stage 13 arena sound/presentation setup, state-6 transition, and shared stage advance at 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState5Stage12Path__Fv and APP_ProcessState5Stage13Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state5-stages12-13-verification.json",
            "verified_cases": 514,
        },
        {
            "name": "APP_Process state 4 transition-byte frontend-stage dispatch",
            "original_path": "0x8000D8D4 through state-4 dispatch at 0x8000DDF4-0x8000DE54 and common epilogue join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState4DispatchPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state4-dispatch-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "APP_Process state 3 match-loading transition",
            "original_path": "0x8000D8D4 through state-3 ready common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState3MatchTransitionPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state3-transition-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 0 ready camera transition",
            "original_path": "0x8000D8D4 through state-0 ready common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState0ReadyPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state0-ready-verification.json",
            "verified_cases": 8,
        },
        {
            "name": "APP_Process state 0 ready frontend stage setup",
            "original_path": "0x8000D8D4 through state-0 frontend-stage join 0x8000DA64",
            "candidate_symbol": "APP_ProcessState0ReadyPrefixPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state0-ready-prefix-verification.json",
            "verified_cases": 8,
        },
        {
            "name": "APP_Process state 0 controller/readiness prefix",
            "original_path": "0x8000D8D4 through state-0 readiness query 0x8000DA10",
            "candidate_symbol": "APP_ProcessState0ReadinessPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state0-readiness-verification.json",
            "verified_cases": 24,
        },
        {
            "name": "APP_Process state 0 not-ready transition",
            "original_path": "0x8000D8D4 through state-0 not-ready common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState0NotReadyPath__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state0-notready-verification.json",
            "verified_cases": 8,
        },
        {
            "name": "APP_Process state 1 frontend readiness",
            "original_path": "0x8000D8D4 through state-1 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState1Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state1-verification.json",
            "verified_cases": 12,
        },
        {
            "name": "APP_Process state 2 reset/event stage 0",
            "original_path": "0x8000D8D4 through state-2 stage-0 handler join 0x8000DF1C",
            "candidate_symbol": "APP_ProcessState2Stage0Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state2-stage0-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "APP_Process state 2 frontend stage 1",
            "original_path": "0x8000D8D4 through stage-1 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState2Stage1Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state2-stage1-verification.json",
            "verified_cases": 18,
        },
        {
            "name": "APP_Process state 2 frontend stages 2, 3 and 4",
            "original_path": "0x8000D8D4 through stage-2/3/4 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState2FrontendStage24Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state2-stages-verification.json",
            "verified_cases": 54,
        },
        {
            "name": "APP_Process state 2 audio/frontend stage 5",
            "original_path": "0x8000D8D4 through stage-5 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState2Stage5Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state2-stage5-verification.json",
            "verified_cases": 8,
        },
        {
            "name": "APP_Process state 6 pause/resume reset",
            "original_path": "0x8000D8D4 through state-6 join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState6Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state6-verification.json",
            "verified_cases": 180,
        },
        {
            "name": "APP_Process state 7 gameplay/pause",
            "original_path": "0x8000D8D4 through state-7 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState7Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state7-verification.json",
            "verified_cases": 2048,
        },
        {
            "name": "APP_Process state 8 teardown/exit",
            "original_path": "0x8000D8D4 through state-8 common-tail join 0x8000F0E8",
            "candidate_symbol": "APP_ProcessState8Path__Fv",
            "source_location": "research/app_process_candidates.cpp",
            "report_path": "build/research/app-process-state8-verification.json",
            "verified_cases": 36,
        },
        {
            "name": "CPlayerAnim input state mask and first action-edge filters",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl prefix 0x80038258 through 0x8003831C",
            "candidate_symbol": "FilterInvalidInputsStateMaskPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-path-verification.json",
            "verified_cases": 4096,
        },
        {
            "name": "CPlayerAnim event-mode, state and cooldown filters",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl continuation 0x800383BC through 0x800385B0",
            "candidate_symbol": "FilterInvalidInputsModeAndTimerPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-mode-timer-verification.json",
            "verified_cases": 4096,
        },
        {
            "name": "CPlayerAnim environment proximity and effect dispatch",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl continuation 0x8003831C through 0x800383BC",
            "candidate_symbol": "FilterInvalidInputsEnvironmentEffectPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-environment-effect-verification.json",
            "verified_cases": 60,
        },
        {
            "name": "CPlayerAnim mode/state input masks and state-edge flags",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl continuation 0x800385B0 through 0x800388EC",
            "candidate_symbol": "FilterInvalidInputsModeStateMaskPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-mode-state-mask-verification.json",
            "verified_cases": 9216,
        },
        {
            "name": "CPlayerAnim owner distance and gate masks",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl continuation 0x800388EC through 0x80038958",
            "candidate_symbol": "FilterInvalidInputsOwnerDistanceMaskPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-owner-distance-mask-verification.json",
            "verified_cases": 1264,
        },
        {
            "name": "CPlayerAnim grabability, state and owner flag masks",
            "original_path": "FilterInvalidInputs__11CPlayerAnimUl continuation 0x80038958 through 0x80038DF0",
            "candidate_symbol": "FilterInvalidInputsGrabStateOwnerFlagsPath",
            "source_location": "research/player_input_candidates.cpp",
            "report_path": "build/research/player-input-grab-state-owner-flags-verification.json",
            "verified_cases": 7272,
        },
        {
            "name": "func_8004AFAC no-target early return",
            "original_path": "func_8004AFAC branch 0x8004AFAC through 0x8004B018 plus shared epilogue 0x8004D7D0 through 0x8004D7F4",
            "candidate_symbol": "Func8004AFACNullTargetPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-null-target-path-verification.json",
            "verified_cases": 256,
        },
        {
            "name": "func_8004AFAC target-state latch and timer decay",
            "original_path": "func_8004AFAC normal path 0x8004B018 through 0x8004B138",
            "candidate_symbol": "Func8004AFACStateInitAndTimerPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-state-init-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC environment target eligibility",
            "original_path": "func_8004AFAC normal path 0x8004B138 through 0x8004B19C",
            "candidate_symbol": "Func8004AFACEnvironmentTargetEligibilityPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-environment-target-path-verification.json",
            "verified_cases": 768,
        },
        {
            "name": "func_8004AFAC match-state target latch",
            "original_path": "func_8004AFAC normal path 0x8004B19C through 0x8004B208",
            "candidate_symbol": "Func8004AFACMatchTargetLatchPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-match-target-path-verification.json",
            "verified_cases": 1024,
        },
        {
            "name": "func_8004AFAC owner-state classification flag",
            "original_path": "func_8004AFAC normal path 0x8004B208 through 0x8004B238",
            "candidate_symbol": "Func8004AFACOwnerStateFlagPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-owner-state-flag-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC scan timer and random environment selection",
            "original_path": "func_8004AFAC normal path 0x8004B238 through 0x8004B2A8",
            "candidate_symbol": "Func8004AFACScanTimerAndRandomPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-scan-rng-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC environment target-data dispatch",
            "original_path": "func_8004AFAC normal path 0x8004B2A8 through 0x8004B2F8",
            "candidate_symbol": "Func8004AFACEnvironmentTargetDispatchPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-environment-dispatch-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC conditional target-position helper",
            "original_path": "func_8004AFAC normal path 0x8004B2F8 through 0x8004B320",
            "candidate_symbol": "Func8004AFACTargetPositionHelperPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-position-helper-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC environment bounding-box selection",
            "original_path": "func_8004AFAC normal path 0x8004B320 through 0x8004B41C",
            "candidate_symbol": "Func8004AFACEnvironmentBoxSelectionPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-environment-boxes-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC target distance calculation",
            "original_path": "func_8004AFAC normal path 0x8004B448 through 0x8004B488",
            "candidate_symbol": "Func8004AFACTargetDistancePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-distance-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC target flag gate",
            "original_path": "func_8004AFAC normal path 0x8004B41C through 0x8004B448",
            "candidate_symbol": "Func8004AFACTargetFlagGatePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-flag-gate-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC distance baseline selection",
            "original_path": "func_8004AFAC normal path 0x8004B488 through 0x8004B4B8 with shared join 0x8004B4CC",
            "candidate_symbol": "Func8004AFACDistanceBaselinePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-distance-baseline-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC other-player distance comparison",
            "original_path": "func_8004AFAC normal path 0x8004B4B8 through 0x8004B4CC",
            "candidate_symbol": "Func8004AFACOtherPlayerDistancePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-other-player-distance-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC target-range magnitude metric",
            "original_path": "func_8004AFAC normal path 0x8004B4CC through 0x8004B4E4",
            "candidate_symbol": "Func8004AFACTargetRangeMetricPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-range-metric-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC target retry-state update",
            "original_path": "func_8004AFAC normal path 0x8004B4E4 through 0x8004B568",
            "candidate_symbol": "Func8004AFACTargetRetryStatePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-retry-state-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC target-query preparation",
            "original_path": "func_8004AFAC normal path 0x8004B568 through pre-call 0x8004B59C",
            "candidate_symbol": "Func8004AFACTargetQueryPreparePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-query-prepare-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_8004AFAC post-query threshold and range path",
            "original_path": "func_8004AFAC normal path 0x8004B5A0 through range flag at 0x8004B6CC",
            "candidate_symbol": "Func8004AFACPostQueryRangePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-post-query-range-verification.json",
            "verified_cases": 496,
        },
        {
            "name": "func_8004AFAC post-query actor-state route gate",
            "original_path": "func_8004AFAC normal path 0x8004B6CC through final routes at 0x8004B734, 0x8004B860, and 0x8004B8FC",
            "candidate_symbol": "Func8004AFACPostQuerySelectRoute",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-post-query-select-route-verification.json",
            "verified_cases": 1024,
        },
        {
            "name": "func_8004AFAC selected-target setup path",
            "original_path": "func_8004AFAC valid selected-index setup from 0x8004B73C to dependency call at 0x8004B7A0",
            "candidate_symbol": "Func8004AFACSelectedTargetSetupPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-selected-target-setup-verification.json",
            "verified_cases": 256,
        },
        {
            "name": "func_8004AFAC no-stored-target fallback copy",
            "original_path": "func_8004AFAC signed -1 stored-index branch from 0x8004B7A8 through fallback copy join at 0x8004B840",
            "candidate_symbol": "Func8004AFACNoStoredTargetPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-no-stored-target-verification.json",
            "verified_cases": 256,
        },
        {
            "name": "func_8004AFAC shared target-update compare path",
            "original_path": "func_8004AFAC shared target-update call and exact Vec3 comparison from 0x8004B8FC through 0x8004B94C",
            "candidate_symbol": "Func8004AFACTargetUpdateComparePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-update-compare-verification.json",
            "verified_cases": 256,
        },
        {
            "name": "func_8004AFAC target-distance refresh path",
            "original_path": "func_8004AFAC horizontal displacement and refresh timer update from 0x8004B94C to branch at 0x8004B9E8/0x8004BACC",
            "candidate_symbol": "Func8004AFACTargetDistanceRefreshPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-target-distance-refresh-verification.json",
            "verified_cases": 352,
        },
        {
            "name": "func_8004AFAC category-gated refresh timer roll",
            "original_path": "func_8004AFAC category and percentage roll from 0x8004B9E8 through timer store at 0x8004BACC",
            "candidate_symbol": "Func8004AFACRefreshTimerRollPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-refresh-timer-roll-verification.json",
            "verified_cases": 6168,
        },
        {
            "name": "func_8004AFAC no-target state reset and range gates",
            "original_path": "func_8004AFAC no-target actor-state 0x63 normalization and range/FPS/CR4 gates from 0x8004BACC to 0x8004BCBC or 0x8004C418",
            "candidate_symbol": "Func8004AFACNoTargetStatePath",
            "source_location": "research/player_combat_no_target_state_path.cpp",
            "report_path": "build/research/player-combat-no-target-state-verification.json",
            "verified_cases": 2812,
        },
        {
            "name": "func_8004AFAC no-target timer advance and expiry",
            "original_path": "func_8004AFAC no-target timer update and expiry flag from 0x8004BDBC to 0x8004BE30 or 0x8004C418",
            "candidate_symbol": "Func8004AFACNoTargetTimerPath",
            "source_location": "research/player_combat_no_target_timer_path.cpp",
            "report_path": "build/research/player-combat-no-target-timer-verification.json",
            "verified_cases": 2430,
        },
        {
            "name": "func_8004AFAC non-C7 stored-target dispatch gate",
            "original_path": "func_8004AFAC non-C7 stored-target gate from 0x8004BFE4 to shared dispatch at 0x8004C090 or exit at 0x8004C418, with nonzero target field",
            "candidate_symbol": "Func8004AFACNonC7DispatchGatePath",
            "source_location": "research/player_combat_non_c7_dispatch_gate.cpp",
            "report_path": "build/research/player-combat-non-c7-dispatch-gate-verification.json",
            "verified_cases": 1280,
        },
        {
            "name": "func_8004AFAC zero-target timer normalization",
            "original_path": "func_8004AFAC zero-target counter reset and FPS-scaled countdown normalization from 0x8004C0A8 through 0x8004C0DC",
            "candidate_symbol": "Func8004AFACZeroTargetTimerPath",
            "source_location": "research/player_combat_zero_target_timer_path.cpp",
            "report_path": "build/research/player-combat-zero-target-timer-verification.json",
            "verified_cases": 1136,
        },
        {
            "name": "func_8004AFAC zero-target class threshold gate",
            "original_path": "func_8004AFAC zero-target class threshold selection and vertical-separation flag clear from 0x8004C0DC to 0x8004C178",
            "candidate_symbol": "Func8004AFACZeroTargetClassGatePath",
            "source_location": "research/player_combat_zero_target_class_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-class-gate-verification.json",
            "verified_cases": 5898,
        },
        {
            "name": "func_8004AFAC zero-target CR4 and distance gate",
            "original_path": "func_8004AFAC zero-target CR4 threshold clear, class-7 override, distance check and countdown reset from 0x8004C178 to 0x8004C1BC",
            "candidate_symbol": "Func8004AFACZeroTargetDistanceGatePath",
            "source_location": "research/player_combat_zero_target_distance_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-distance-gate-verification.json",
            "verified_cases": 3728,
        },
        {
            "name": "func_8004AFAC zero-target property bomb lookup",
            "original_path": "func_8004AFAC property-table lookup, IsObjectABomb classification, and conditional timer sentinel store from 0x8004C1BC through 0x8004C1EC",
            "candidate_symbol": "Func8004AFACZeroTargetBombLookupPath",
            "source_location": "research/player_combat_zero_target_bomb_lookup_path.cpp",
            "report_path": "build/research/player-combat-zero-target-bomb-lookup-verification.json",
            "verified_cases": 1856,
        },
        {
            "name": "func_8004AFAC zero-target continuation class gate",
            "original_path": "func_8004AFAC nonnegative countdown exit and saved-CR class routing from 0x8004C1EC to 0x8004C224, 0x8004C2DC, or 0x8004C418",
            "candidate_symbol": "Func8004AFACZeroTargetContinuationGatePath",
            "source_location": "research/player_combat_zero_target_continuation_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-continuation-gate-verification.json",
            "verified_cases": 5798,
        },
        {
            "name": "func_8004AFAC zero-target invulnerability action gate",
            "original_path": "func_8004AFAC zero-target invulnerability query, sentinel setup, and action-timer branch from 0x8004C224 to 0x8004C2BC or 0x8004C418",
            "candidate_symbol": "Func8004AFACZeroTargetInvulnerabilityPath",
            "source_location": "research/player_combat_zero_target_invulnerability_path.cpp",
            "report_path": "build/research/player-combat-zero-target-invulnerability-verification.json",
            "verified_cases": 2408,
        },
        {
            "name": "func_8004AFAC zero-target class 2-4 timer gate",
            "original_path": "func_8004AFAC class 2-4 secondary timer update, distance/stack gate, and r29 route flag from 0x8004C2DC to 0x8004C378 or 0x8004C418",
            "candidate_symbol": "Func8004AFACZeroTargetClassTimerGatePath",
            "source_location": "research/player_combat_zero_target_class_timer_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-class-timer-gate-verification.json",
            "verified_cases": 3896,
        },
        {
            "name": "func_8004AFAC zero-target property random delay",
            "original_path": "func_8004AFAC property flag random roll and stored delay countdown from 0x8004C378 to 0x8004C3E0 or 0x8004C418",
            "candidate_symbol": "Func8004AFACZeroTargetPropertyRollPath",
            "source_location": "research/player_combat_zero_target_property_roll_path.cpp",
            "report_path": "build/research/player-combat-zero-target-property-roll-verification.json",
            "verified_cases": 2720,
        },
        {
            "name": "func_8004AFAC zero-target D7F4 caller return",
            "original_path": "func_8004AFAC D7F4 call and caller r29 flag accumulation from 0x8004C3E0 through the C418 join",
            "candidate_symbol": "Func8004AFACZeroTargetD7F4ReturnPath",
            "source_location": "research/player_combat_zero_target_d7f4_return_path.cpp",
            "report_path": "build/research/player-combat-zero-target-d7f4-return-verification.json",
            "verified_cases": 3584,
        },
        {
            "name": "func_8004AFAC C418 stack and route flag gate",
            "original_path": "func_8004AFAC shared C418 r22/stack-flag and r29 update block through C454",
            "candidate_symbol": "Func8004AFACC418StackGatePath",
            "source_location": "research/player_combat_zero_target_c418_stack_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-c418-stack-gate-verification.json",
            "verified_cases": 1792,
        },
        {
            "name": "func_8004AFAC C454 countdown reset and frame decay",
            "original_path": "func_8004AFAC CR3 reset, r22 countdown gate, and FPS-scaled 0x2C8 update from C454 through C4E0",
            "candidate_symbol": "Func8004AFACC454CountdownPath",
            "source_location": "research/player_combat_zero_target_c454_countdown_path.cpp",
            "report_path": "build/research/player-combat-zero-target-c454-countdown-verification.json",
            "verified_cases": 2158,
        },
        {
            "name": "func_8004AFAC C4E0 navigation and cached result",
            "original_path": "func_8004AFAC navigation helper result, cached latch and stack-triggered state from C4E0 through C558",
            "candidate_symbol": "Func8004AFACC4E0NavReturnPath",
            "source_location": "research/player_combat_zero_target_c4e0_nav_return_path.cpp",
            "report_path": "build/research/player-combat-zero-target-c4e0-nav-return-verification.json",
            "verified_cases": 912,
        },
        {
            "name": "func_8004AFAC C558 route flag checks",
            "original_path": "func_8004AFAC stack, player-type and route-bit tests from C558 through C5E0",
            "candidate_symbol": "Func8004AFACC558RouteFlagsPath",
            "source_location": "research/player_combat_zero_target_c558_route_flags.cpp",
            "report_path": "build/research/player-combat-zero-target-c558-route-flags-verification.json",
            "verified_cases": 3584,
        },
        {
            "name": "func_8004AFAC dual waypoint proximity scans",
            "original_path": "func_8004AFAC active-player navigation scan counters and arena-6 player-state waypoint scan from C5E0 through C720",
            "candidate_symbol": "Func8004AFACC5E0WaypointScansPath",
            "source_location": "research/player_combat_zero_target_c5e0_waypoint_scans.cpp",
            "report_path": "build/research/player-combat-zero-target-c5e0-waypoint-scans-verification.json",
            "verified_cases": 5696,
        },
        {
            "name": "func_8004AFAC nearest-object result gate",
            "original_path": "func_8004AFAC func_8004A7C0 result sentinel, route bit clear and self-state branch from C720 through C758/C850/C858",
            "candidate_symbol": "Func8004AFACC720NearestObjectGatePath",
            "source_location": "research/player_combat_zero_target_c720_nearest_object_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-c720-nearest-object-gate-verification.json",
            "verified_cases": 1472,
        },
        {
            "name": "func_8004AFAC random object-state selection",
            "original_path": "func_8004AFAC C75C two-roll object selection, bomb classification, signed threshold routing, and FPS timer store through C858",
            "candidate_symbol": "Func8004AFACC75CRandomState",
            "source_location": "research/player_combat_zero_target_c75c_random_state.cpp",
            "report_path": "build/research/player-combat-zero-target-c75c-random-state-verification.json",
            "verified_cases": 550,
        },
        {
            "name": "func_8004AFAC C858 D7F4 state gate",
            "original_path": "func_8004AFAC C858 state-2/player-state gate, halfword sentinel reset, caller flag bit, and D7F4 dispatch through C898",
            "candidate_symbol": "Func8004AFACC858D7F4Gate",
            "source_location": "research/player_combat_zero_target_c858_d7f4_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-c858-d7f4-gate-verification.json",
            "verified_cases": 1100,
        },
        {
            "name": "func_8004AFAC C898 route gate",
            "original_path": "func_8004AFAC C898 r22 bit-0x80 and player-state sentinel route through C8B4/CA24",
            "candidate_symbol": "Func8004AFACC898RouteGate",
            "source_location": "research/player_combat_zero_target_c898_route_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-c898-route-gate-verification.json",
            "verified_cases": 1600,
        },
        {
            "name": "func_8004AFAC C8B4 sentinel action timer",
            "original_path": "func_8004AFAC C8B4 sentinel action-timer branch: random threshold gates, zero-timer flag bits, and timer decrement through the CA30 join",
            "candidate_symbol": "Func8004AFACC8B4SentinelTimer",
            "source_location": "research/player_combat_zero_target_c8b4_sentinel_timer.cpp",
            "report_path": "build/research/player-combat-zero-target-c8b4-sentinel-timer-verification.json",
            "verified_cases": 22500,
        },
        {
            "name": "func_8004AFAC CBA0 timer decay",
            "original_path": "func_8004AFAC positive action-timer decrement, post-decrement r29 flag bits and 0x41 flag clear from 0x8004CBA0 through join 0x8004CC10",
            "candidate_symbol": "Func8004AFACCBA0TimerDecay",
            "source_location": "research/player_combat_zero_target_cba0_timer_decay.cpp",
            "report_path": "build/research/player-combat-zero-target-cba0-timer-decay-verification.json",
            "verified_cases": 4180,
        },
        {
            "name": "func_8004AFAC CA30 reroll gate",
            "original_path": "func_8004AFAC CA30 table-byte, flag and 0x8C gates, two-roll threshold reroll or failed-roll flag 2 timer store through the CBA0 join",
            "candidate_symbol": "Func8004AFACCA30RerollGate",
            "source_location": "research/player_combat_zero_target_ca30_reroll_gate.cpp",
            "report_path": "build/research/player-combat-zero-target-ca30-reroll-gate-verification.json",
            "verified_cases": 4756,
        },
        {
            "name": "func_8004AFAC CC10 countdown reroll",
            "original_path": "func_8004AFAC player-state 7 FPS-scaled countdown at self+0x2C4 and nonpositive DUN_RandomNumber reroll with r29 bit 0x00100000, from 0x8004CC10 through join 0x8004CCC8",
            "candidate_symbol": "Func8004AFACCC10CountdownReroll",
            "source_location": "research/player_combat_zero_target_cc10_countdown_reroll.cpp",
            "report_path": "build/research/player-combat-zero-target-cc10-countdown-reroll-verification.json",
            "verified_cases": 4588,
        },
        {
            "name": "func_8004AFAC CCC8 player-state status flags",
            "original_path": "func_8004AFAC player float 100.0 and count-zero gate, self+0x8C above 50.0, r29 bit 0x8000 or r28 bit 0x40 status flags, from 0x8004CCC8 through join 0x8004CD38",
            "candidate_symbol": "Func8004AFACCCC8StatusFlags",
            "source_location": "research/player_combat_zero_target_ccc8_status_flags.cpp",
            "report_path": "build/research/player-combat-zero-target-ccc8-status-flags-verification.json",
            "verified_cases": 5323,
        },
        {
            "name": "func_8004AFAC CD38 action flags",
            "original_path": "func_8004AFAC CD38 player gates, IsCarriedObjWeapon, DUN_RandomNumber(0,1000) <= 3 and r29 bit 0x00010000 through join 0x8004CDE8",
            "candidate_symbol": "Func8004AFACCD38ActionFlags",
            "source_location": "research/player_combat_zero_target_cd38_action_flags.cpp",
            "report_path": "build/research/player-combat-zero-target-cd38-action-flags-verification.json",
            "verified_cases": 18000,
        },
        {
            "name": "func_8004AFAC CDE8 stored flag",
            "original_path": "func_8004AFAC self+0x2DC stored flag, player 0x87AE == 0x63 short-circuit, func_8004577C query, 0x2DC clear with r29 bit 0x00020000 and nonzero-query bit 0x00100000 through join 0x8004CE3C",
            "candidate_symbol": "Func8004AFACCDE8StoredFlag",
            "source_location": "research/player_combat_zero_target_cde8_stored_flag.cpp",
            "report_path": "build/research/player-combat-zero-target-cde8-stored-flag-verification.json",
            "verified_cases": 960,
        },
        {
            "name": "func_8004AFAC CE3C target-index timer",
            "original_path": "func_8004AFAC r22 bit-0 gate, signed self+0x48 index re-arm from 0x2E7 and FPS low halfword with mulhwu quotient, positive decrement and nonpositive r29 bit 0x40000000 through join 0x8004CEBC",
            "candidate_symbol": "Func8004AFACCE3CIndexTimer",
            "source_location": "research/player_combat_zero_target_ce3c_index_timer.cpp",
            "report_path": "build/research/player-combat-zero-target-ce3c-index-timer-verification.json",
            "verified_cases": 4648,
        },
        {
            "name": "func_8004AFAC CEBC player countdown",
            "original_path": "func_8004AFAC player byte 0x8740 == 0x2F gate, self+0x58 countdown with DUN(50,100) reroll scaled by FPS/100 and self+0x5A toggle, then halfword decrement through joins 0x8004CF60 and 0x8004D000",
            "candidate_symbol": "Func8004AFACCEBCPlayerCountdown",
            "source_location": "research/player_combat_zero_target_cebc_countdown.cpp",
            "report_path": "build/research/player-combat-zero-target-cebc-countdown-verification.json",
            "verified_cases": 6176,
        },
        {
            "name": "func_8004AFAC D000 frand scale",
            "original_path": "func_8004AFAC self+0x300 gate, r29 bit-0 clear, negative self+0x2CC branch with DUN_frand scaled by FPS*15 plus 0.5, r29 bit 0x40000 and player+0x873C bit 0x800 gate, through join 0x8004D0EC",
            "candidate_symbol": "Func8004AFACD000FrandScale",
            "source_location": "research/player_combat_zero_target_d000_frand_scale.cpp",
            "report_path": "build/research/player-combat-zero-target-d000-frand-scale-verification.json",
            "verified_cases": 14200,
        },
        {
            "name": "func_8004AFAC D0EC countdown switch",
            "original_path": "func_8004AFAC self+0x30C gate, player+0xB383 == 8 halfword countdown with 0x8017F108 flag, and player+0xB383 == 1 query path with property-subtype-2 r29 clears and r28 bit 0x20 through join 0x8004D1D8",
            "candidate_symbol": "Func8004AFACD0ECSwitch",
            "source_location": "research/player_combat_zero_target_d0ec_countdown_switch.cpp",
            "report_path": "build/research/player-combat-zero-target-d0ec-countdown-switch-verification.json",
            "verified_cases": 9450,
        },
        {
            "name": "func_8004AFAC D1D8 countdown bits",
            "original_path": "func_8004AFAC self+0x13A signed countdown decrement and r29 bits 0x100000/0x40/0x80/0x20 store of 20 through join 0x8004D258",
            "candidate_symbol": "Func8004AFACD1D8CountdownBits",
            "source_location": "research/player_combat_zero_target_d1d8_countdown_bits.cpp",
            "report_path": "build/research/player-combat-zero-target-d1d8-countdown-bits-verification.json",
            "verified_cases": 5152,
        },
        {
            "name": "func_8004AFAC D258 query flags",
            "original_path": "func_8004AFAC r29 bit 0x4000 countdown gate storing 1 to self+0x13C, nonzero 0x13C func_8004577C / IsCarriedObjWeapon queries at player+0x8770 setting r29 bits 0x100000, 0x20, 0x80, 0x40, and 0x13C clear through join 0x8004D320",
            "candidate_symbol": "Func8004AFACD258QueryFlags",
            "source_location": "research/player_combat_zero_target_d258_query_flags.cpp",
            "report_path": "build/research/player-combat-zero-target-d258-query-flags-verification.json",
            "verified_cases": 7384,
        },
        {
            "name": "func_8004AFAC D320 special bits",
            "original_path": "func_8004AFAC player halfword +0x873C clear and r29 bit 0x80000 gate clearing r29 bits 0x20, 0x40 and 0x80, from 0x8004D320 through join 0x8004D378",
            "candidate_symbol": "Func8004AFACD320SpecialBits",
            "source_location": "research/player_combat_zero_target_d320_special_bits.cpp",
            "report_path": "build/research/player-combat-zero-target-d320-special-bits-verification.json",
            "verified_cases": 4512,
        },
        {
            "name": "func_8004AFAC D378 magnitude operands",
            "original_path": "func_8004AFAC r21-0x78C4 halfword bit 0x100 clear, MATHS_VectorMagnitude result, r14/stack-gated player and global float subtractions and IsCarriedObjWeapon-selected f30 operand from 0x8004D378 through join 0x8004D3FC",
            "candidate_symbol": "Func8004AFACD378MagnitudeOperands",
            "source_location": "research/player_combat_zero_target_d378_magnitude_operands.cpp",
            "report_path": "build/research/player-combat-zero-target-d378-magnitude-operands-verification.json",
            "verified_cases": 5200,
        },
        {
            "name": "func_8004AFAC cooldown reset and threshold roll",
            "original_path": "func_8004AFAC cooldown reset, random threshold roll, and optional delay clear from 0x8004BCBC through 0x8004BD20",
            "candidate_symbol": "Func8004AFACCooldownResetRollPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-cooldown-reset-roll-verification.json",
            "verified_cases": 4608,
        },
        {
            "name": "func_8004AFAC stored-index route branch",
            "original_path": "func_8004AFAC stored target index check from 0x8004BD20 to 0x8004BD2C or 0x8004C418",
            "candidate_symbol": "Func8004AFACStoredIndexBranchPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-stored-index-branch-verification.json",
            "verified_cases": 256,
        },
        {
            "name": "func_8004AFAC signed percentage counter initialization",
            "original_path": "func_8004AFAC percentage-byte conversion and counter store from 0x8004BD78 through 0x8004BDA0",
            "candidate_symbol": "Func8004AFACInitializeStoredCounterPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-stored-counter-init-verification.json",
            "verified_cases": 384,
        },
        {
            "name": "func_8004AFAC stored-counter zero gate",
            "original_path": "func_8004AFAC counter-zero branch at 0x8004BDA0 to 0x8004BDAC or 0x8004C418",
            "candidate_symbol": "Func8004AFACStoredCounterZeroGatePath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-stored-counter-zero-gate-verification.json",
            "verified_cases": 65536,
        },
        {
            "name": "func_8004AFAC func_8004D7F4 dispatch setup",
            "original_path": "func_8004AFAC live argument register setup from 0x8004BDAC to internal dispatch block 0x8004C2CC, which calls func_8004D7F4",
            "candidate_symbol": "Func8004AFACPrepareD7F4DispatchPath",
            "source_location": "research/player_combat_paths.cpp",
            "report_path": "build/research/player-combat-prepare-d7f4-dispatch-verification.json",
            "verified_cases": 1025,
        },
        {
            "name": "CKitchenSE water animation ping-pong state update",
            "original_path": "Process__10CKitchenSE phase and animation counter update from 0x8006EDB4 through 0x8006EE38",
            "candidate_symbol": "ProcessKitchenWaterAnimationPath",
            "source_location": "research/kitchen_event_paths.cpp",
            "report_path": "build/research/kitchen-water-animation-path-verification.json",
            "verified_cases": 13312,
        },
        {
            "name": "CKitchenSE periodic effect counter gate",
            "original_path": "Process__10CKitchenSE phase/timer increment and 30-tick effect gate from 0x8006EFBC to 0x8006F00C or 0x8006F040",
            "candidate_symbol": "ProcessKitchenPeriodicEffectGatePath",
            "source_location": "research/kitchen_event_paths.cpp",
            "report_path": "build/research/kitchen-periodic-effect-gate-verification.json",
            "verified_cases": 6912,
        },
        {
            "name": "CKitchenSE active-player unfreeze sweep",
            "original_path": "Process__10CKitchenSE freeze-state player scan from 0x8006F260 through continuation 0x8006F2DC",
            "candidate_symbol": "ProcessKitchenUnfreezePlayersPath",
            "source_location": "research/kitchen_thaw_players_path.cpp",
            "report_path": "build/research/kitchen-thaw-players-path-verification.json",
            "verified_cases": 161,
        },
        {
            "name": "CKitchenSE water-mesh cursor and ping-pong update",
            "original_path": "Process__10CKitchenSE three-mesh cursor traversal and row/phase updates from 0x8006EE38 through 0x8006EF3C",
            "candidate_symbol": "ProcessKitchenWaterMeshPath",
            "source_location": "research/kitchen_water_mesh_path.cpp",
            "report_path": "build/research/kitchen-water-mesh-path-verification.json",
            "verified_cases": 576,
        },
        {
            "name": "CKitchenSE geometry row and effect-counter branch",
            "original_path": "Process__10CKitchenSE global geometry gate, cursor row decrement, timer update and effect branch from 0x8006EF3C to 0x8006F00C or 0x8006F040, with scene gate to 0x8006F09C",
            "candidate_symbol": "ProcessKitchenGeometryCounterPath",
            "source_location": "research/kitchen_geometry_counter_path.cpp",
            "report_path": "build/research/kitchen-geometry-counter-path-verification.json",
            "verified_cases": 576,
        },
        {
            "name": "CKitchenSE idle-phase geometry position update",
            "original_path": "Process__10CKitchenSE idle-phase ice/condensation geometry lookups and event XYZ writes from 0x8006F1C4 to continuation 0x8006F260",
            "candidate_symbol": "ProcessKitchenIdleGeometryPath",
            "source_location": "research/kitchen_idle_geometry_path.cpp",
            "report_path": "build/research/kitchen-idle-geometry-path-verification.json",
            "verified_cases": 448,
        },
        {
            "name": "CKitchenSE composed phase-1 randomized geometry dispatch",
            "original_path": "Process__10CKitchenSE reset/phase gate, phase-1 randomized ice and condensation placement or non-phase-1 static geometry position update from 0x8006F09C through 0x8006F260",
            "candidate_symbol": "ProcessKitchenIdleGeometryDispatchPath",
            "source_location": "research/kitchen_idle_geometry_dispatch_path.cpp",
            "report_path": "build/research/kitchen-idle-geometry-dispatch-path-verification.json",
            "verified_cases": 656,
        },
        {
            "name": "CKitchenSE composed geometry prelude and phase 0-4 state dispatch",
            "original_path": "Process__10CKitchenSE geometry reset/position setup, active-player unfreeze scan and phase 0-4 routing through shared exit from 0x8006F09C through 0x8006F674",
            "candidate_symbol": "ProcessKitchenStateDispatchPath",
            "source_location": "research/kitchen_process_state_dispatch_path.cpp",
            "report_path": "build/research/kitchen-process-state-dispatch-path-verification.json",
            "verified_cases": 2048,
        },
        {
            "name": "CKitchenSE idle-to-countdown transition",
            "original_path": "Process__10CKitchenSE idle deadline/global gates, state transition, optional camera point and sound/music setup from 0x8006F314 through exit at 0x8006F674",
            "candidate_symbol": "ProcessKitchenIdleCountdownTransitionPath",
            "source_location": "research/kitchen_idle_countdown_transition.cpp",
            "report_path": "build/research/kitchen-idle-countdown-transition-verification.json",
            "verified_cases": 525,
        },
        {
            "name": "CKitchenSE countdown expiry and freeze-state entry",
            "original_path": "Process__10CKitchenSE countdown decrement, freeze-state transition, effect and optional audio replacement from 0x8006F390 to exit at 0x8006F450/0x8006F674",
            "candidate_symbol": "ProcessKitchenCountdownExpiryPath",
            "source_location": "research/kitchen_countdown_expiry_path.cpp",
            "report_path": "build/research/kitchen-countdown-expiry-path-verification.json",
            "verified_cases": 1324,
        },
        {
            "name": "CKitchenSE freeze-effect scale interpolation",
            "original_path": "Process__10CKitchenSE freeze-effect previous/current scale update and phase-counter route from 0x8006F450 to 0x8006F4D0 or 0x8006F59C",
            "candidate_symbol": "ProcessKitchenFreezeScalePath",
            "source_location": "research/kitchen_freeze_scale_path.cpp",
            "report_path": "build/research/kitchen-freeze-scale-path-verification.json",
            "verified_cases": 1280,
        },
        {
            "name": "CKitchenSE freeze phase-52 player/camera transition",
            "original_path": "Process__10CKitchenSE phase-52 active-player/effect scan, FPS delay selection and optional camera-point removal from 0x8006F4D0 through 0x8006F59C/0x8006F674",
            "candidate_symbol": "ProcessKitchenFreezeCameraTransitionPath",
            "source_location": "research/kitchen_freeze_camera_transition_path.cpp",
            "report_path": "build/research/kitchen-freeze-camera-transition-path-verification.json",
            "verified_cases": 477,
        },
        {
            "name": "CKitchenSE phase-4 timer expiry and phase-3 audio restart",
            "original_path": "Process__10CKitchenSE phase-4 timer decrement, phase-3 return, effect reset and conditional audio restart from 0x8006F600 through 0x8006F674",
            "candidate_symbol": "ProcessKitchenFreezeDelayExpiryPath",
            "source_location": "research/kitchen_freeze_delay_expiry_path.cpp",
            "report_path": "build/research/kitchen-freeze-delay-expiry-path-verification.json",
            "verified_cases": 1039,
        },
        {
            "name": "CKitchenSE phase-3 countdown and randomized deadline rearm",
            "original_path": "Process__10CKitchenSE phase-3 countdown byte decrement, expiry phase clear and FPS-scaled randomized deadline from 0x8006F5BC through 0x8006F5FC",
            "candidate_symbol": "ProcessKitchenFreezeRearmPath",
            "source_location": "research/kitchen_freeze_rearm_path.cpp",
            "report_path": "build/research/kitchen-freeze-rearm-path-verification.json",
            "verified_cases": 2304,
        },
        {
            "name": "CKitchenSE composed freeze-scale phase dispatch",
            "original_path": "Process__10CKitchenSE phase-2 scale interpolation and counter update, routed through phase-52 player/camera transition or phase-26 effect gate from 0x8006F450 through 0x8006F674",
            "candidate_symbol": "ProcessKitchenFreezeDispatchPath",
            "source_location": "research/kitchen_freeze_dispatch_path.cpp",
            "report_path": "build/research/kitchen-freeze-dispatch-path-verification.json",
            "verified_cases": 1280,
        },
        {
            "name": "CKitchenSE composed geometry and periodic effect path",
            "original_path": "Process__10CKitchenSE active-scene geometry cursor traversal, row update, 60-tick counter and 30-/20-tick effect spawns from 0x8006EF3C through 0x8006F09C",
            "candidate_symbol": "ProcessKitchenGeometryEffectPath",
            "source_location": "research/kitchen_geometry_effect_path.cpp",
            "report_path": "build/research/kitchen-geometry-effect-path-verification.json",
            "verified_cases": 570,
        },
        {
            "name": "CKitchenSE complete Process entry composition",
            "original_path": "Process__10CKitchenSE complete entry from 0x8006ED28 through common epilogue at 0x8006F688",
            "candidate_symbol": "Process__10CKitchenSE",
            "source_location": "research/kitchen_process_full_candidate.cpp",
            "report_path": "build/research/kitchen-process-full-candidate-verification.json",
            "verified_cases": 1280,
        },
        {
            "name": "func_800CECA8 callback record flag and value update",
            "original_path": "func_800CECA8 one-record flag normalization, cached-value selection, and snapshot copy from 0x800CECDC through 0x800CEDEC",
            "candidate_symbol": "FrontendWidgetRecordStatePath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-record-state-verification.json",
            "verified_cases": 1348,
        },
        {
            "name": "func_800CECA8 mode-0 base sample interpolation",
            "original_path": "func_800CECA8 mode-0 cached sample writes at 0x800CEE18 through 0x800CEED0",
            "candidate_symbol": "FrontendWidgetMode0BaseSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode0-samples-verification.json",
            "verified_cases": 3224,
        },
        {
            "name": "func_800CECA8 mode-0 additional sample interpolation",
            "original_path": "func_800CECA8 flag-selected cached samples from 0x800CEED0 through 0x800CF068",
            "candidate_symbol": "FrontendWidgetMode0AdditionalSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode0-additional-samples-verification.json",
            "verified_cases": 45568,
        },
        {
            "name": "func_800CECA8 mode-0 bit-1 sample branch",
            "original_path": "func_800CECA8 bit-1 sample triplet or clear-flag branch from 0x800CF068 to 0x800CF130 or 0x800CF9A4",
            "candidate_symbol": "FrontendWidgetMode0FlaggedSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode0-flagged-samples-verification.json",
            "verified_cases": 7552,
        },
        {
            "name": "func_800CECA8 mode-0 base-adjusted sample triplet",
            "original_path": "func_800CECA8 bit-1-clear sample values from 0x800CF130 through join 0x800CF9A4",
            "candidate_symbol": "FrontendWidgetMode0UnflaggedSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode0-unflagged-samples-verification.json",
            "verified_cases": 14464,
        },
        {
            "name": "func_800CECA8 next-mode base sample triplet",
            "original_path": "func_800CECA8 next-mode cached sample writes at 0x800CF204 through 0x800CF2CC",
            "candidate_symbol": "FrontendWidgetMode1BaseSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode1-base-samples-verification.json",
            "verified_cases": 40464,
        },
        {
            "name": "func_800CECA8 next-mode bit-0 sample branch",
            "original_path": "func_800CECA8 next-mode bit-0 samples and alternate branch from 0x800CF2CC to 0x800CF3A4 or 0x800CF484",
            "candidate_symbol": "FrontendWidgetMode1FlaggedSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode1-flagged-samples-verification.json",
            "verified_cases": 87040,
        },
        {
            "name": "func_800CECA8 next-mode alternate sample triplet",
            "original_path": "func_800CECA8 next-mode alternate samples at 0x800CF3A4 through join 0x800CF484",
            "candidate_symbol": "FrontendWidgetMode1UnflaggedSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode1-unflagged-samples-verification.json",
            "verified_cases": 24832,
        },
        {
            "name": "func_800CECA8 next-mode bit-1 final sample branch",
            "original_path": "func_800CECA8 next-mode bit-1 sample triplet or alternate branch from 0x800CF484 to 0x800CF55C or 0x800CF9A4",
            "candidate_symbol": "FrontendWidgetMode1FlaggedFinalSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode1-flagged-final-samples-verification.json",
            "verified_cases": 87040,
        },
        {
            "name": "func_800CECA8 next-mode base-adjusted final samples",
            "original_path": "func_800CECA8 next-mode base-adjusted sample triplet from 0x800CF55C through join 0x800CF9A4",
            "candidate_symbol": "FrontendWidgetMode1UnflaggedFinalSamplesPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode1-unflagged-final-samples-verification.json",
            "verified_cases": 24832,
        },
        {
            "name": "func_800CECA8 pending cached-sample commit and delta",
            "original_path": "func_800CECA8 common pending sample write, scaled delta and flag update from 0x800CF9A4 through 0x800CFA00",
            "candidate_symbol": "FrontendWidgetCommitPendingSamplePath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-pending-sample-commit-verification.json",
            "verified_cases": 2336,
        },
        {
            "name": "func_800CECA8 consumer sample conversion and event bits",
            "original_path": "func_800CECA8 nine cached sample conversions and event-bit accumulation from 0x800CFA00 to 0x800CFCA0",
            "candidate_symbol": "FrontendWidgetConvertSamplePairsPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-sample-conversion-verification.json",
            "verified_cases": 4496,
        },
        {
            "name": "func_800CECA8 callback-record loop back edge",
            "original_path": "func_800CECA8 record cursor stride and CTR loop branch from 0x800CFCA0 to 0x800CECDC or 0x800CFCA8",
            "candidate_symbol": "FrontendWidgetRecordLoopBackEdgePath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-record-loop-edge-verification.json",
            "verified_cases": 645,
        },
        {
            "name": "func_800CECA8 post-loop stream-volume ramp",
            "original_path": "func_800CECA8 global stream-volume selector adjustment and stereo AI volume writes from 0x800CFCA8 through 0x800CFD10",
            "candidate_symbol": "FrontendWidgetStreamVolumeRampPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-stream-volume-ramp-verification.json",
            "verified_cases": 5120,
        },
        {
            "name": "func_800CECA8 per-record mode dispatch",
            "original_path": "func_800CECA8 record-flag and signed mode dispatch from 0x800CEDEC through selected sample-processing joins",
            "candidate_symbol": "FrontendWidgetModeDispatchPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-mode-dispatch-verification.json",
            "verified_cases": 2285,
        },
        {
            "name": "func_800CECA8 active-record gate",
            "original_path": "func_800CECA8 per-record active-pointer check and inactive-slot skip from 0x800CECDC through 0x800CECF0 or 0x800CFCA0",
            "candidate_symbol": "FrontendWidgetRecordActiveGatePath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-record-active-gate-verification.json",
            "verified_cases": 2053,
        },
        {
            "name": "func_800CECA8 64-slot loop entry setup",
            "original_path": "func_800CECA8 stack frame, 64-count CTR, record/table cursors, and loop constants from 0x800CECA8 through 0x800CECDC",
            "candidate_symbol": "FrontendWidgetLoopEntryPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-loop-entry-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "func_800CECA8 complete all-inactive 64-slot loop path",
            "original_path": "func_800CECA8 full routine from entry through 64 inactive-slot iterations, post-loop volume ramp, and return",
            "candidate_symbol": "FrontendWidgetAllInactive64SlotPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-all-inactive-loop-verification.json",
            "verified_cases": 4096,
        },
        {
            "name": "func_800CECA8 one active mode-0 record whole-routine path",
            "original_path": "func_800CECA8 full 64-slot loop and return with one active mode-0 record at any slot among inactive records",
            "candidate_symbol": "FrontendWidgetOneMode0ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-one-mode0-active-record-verification.json",
            "verified_cases": 1152,
        },
        {
            "name": "func_800CECA8 multiple active mode-0 records whole-routine path scenarios",
            "original_path": "func_800CECA8 full 64-slot loop and return with 2, 4, 8, or 64 active mode-0 records, including distinct and aliased consumer buffers",
            "candidate_symbol": "FrontendWidgetOneMode0ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-multiple-mode0-active-records-verification.json",
            "verified_cases": 140,
        },
        {
            "name": "func_800CECA8 multiple active mode-1/2/3 records whole-routine path scenarios",
            "original_path": "func_800CECA8 full 64-slot loop and return with 2, 4, 8, or 64 active records under each global mode 1, 2, and 3, including distinct and aliased consumer buffers",
            "candidate_symbol": "FrontendWidgetOneMode1ActiveRecordPath and FrontendWidgetOneMode3ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-multiple-mode123-active-records-verification.json",
            "verified_cases": 420,
        },
        {
            "name": "func_800CECA8 one active mode-1 record whole-routine path",
            "original_path": "func_800CECA8 full 64-slot loop and return with one active mode-1 record at any slot among inactive records",
            "candidate_symbol": "FrontendWidgetOneMode1ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-one-mode1-active-record-verification.json",
            "verified_cases": 1152,
        },
        {
            "name": "func_800CECA8 one active mode-2 record whole-routine path",
            "original_path": "func_800CECA8 full 64-slot loop and return with one active mode-2 record at any slot; mode 2 follows the shared 0x800CF204 mode-1 sample branch",
            "candidate_symbol": "FrontendWidgetOneMode1ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-one-mode2-active-record-verification.json",
            "verified_cases": 1152,
        },
        {
            "name": "func_800CECA8 one active mode-3 record whole-routine path",
            "original_path": "func_800CECA8 full 64-slot loop and return with one active mode-3 record at any slot; includes mode-3 sample formulas and event bit",
            "candidate_symbol": "FrontendWidgetOneMode3ActiveRecordPath",
            "source_location": "research/frontend_record_paths.cpp",
            "report_path": "build/research/frontend-widget-one-mode3-active-record-verification.json",
            "verified_cases": 1152,
        },
        {
            "name": "audio reader unsupported-mode early return",
            "original_path": "func_8007D2FC mode dispatch from 0x8007D2FC through early return at 0x8007D3BC",
            "candidate_symbol": "AudioReaderUnsupportedModePath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-unsupported-mode-path-verification.json",
            "verified_cases": 512,
        },
        {
            "name": "audio reader mode-2/mode-3 setup",
            "original_path": "func_8007D2FC accepted modes 2/3 from 0x8007D3C0 through setup return 0x8007D548",
            "candidate_symbol": "AudioReaderSupportedModeSetupPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-supported-mode-setup-verification.json",
            "verified_cases": 108,
        },
        {
            "name": "audio reader count/read/dispatch and error paths",
            "original_path": "func_8007D2FC count/read/dispatch loop 0x8007D560 through dispatch join 0x8007D63C for empty opcodes, read-status errors, and invalid opcodes",
            "candidate_symbol": "AudioReaderCommandReadDispatchPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-command-dispatch-path-verification.json",
            "verified_cases": 50,
        },
        {
            "name": "audio reader opcode-1/2 payload handlers",
            "original_path": "func_8007D2FC payload handlers 0x8007D6B8 and 0x8007D6F8 through submit callback return",
            "candidate_symbol": "AudioReaderOpcode1CopySendPath / AudioReaderOpcode2CopySendPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-payload-handlers-verification.json",
            "verified_cases": 224,
        },
        {
            "name": "audio reader opcode-3/4 ARAM/cache paths",
            "original_path": "func_8007D2FC opcode handlers 0x8007D748 and 0x8007D7E4 through submit callback",
            "candidate_symbol": "AudioReaderOpcode3CopyFlushPath / AudioReaderOpcode4CopySubmitPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp; research/audio_copy_adapter_candidates.cpp",
            "report_path": "build/research/audio-reader-aram-cache-paths-verification.json",
            "verified_cases": 176,
        },
        {
            "name": "audio reader opcode-6 double-submit path",
            "original_path": "func_8007D2FC opcode handler 0x8007D678 through completion-flag clear at 0x8007D6B4",
            "candidate_symbol": "AudioReaderOpcode6DoubleSubmitPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-opcode6-verification.json",
            "verified_cases": 9,
        },
        {
            "name": "audio reader opcode-5 restore preamble path",
            "original_path": "opcode-5 local restore entry 0x8007DCB4 through helper calls at 0x8007DCD8, stopping before saved-register restore and RFI",
            "candidate_symbol": "AudioReaderRestorePreamblePath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-restore-preamble-verification.json",
            "verified_cases": 5,
        },
        {
            "name": "audio reader opcode-8 status serialization path",
            "original_path": "func_8007D2FC opcode-8 handler 0x8007D8D4 through submit and return/dispatcher branch",
            "candidate_symbol": "AudioReaderOpcode8StatusPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-opcode8-status-verification.json",
            "verified_cases": 3,
        },
        {
            "name": "audio reader opcode-11 linked-record path",
            "original_path": "func_8007D2FC opcode-11 record serializer 0x8007D91C through submit and return/dispatcher branch",
            "candidate_symbol": "AudioReaderOpcode11RecordPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-opcode11-records-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "audio reader opcode-12 nested-record path",
            "original_path": "func_8007D2FC opcode-12 serializer 0x8007D9BC through submit and return/dispatcher branch",
            "candidate_symbol": "AudioReaderOpcode12RecordsPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-opcode12-records-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "audio reader opcode-14 stop preamble path",
            "original_path": "func_8007D2FC opcode-14 stop sequence 0x8007DC84 through opcode-5 restore entry",
            "candidate_symbol": "AudioReaderOpcode14StopPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-reader-opcode14-stop-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "audio context FPU and paired-single restore path",
            "original_path": "func_8007DF10 entry 0x8007DF10 through FPR restore at 0x8007E088, before global synchronization tail",
            "candidate_symbol": "AudioReaderFloatRestorePath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-float-restore-path-verification.json",
            "verified_cases": 12,
        },
        {
            "name": "audio context global synchronization and callback path",
            "original_path": "func_8007DF10 global pointer synchronization/callback tail 0x8007E08C through return at 0x8007E0CC",
            "candidate_symbol": "AudioReaderFloatSyncTailPath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-float-sync-tail-path-verification.json",
            "verified_cases": 4,
        },
        {
            "name": "audio floating-point context save helper path",
            "original_path": "func_8007EC8C complete floating-point and HID2-gated paired-single context save helper",
            "candidate_symbol": "AudioReaderFloatContextSavePath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-float-context-save-verification.json",
            "verified_cases": 12,
        },
        {
            "name": "audio floating-point context restore helper path",
            "original_path": "func_8007EB64 complete flag-gated floating-point and HID2-gated paired-single context restore helper",
            "candidate_symbol": "AudioReaderFloatContextRestorePath",
            "source_location": "research/audio_stream_helpers_candidates.cpp",
            "report_path": "build/research/audio-float-context-restore-verification.json",
            "verified_cases": 16,
        },
        {
            "name": "CEnvironment renderer ordinary and status-5 event paths",
            "original_path": "RenderObjects__12CEnvironment entry 0x80033568 through ordinary statuses 1/2/3/4/6/7/9/11 and status-5 event geometry at each possible slot, through lighting reset at 0x8003407C",
            "candidate_symbol": "RenderObjectsVerifiedPaths",
            "source_location": "research/environment_render_paths.cpp",
            "report_path": "build/research/environment-render-paths-verification.json",
            "verified_cases": 450,
        },
        {
            "name": "CEnvironment inactive and state-1 object processing",
            "original_path": "func_80031FBC full 50-entry object loop at 0x80031FBC, restricted to states 0 and 1",
            "candidate_symbol": "Func80031FBCInactiveAndState1Path",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-process-paths-verification.json",
            "verified_cases": 2312,
        },
        {
            "name": "CEnvironment state-4 interval transition",
            "original_path": "func_80031FBC full 50-entry loop, state-4 timer increment and transition when timer exceeds the global interval",
            "candidate_symbol": "Func80031FBCState4IntervalTransitionPath",
            "source_location": "research/environment_state4_path.cpp",
            "report_path": "build/research/environment-state4-interval-path-verification.json",
            "verified_cases": 2676,
        },
        {
            "name": "CEnvironment state-9 timed object deactivation",
            "original_path": "func_80031FBC full 50-entry loop; increment state-9 byte counter, call DeactivateObject only when the result equals 0x14, then clear each entry's auxiliary word",
            "candidate_symbol": "Func80031FBCState9DeactivatePath",
            "source_location": "research/environment_state9_path.cpp",
            "report_path": "build/research/environment-state9-deactivate-path-verification.json",
            "verified_cases": 1794,
        },
        {
            "name": "CEnvironment state-10/11 motion, clamp, and timed deactivation",
            "original_path": "func_80031FBC full 50-entry loop; decrement counters for states 10/11, deactivate at zero, move state 10, and leave state 11 stationary",
            "candidate_symbol": "Func80031FBCState10And11MotionPath",
            "source_location": "research/environment_state10_11_path.cpp",
            "report_path": "build/research/environment-state10-11-motion-path-verification.json",
            "verified_cases": 1492,
        },
        {
            "name": "CEnvironment state-8/13 timed component updates",
            "original_path": "func_80031FBC full 50-entry loop; decrement state-8/13 timer, select component count by state, update six component arrays, clamp first accumulator, and deactivate at zero",
            "candidate_symbol": "Func80031FBCState8And13ComponentsPath",
            "source_location": "research/environment_state8_13_path.cpp",
            "report_path": "build/research/environment-state8-13-components-path-verification.json",
            "verified_cases": 4576,
        },
        {
            "name": "CEnvironment state-5 non-bomb classifier path",
            "original_path": "func_80031FBC full 50-entry loop; for state-5 objects, call IsObjectABomb and follow its false-result branch into the common auxiliary clear",
            "candidate_symbol": "Func80031FBCState5NonBombPath",
            "source_location": "research/environment_state5_nonbomb_path.cpp",
            "report_path": "build/research/environment-state5-nonbomb-path-verification.json",
            "verified_cases": 614,
        },
        {
            "name": "CEnvironment state-5 bomb active timer/audio path",
            "original_path": "func_80031FBC full 50-entry loop; when IsObjectABomb is true and the 32-bit timer is nonzero, dispatch timer-derived audio and decrement the timer",
            "candidate_symbol": "Func80031FBCState5BombTimerPath",
            "source_location": "research/environment_state5_bomb_timer_path.cpp",
            "report_path": "build/research/environment-state5-bomb-timer-path-verification.json",
            "verified_cases": 2376,
        },
        {
            "name": "CEnvironment state-5 timer-zero initial bomb effect dispatch",
            "original_path": "func_80031FBC state-5 timer-zero branch from 0x80032610 through the initial 0x8004DFCC effect-spawn call; selects arena/context and owner subtype parameter",
            "candidate_symbol": "Func80031FBCState5BombZeroInitialEffect",
            "source_location": "research/environment_state5_bomb_zero_effect.cpp",
            "report_path": "build/research/environment-state5-bomb-zero-effect-verification.json",
            "verified_cases": 62,
        },
        {
            "name": "CEnvironment state-5 timer-zero empty-player continuation",
            "original_path": "func_80031FBC state-5 timer-zero continuation at 0x80032690: effect-sound dispatch, state-8 transition, and zero-player-count roster-scan bypass",
            "candidate_symbol": "Func80031FBCState5BombZeroNoPlayers",
            "source_location": "research/environment_state5_bomb_zero_no_players.cpp",
            "report_path": "build/research/environment-state5-bomb-zero-no-players-verification.json",
            "verified_cases": 84,
        },
        {
            "name": "CEnvironment state-5 timer-zero player roster scan",
            "original_path": "func_80031FBC state-5 timer-zero continuation at 0x80032690 through sound, state-8 transition, eligible-player effect dispatch, and common-tail join; roster counts 0-4",
            "candidate_symbol": "Func80031FBCState5BombZeroRosterScan",
            "source_location": "research/environment_state5_bomb_zero_roster_scan.cpp",
            "report_path": "build/research/environment-state5-bomb-zero-roster-scan-verification.json",
            "verified_cases": 136,
        },
        {
            "name": "CEnvironment state-6 vector axis offset path",
            "original_path": "func_80031FBC state-6 transform segment 0x80032768-0x80032890: decode subobject axis/direction flags, offset selected vector component, and zero other components",
            "candidate_symbol": "Func80031FBCState6VectorOffset",
            "source_location": "research/environment_state6_vector_offset.cpp",
            "report_path": "build/research/environment-state6-vector-offset-verification.json",
            "verified_cases": 1024,
        },
        {
            "name": "CEnvironment state-6 subtype-2 collision setup path",
            "original_path": "func_80031FBC state-6 subtype-2 branch at 0x8003293C through collision helper call 0x8002C414; timer/counter/velocity preparation and stack input descriptor",
            "candidate_symbol": "Func80031FBCState6Subtype2CollisionSetup",
            "source_location": "research/environment_state6_subtype2_collision_setup.cpp",
            "report_path": "build/research/environment-state6-subtype2-collision-setup-verification.json",
            "verified_cases": 324,
        },
        {
            "name": "CEnvironment state-6 no-collision settle path",
            "original_path": "func_80031FBC state-6 subtype-2 no-collision path from 0x80032A14 through common tail when secondary timer flag is clear and subobject state is not 8",
            "candidate_symbol": "Func80031FBCState6NoCollisionSettle",
            "source_location": "research/environment_state6_no_collision_settle.cpp",
            "report_path": "build/research/environment-state6-no-collision-settle-verification.json",
            "verified_cases": 1454,
        },
        {
            "name": "CEnvironment state-2 non-threshold counter update",
            "original_path": "func_80031FBC full 50-entry loop, one state-2 object with incremented counter not 0x14 or 0x46; other objects state 0",
            "candidate_symbol": "Func80031FBCState2CounterPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state2-counter-path-verification.json",
            "verified_cases": 1618,
        },
        {
            "name": "CEnvironment state-3 timed subtype-1 transition",
            "original_path": "func_80031FBC full 50-entry loop, one state-3/subtype-1 object and 49 state-0 objects",
            "candidate_symbol": "Func80031FBCState3TimedTransitionPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-timed-transition-path-verification.json",
            "verified_cases": 1018,
        },
        {
            "name": "CEnvironment state-3 bomb-classification timer path",
            "original_path": "func_80031FBC full 50-entry loop, one state-3/subtype-0 object; verified IsObjectABomb dependency",
            "candidate_symbol": "Func80031FBCState3BombCasePath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-bomb-case-path-verification.json",
            "verified_cases": 1586,
        },
        {
            "name": "CEnvironment state-2 threshold-70 transition outside effect arenas",
            "original_path": "func_80031FBC full 50-entry loop; state-2 counter 0x45 to 0x46, arena not 0/1/8",
            "candidate_symbol": "Func80031FBCState2Threshold70Path",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state2-threshold70-path-verification.json",
            "verified_cases": 431,
        },
        {
            "name": "CEnvironment state-2 threshold-20 effect dispatch",
            "original_path": "func_80031FBC full 50-entry loop; state-2 counter 0x13 to 0x14, object+0x70 selects effect variant",
            "candidate_symbol": "Func80031FBCState2Threshold20Path",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state2-threshold20-path-verification.json",
            "verified_cases": 456,
        },
        {
            "name": "CEnvironment state-2 threshold-70 special-arena dispatch",
            "original_path": "func_80031FBC full 50-entry loop; counter 0x45 to 0x46 and arenas 0/1/8 subtype effect branches",
            "candidate_symbol": "Func80031FBCState2Threshold70AllArenasPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state2-threshold70-all-arenas-verification.json",
            "verified_cases": 1330,
        },
        {
            "name": "CEnvironment state-3 subtype-2 empty-list timer path",
            "original_path": "func_80031FBC state-3/subtype-2 with zero scan entries and one active object",
            "candidate_symbol": "Func80031FBCState3Subtype2EmptyListPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-subtype2-empty-list-verification.json",
            "verified_cases": 1060,
        },
        {
            "name": "CEnvironment state-3 subtype-2 player selection prefix",
            "original_path": "func_80031FBC scan from 0x8003237C through winner-selection join 0x80032498",
            "candidate_symbol": "Func80031FBCState3Subtype2SelectPlayerPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-subtype2-selection-verification.json",
            "verified_cases": 812,
        },
        {
            "name": "CEnvironment state-3 subtype-2 selected pickup and mine dispatch",
            "original_path": "func_80031FBC state-3/subtype-2 scan through selected kind-5, kind-6 or kind-8 dispatch and common cleanup",
            "candidate_symbol": "Func80031FBCState3Subtype2PostSelectionPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-subtype2-dispatch-verification.json",
            "verified_cases": 478,
        },
        {
            "name": "CEnvironment state-3 subtype-2 no-selection timer path",
            "original_path": "func_80031FBC no selected player, subtype-2 owner check, timer threshold and state-9 transition",
            "candidate_symbol": "Func80031FBCState3Subtype2NoSelectionPath",
            "source_location": "research/environment_process_paths.cpp",
            "report_path": "build/research/environment-state3-subtype2-no-selection-verification.json",
            "verified_cases": 1060,
        },
    ]
    result = []
    for spec in specs:
        report_path = ROOT / spec["report_path"]
        report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
        hashes = report.get("source_sha256", {})
        current_sources = bool(hashes) and all(
            (ROOT / path).is_file() and
            hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
            for path, digest in hashes.items())
        elf_path = ROOT / report.get("elf_path", "")
        current_elf = (bool(report.get("elf_sha256")) and elf_path.is_file() and
                       hashlib.sha256(elf_path.read_bytes()).hexdigest() == report.get("elf_sha256"))
        report_is_current = (report.get("status") == "passed" and
                             report.get("dol_sha1") == current_dol_sha1 and
                             current_sources and current_elf)
        result.append({
            **spec,
            "status": "verified_path_segment" if report_is_current else "unverified_path_segment",
            "report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest() if report_path.exists() else None,
            "dol_sha1": report.get("dol_sha1"),
            "function_inventory_credit": False,
            "byte_coverage_credit": 0,
            "scope": report.get("scope", "No current passing hash-bound report") if report_is_current else "No current passing hash-bound report",
        })
    return result

def generate_markdown(m):
    s = m["summary"]
    sub = m["subsystems"]
    lines = [
        "# Tom and Jerry: War of the Whiskers Ã¢â‚¬â€ Whole-Game Decompilation Progress",
        "",
        "## Target Executable",
        f"- **Game ID**: `GTJE5L` Revision 0 (GameCube NTSC-U)",
        f"- **DOL SHA-1**: `{m['dol_sha1']}`",
        f"- **Total Image Size**: `{m['dol_size']:,}` bytes",
        f"- **Total Code (.init + .text)**: `{m['total_dol_code_bytes']:,}` bytes (`0x{m['total_dol_code_bytes']:x}`)",
        f"- **Total Initialized Data (.ctors + .rodata + .data + .sdata + .sdata2)**: `{m['total_dol_data_bytes']:,}` bytes",
        f"- **Total BSS (.bss)**: `{m['total_dol_bss_bytes']:,}` bytes",
        f"- **Original-Source Candidate Build**: `{m['original_source_build']['status']}`; `{m['original_source_build']['source_count']}` source modules; relocatable object, not a matching DOL",
        "",
        "## Dual-Track Progress Summary",
        "",
        "| Completion Axis | Metric | Count / Coverage | Status | Notes |",
        "| :--- | :--- | :--- | :--- | :--- |",
        f"| **Axis B: Readable C/C++ (Game Code)** | Byte Coverage | **{s['reconstructed_verified_game_bytes']:,} / {m['game_specific_code_bytes']:,} bytes ({s['reconstructed_verified_game_code_pct']:.2f}%)** | **Verified** | Differential Unicorn tests (0 mismatches) |",
        f"| **Axis B: Readable C/C++ (Total Code)** | Byte Coverage | **{s['reconstructed_verified_bytes']:,} / {m['total_dol_code_bytes']:,} bytes ({s['reconstructed_verified_total_code_pct']:.2f}%)** | **Verified** | Verified against original PowerPC instructions |",
        f"| **Axis B: Verified Functions** | Routine Count | **{s['reconstructed_verified_count']} / {s['total_functions']} functions** | **Verified** | Across current verification suites |",
        f"| **Axis B: Candidate Source / Unverified** | Routine Count | **{s['reconstructed_unverified_count']} functions ({s['reconstructed_unverified_bytes']:,} bytes)** | In Progress | Includes unfinished, failing, or untested candidate routines; not completion credit |",
        f"| **Axis B: Source Stubs / Drafts** | Routine Count | **{s['source_stub_draft_count']} functions ({s['source_stub_draft_bytes']:,} bytes)** | In Progress | Source stubs needing recovery and test |",
        f"| **Remaining Assembly** | Routines Cataloged | **{s['assembly_fallback_count']} functions ({s['assembly_fallback_bytes']:,} bytes)** | Tracked | Assembly fallbacks in `asm/*.s` |",
        f"| **Platform / SDK / Runtime** | Code Bytes | **{s['sdk_middleware_count']} functions ({s['sdk_middleware_bytes']:,} bytes)** | Cataloged | DVD, VI, Pad, AI, AR, GX, MSL runtime |",
        f"| **Axis A: Instruction Matching Rebuild** | Matching Hash | `UNFINISHED` | Incomplete | Source recovery, original layout integration and legacy compiler matching remain |",
        "",
        "## Subsystem Breakdown",
        "",
        "| Subsystem | Total Functions | Total Code Bytes | Verified Functions | Verified Bytes | Verified % | Assembly Fallbacks |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for subsys_name, data in sorted(sub.items()):
        pct = (data["verified_bytes"] / data["total_bytes"] * 100.0) if data["total_bytes"] > 0 else 0.0
        lines.append(
            f"| `{subsys_name}` | {data['total_functions']} | {data['total_bytes']:,} B | "
            f"{data['verified_functions']} | {data['verified_bytes']:,} B | "
            f"{pct:.1f}% | {data['assembly_functions']} |"
        )

    lines.extend([
        "",
        "## Verified Path-Level Recovery (Excluded from Function and Byte Totals)",
        "",
        "These bounded execution paths are compiled as readable C++ and differentially exercised against the pristine DOL. They do not replace their parent routines and add no function-count or byte-coverage credit.",
        "",
        "| Path | Original Execution Window | Candidate | Cases | Status | Evidence |",
        "| :--- | :--- | :--- | ---: | :--- | :--- |",
    ])
    for path in m.get("path_level_recovery", []):
        lines.append(
            f"| `{path['name']}` | `{path['original_path']}` | `{path['candidate_symbol']}` | "
            f"{path['verified_cases']} | `{path['status']}` | `{path['report_path']}` |"
        )

    lines.extend([
        "",
        "## Verified Function Inventory (Sample / Highlights)",
        "",
        "| Address | Recovered Symbol / Routine | Subsystem | Size (B) | Verification Suite | Source / Candidate |",
        "| :--- | :--- | :--- | :---: | :--- | :--- |",
    ])

    for f in m["functions"]:
        if f["status"] == "RECONSTRUCTED_VERIFIED":
            suite = f["verification"].get("suite", "unknown")
            calls = f["verification"].get("calls", 0)
            lines.append(
                f"| `{f['address_hex']}` | [`{f['recovered_name']}`](#) | `{f['subsystem']}` | "
                f"{f['size']} | `{suite}` ({calls:,} calls) | `{f['candidate_location'] or f['source_location']}` |"
            )

    lines.extend([
        "",
        "## Toolchain Audit & External Blockers",
        "",
        "1. **Legacy Toolchain (Makefile)**:",
        "   - Targets `ngccc.exe` (ProDG 1.2.2.33), `compiler/mwldeppc.exe` (Metrowerks CW), `powerpc-eabi-as` (devkitPPC).",
        "   - **Audit Result**: Current `Get-Command` probe found `ngccc.exe`, `mwldeppc.exe`, `mwldppc.exe`, `powerpc-eabi-gcc.exe`, and `powerpc-eabi-ld.exe` were not on PATH; this probe did not search every local installation directory.",
        "   - **Blocker**: Full instruction-matching DOL remains unproven. Exact legacy compiler/linker availability and compatibility are unresolved; modern Zig/LLD artifacts do not establish a matching rebuild.",
        "",
        "2. **Active Modern Toolchain (Zig + LLD + Unicorn)**:",
        "   - **Zig**: `0.15.2` (compiles C++ to `powerpc-freestanding-none` ELF).",
        "   - **LLD**: `AMD LLD 23.0.0` (links `elf32ppc` with research linker scripts).",
        "   - **Unicorn**: `2.1.4` (PowerPC 32-bit big-endian execution harness).",
        "   - **Reproducible Verification**: `python tools/verify_collision.py`, `python tools/verify_events.py`, `python tools/verify_rng.py`, `python tools/verify_asset_paths.py`.",
        "",
        "## Next Steps & Continuation Plan",
        "1. **Gameplay verification**: Repair the expanded environment batch and replace patched-body/early-exit-only evidence with stronger per-function comparisons.",
        "2. **Remaining recovery**: Recover unresolved assembly routines and validate the existing player/combat/environment drafts.",
        "3. **Integration**: Wire verified C++ routines into baseline `src/` modules and complete data, layout and linking for a whole-game rebuild. See `research/MERGED_DECOMP_PROGRESS.md` for the current reconciliation audit.",
    ])

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    m = build_inventory()
    out_json = ROOT / "research/FULL_GAME_PROGRESS.json"
    out_json.write_text(json.dumps(m, indent=2), encoding="utf-8")
    print(f"Wrote {out_json} ({len(m['functions'])} functions)")

    out_md = ROOT / "research/FULL_GAME_PROGRESS.md"
    md_content = generate_markdown(m)
    out_md.write_text(md_content, encoding="utf-8")
    print(f"Wrote {out_md}")

    print(f"Total functions: {m['summary']['total_functions']}")
    print(f"Verified: {m['summary']['reconstructed_verified_count']} functions ({m['summary']['reconstructed_verified_bytes']:,} bytes, {m['summary']['reconstructed_verified_game_code_pct']:.2f}% of game code)")
    print(f"SDK / Runtime: {m['summary']['sdk_middleware_count']} functions ({m['summary']['sdk_middleware_bytes']:,} bytes)")
    print(f"Assembly fallback: {m['summary']['assembly_fallback_count']} functions ({m['summary']['assembly_fallback_bytes']:,} bytes)")

