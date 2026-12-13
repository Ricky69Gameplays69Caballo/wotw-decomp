import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from dol import Dol
from elftools.elf.elffile import ELFFile
from unicorn import (Uc, UcError, UC_ARCH_PPC, UC_MODE_32, UC_MODE_BIG_ENDIAN,
                     UC_HOOK_CODE, UC_HOOK_MEM_INVALID)
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
    UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
)

ROOT = Path(__file__).resolve().parents[1]
STOP, STACK = 0x81FFFF00, 0x81FFF000

VERIFICATION_INPUTS = (
    "research/player_candidates.cpp",
    "research/environment_candidates.cpp",
    "research/environment_batch08_candidates.cpp",
    "research/player.ld",
    "research/collision_layout.h",
    "research/player_layout.h",
    "include/classes.h",
    "include/types.h",
    "tools/verify_player.py",
    "tools/build_player_verification.py",
    "tools/ppc_harness.py",
    "tools/dol.py",
    "tools/player_verification_spans.json",
)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


PLAYER_FUNCTION_SPANS = json.loads(
    (ROOT / "tools/player_verification_spans.json").read_text(encoding="utf-8"))

FUNCTIONS = {
    "ResetPowerup__12CPlayerStats": (0x80047E10, None),
    "func_80044A54": (0x80044A54, None),
    "func_800621A4": (0x800621A4, None),
    "Render__4COSD": (0x80065950, None),
    "func_80061ACC": (0x80061ACC, None),
    "func_8006093C": (0x8006093C, None),
    "func_800612E4": (0x800612E4, None),
    "func_800D0144": (0x800D0144, None),
    "OSD_EventHandler__FUiUiUi": (0x8005F00C, None),
    "RenderHead2__4COSDUc": (0x80064C18, None),
    "func_800488A4": (0x800488A4, None),
    "TestLevelSpecificCollision__10CKitchenSEP10COL_SPHEREP5Vec3F": (0x8006E96C, "gpr"),
    "LoadAndInitialiseData__10CKitchenSE": (0x8006E1BC, None),
    "func_80068190": (0x80068190, None),
    "func_80068674": (0x80068674, None),
    "func_80068A18": (0x80068A18, None),
    "ProcessBouncingText__4COSD": (0x8005FCBC, None),
    "ProcessInputToGetNewAnim__11CPlayerAnimUlUc": (0x800394BC, None),
    "ComputeFadeLevels__4COSDUc": (0x80060344, None),
    "InitialisePauseMenu__4COSDUc": (0x80063178, None),
    "RenderHead1__4COSDUc": (0x80064840, None),
    "RenderWeaponPowerUp__4COSDUc": (0x8006512C, None),
    "AnticipateHit__11CPlayerAnimf": (0x80035298, None),
    "DecharOnCorrectFrame__11CPlayerAnim": (0x80035380, None),
    "IsThrowAnimReadyToReleaseObject__11CPlayerAnim": (0x80036964, "gpr"),
    "IsCurrentAttackKicking__11CPlayerAnim": (0x80036A04, "gpr"),
    "SetCurrentAttackType__11CPlayerAnim": (0x80036A24, None),
    "UpdateRotateToFaceOtherPlayer__11CPlayerAnim": (0x80037BF4, None),
    "SpinByAngle__11CPlayerAnimf": (0x80037CE0, None),
    "StartRotationToFaceOtherPlayer__11CPlayerAnimf": (0x80037D40, None),
    "StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff": (0x80037D78, None),
    "StartRotationToFaceAngle__11CPlayerAnimf": (0x80037E0C, None),
    "IsOtherPlayerGrabable__11CPlayerAnim": (0x8003B7FC, "gpr"),
    "IsPlayerInvulnerable__11CPlayerAnimb": (0x8003C0AC, "gpr"),
    "TurnOnOffSkeletonGeometry__11CPlayerAnimb": (0x8003C168, None),
    "StopAudioDueToAnimation__11CPlayerAnim": (0x8003C1A8, None),
    "StartRobotcatIdleSound__11CPlayerAnim": (0x8003C210, None),
    "StopRobotcatIdleSound__11CPlayerAnim": (0x8003C29C, None),
    "func_8003C2F4": (0x8003C2F4, None),
    "func_8003C364": (0x8003C364, None),
    "func_8003C3B4": (0x8003C3B4, None),
    "Initialise__14CPlyrCollisionP15PLYR_BASIC_INFO": (0x8003C3E0, None),
    "func_8003C460": (0x8003C460, None),
    "Initialise__10CPlayerHatUcUc": (0x8003D2C4, None),
    "Reset__10CPlayerHat": (0x8003D3B4, None),
    "KnockOff__10CPlayerHat": (0x8003D410, None),
    "Reset__12CPlayerLightUc": (0x8003E364, None),
    "StartDirectionalEffectLight__12CPlayerLightP5Vec3FT1": (0x8003E86C, None),
    "StopDirectionalEffectLight__12CPlayerLight": (0x8003E8D4, None),
    "ModifyAmbientLight__12CPlayerLightP5Vec3FUc": (0x8003E8E0, None),
    "IsPlayerInRangeForGrab__11CPlayerAnim": (0x80038DF0, "gpr"),
    "func_800368C0": (0x800368C0, None),
    "CheckFootfalls__11CPlayerAnim": (0x8003BD9C, None),
    "Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc": (0x8003C958, None),
    "SetBlendFactorsForDesiredExpression__11CFacialAnim": (0x8003C9C4, None),
    "NewExpression__11CFacialAnimUc": (0x8003CA10, None),
    "func_8003CF44": (0x8003CF44, None),
    "Process__10CPlayerHat": (0x8003D50C, None),
    "PLYR_AddInCollisionInputs__FUlUi": (0x8003DBBC, "u64"),
    "func_8003E1B0": (0x8003E1B0, None),
    "func_8003E338": (0x8003E338, None),
    "func_8003EA80": (0x8003EA80, None),
    "LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv": (0x8003EAC4, None),
    "PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION": (0x8003EAFC, None),
    "func_800449D8": (0x800449D8, None),
    "func_80044A28": (0x80044A28, None),
    "Initialise__13CPlayerObjectUc": (0x80044A54, None),
    "PickupHeadswap__13CPlayerObjectUc": (0x80044F28, None),
    "SetCarriedTranslation__13CPlayerObjectP5Vec3F": (0x80045164, None),
    "func_8004577C": (0x8004577C, "gpr"),
    "IsCarriedObjWeapon__13CPlayerObject": (0x800457A4, "gpr"),
    "IsCarriedObjOtherPlayer__13CPlayerObject": (0x800457D0, "gpr"),
    "PickupOtherPlayer__13CPlayerObject": (0x8004580C, None),
    "func_800466A0": (0x800466A0, None),
    "StopShocks__12CPlayerShock": (0x800466EC, None),
    "Start__12CPlayerShockUc": (0x80046768, None),
    "SHK_DisableAll__Fv": (0x80046B44, None),
    "ScoreBerserkPoints__12CPlayerStatsf": (0x80046FC4, None),
    "func_80047098": (0x80047098, None),
    "func_8004715C": (0x8004715C, None),
    "TagRechargeHealth__12CPlayerStats": (0x80047190, None),
    "func_80047E10": (0x80047E10, None),
    "func_8004664C": (0x8004664C, None),
    "func_80046984": (0x80046984, None),
    "func_80046A94": (0x80046A94, None),
    "SHK_Pause__Fv": (0x80046B74, None),
    "SHK_Unpause__Fv": (0x80046C2C, None),
    "func_80046CFC": (0x80046CFC, None),
    "EndBerserk__12CPlayerStats": (0x80046D38, None),
    "StartBerserk__12CPlayerStats": (0x80046E70, None),
    "ModifyDamageAmountByCharacterStrength__12CPlayerStatsUs": (0x8004746C, "fpr"),
    "func_800474FC": (0x800474FC, None),
    "func_80047C9C": (0x80047C9C, None),
    "func_80047E2C": (0x80047E2C, None),
    "func_80048218": (0x80048218, None),
    "func_800482A8": (0x800482A8, "gpr"),
    "func_80048D3C": (0x80048D3C, None),
    "func_80048DA8": (0x80048DA8, None),
    "Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc": (0x80048E2C, None),
    "SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION": (0x80048FB8, None),
    "func_8004909C": (0x8004909C, None),
    "SwapToCharredTextures__8CTexSwap": (0x800490E8, None),
    "SwapToAltTextures__8CTexSwap": (0x80049188, None),
    "SwapToAltPancakeTextures__8CTexSwap": (0x80049218, None),
    "UndoCharredTextures__8CTexSwap": (0x800492B8, "gpr"),
    "UndoAltTextures__8CTexSwap": (0x80049348, None),
    "Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc": (0x800493B8, None),
    "func_80049E34": (0x80049E34, None),
    "PowerupInput__12CPlayerStats": (0x80047CE8, None),
    "func_80047EA8": (0x80047EA8, None),
    "func_80048060": (0x80048060, None),
    "Initialise__8CPancakeP15PLYR_BASIC_INFO": (0x80046030, None),
    "StartPancake__8CPancake": (0x80046194, None),
    "PreRenderProcess__8CPancake": (0x800465B8, None),
    "func_8003CE3C": (0x8003CE3C, None),
    "PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc": (0x8003DBF4, None),
    "PLYR_CheckRightStickInput__FUcUcUc": (0x8003E028, "gpr"),
    "PLYR_InputGetInputs__FUcUcUc": (0x8003D9FC, "u64"),
    "UnFreezePlayer__11CPlayerAnim": (0x8003BBE0, None),
    "KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24": (0x8003BEC4, "gpr"),
    "DropCarried__13CPlayerObjectb": (0x80044B7C, None),
    "func_80048758": (0x80048758, None),
    "func_80048BF0": (0x80048BF0, None),
    "func_8004A0F4": (0x8004A0F4, "gpr"),
    "func_8004A414": (0x8004A414, "gpr"),
    "Reset__12CCharacterAI": (0x80049428, None),
    "func_80049F08": (0x80049F08, None),
    "func_8004A1B4": (0x8004A1B4, None),
    "Update__12CPlayerShock": (0x800467AC, None),
    "Update__12CPlayerStatsUl": (0x800471F8, "u64"),
    # Batch 9 Functions
    "ActivateAllObjects__12CEnvironment": (0x8002F64C, None),
    "RenderHazards__8CHazards": (0x8002F334, None),
    "SwitchDeadFlamerOn__8CHazardsUc": (0x8002EB00, None),
    "DeactivateFlamer__8CHazardsUc": (0x8002EB20, None),
    "ActivateFlamer__8CHazardsUc": (0x8002EB40, None),
    "func_8002EBCC": (0x8002EBCC, None),
    "func_8002EB60": (0x8002EB60, None),
    "KillAllLevelFlamers__8CHazards": (0x8002E96C, None),
    "func_8002E490": (0x8002E490, None),
    "func_8002F3EC": (0x8002F3EC, None),
    "func_8002F434": (0x8002F434, None),
    "InformGeneratorsOfObjDestruction__12CEnvironmentUc": (0x8002D64C, None),
    "func_8002D1F4": (0x8002D1F4, None),
    "func_8002D2AC": (0x8002D2AC, None),
    "func_8004A524": (0x8004A524, "gpr"),
    "func_8004A5C4": (0x8004A5C4, "gpr"),
    # Batch 10 Functions
    "func_8004A664": (0x8004A664, "gpr"),
    "func_8004A714": (0x8004A714, "gpr"),
    "func_8004AA84": (0x8004AA84, "gpr"),
    "func_8004DB2C": (0x8004DB2C, None),
    "func_8004DF58": (0x8004DF58, None),
    "func_8004DF84": (0x8004DF84, None),
    "func_8004DFB0": (0x8004DFB0, None),
    "SetInternalVariables__4Csfx": (0x80055644, None),
    "func_80055614": (0x80055614, "gpr"),
    "Render__11CPlayerAnim": (0x8003B720, None),
    "func_8004DB48": (0x8004DB48, "gpr"),
    "func_8004AE64": (0x8004AE64, "gpr"),
    "func_8004A928": (0x8004A928, "gpr"),
    "func_8004A7C0": (0x8004A7C0, "gpr"),
    "PickupNearest__13CPlayerObject": (0x80044DFC, None),
    "ThrowCarried__13CPlayerObjectP5Vec3Ff": (0x80044FBC, None),
    # Batch 11 Functions
    "RenderObjectsDebugShit__12CEnvironment": (0x800340A8, None),
    "UseHeldWeapon__12CEnvironmentUc": (0x80031790, "gpr"),
    "HeadswapObject__12CEnvironmentUcUc": (0x80031690, None),
    "func_8005EFF0": (0x8005EFF0, "fpr"),
    "CreateElectrocutedEffect__4CsfxUc": (0x80056550, None),
    "func_8002FC54": (0x8002FC54, None),
    "func_80030354": (0x80030354, None),
    "func_8005FA00": (0x8005FA00, None),
    "DectivateAllObjects__12CEnvironment": (0x8002F658, None),
    "ENV_ResetSurfaces__Fv": (0x800340AC, None),
    "func_80030530": (0x80030530, None),
    "Reset__4Csfx": (0x80055F30, None),
    "func_8002E8EC": (0x8002E8EC, None),
    "CreateMystery__12CEnvironmentP5Vec3F": (0x8002E2B4, None),
    "CreateLaidMine__12CEnvironmentP5Vec3FN21": (0x8002E338, None),
    "CreateCostumeToken__12CEnvironmentP5Vec3FT1": (0x8002E3D8, None),
    # Batch 12 Functions
    "func_8007BC70": (0x8007BC70, None),
    "func_80079E40": (0x80079E40, None),
    "func_80072570": (0x80072570, None),
    "func_80009234": (0x80009234, "gpr"),
    "SE_CreateSpecialEventClass__FUc": (0x800701D0, "gpr"),
    "func_8007BCC4": (0x8007BCC4, None),
    "StopMusic__6CAudio": (0x8007B080, None),
    "IsEventActive__6CAudioPv": (0x8007B98C, "gpr"),
    "func_8007B9B0": (0x8007B9B0, "gpr"),
    "StopEvent__6CAudioPv": (0x8007B9D4, None),
    "StartMusic__6CAudio": (0x8007B054, None),
    "StopFeLevelSound__6CAudio": (0x8007ABA0, None),
    "StartGenericSound__6CAudioi": (0x8007B844, "gpr"),
    "StartCommentarySound__6CAudioi": (0x8007B878, "gpr"),
    "func_8007B9F8": (0x8007B9F8, None),
    "Pause__6CAudio": (0x8007ABD0, None),
    "Unpause__6CAudio": (0x8007AC10, None),
    "func_8007BB74": (0x8007BB74, "gpr"),
    "func_8007BC78": (0x8007BC78, None),
    # Batch 13 Functions
    "func_80060864": (0x80060864, None),
    "func_80060324": (0x80060324, None),
    "func_80079644": (0x80079644, None),
    "StopBouncingText__4COSDb": (0x8005FC78, None),
    "func_8007AE9C": (0x8007AE9C, None),
    "HowManyAvailableObjects__12CEnvironmentUc": (0x80031ECC, "gpr"),
    "GetBankForCharacter__6CAudioUc": (0x8007AA0C, "gpr"),
    "StartSting__6CAudioUc": (0x8007ADA8, None),
    "StartLevelSound__6CAudioi": (0x8007B7F4, "gpr"),
    "func_8007AA58": (0x8007AA58, None),
    "PushObject__12CEnvironmentUcUcP5Vec3F": (0x800316AC, None),
    "func_8007A9B0": (0x8007A9B0, None),
    "AUD_GenerateEventFromList": (0x8007B794, "gpr"),
    "StartSoundFromBank__6CAudioiUc": (0x8007B8AC, "gpr"),
    "func_8007BB14": (0x8007BB14, None),
    "DeactivateObject__12CEnvironmentUc": (0x80030E00, None),
    # Batch 14 Functions
    "func_8005F33C": (0x8005F33C, "gpr"),
    "StartFeSound__6CAudioi": (0x8007AAAC, None),
    "CheckAndStopBerserkCommentary__4COSD": (0x800607F4, None),
    "func_8007BAA4": (0x8007BAA4, None),
    "func_8007BA30": (0x8007BA30, None),
    "func_800302D4": (0x800302D4, None),
    "func_8007A82C": (0x8007A82C, None),
    "func_8007A8AC": (0x8007A8AC, None),
    "StartGeneralCharacterSound__6CAudioiUc": (0x8007B90C, "gpr"),
    "func_8007BCE4": (0x8007BCE4, None),
    "func_8007A92C": (0x8007A92C, "gpr"),
    "SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX": (0x80031708, None),
    "DropObject__12CEnvironmentUcP5Vec3F": (0x80031E44, None),
    "InitLightingEnvironment__12CEnvironmentUc": (0x8002F460, None),
    "func_8007AB14": (0x8007AB14, None),
    "func_80063548": (0x80063548, "gpr"),
    # Batch 15 Functions
    "SetMasterVolumes__6CAudioff": (0x8007AD0C, None),
    "IsObjectABomb__12CEnvironmentP6OBJECT": (0x80031F18, "gpr"),
    "FeLoad__6CAudio": (0x8007ADF8, None),
    "func_80056300": (0x80056300, None),
    "MakeFootFallEffect__4CsfxUcUcb": (0x80055F90, None),
    "func_8002F338": (0x8002F338, "gpr"),
    "RenderGenericOSD__4COSD": (0x80065898, None),
    "func_8007BBB8": (0x8007BBB8, None),
    "func_8007AC50": (0x8007AC50, None),
    "func_8006087C": (0x8006087C, None),
    "LayMine__12CEnvironmentUcP5Vec3FT2f": (0x80031B60, "gpr"),
    "func_8007A30C": (0x8007A30C, None),
    "GetFadeLevel__4COSDP5Vec3FN21": (0x80060710, "gpr"),
    "CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc": (0x80031948, None),
    "DestroyClosestMines__12CEnvironmentUcP5Vec3Ff": (0x80031A54, None),
    "SetUpHeadImages__4COSDUcUcUc": (0x8005FA34, None),
    "func_80056570": (0x80056570, None),
    # Batch 16 Functions
    "UpdateFlamerPosition__8CHazardsUcP5Vec3FT2": (0x8002E9D8, None),
    "IsRespawnPointFree__12CEnvironmentP5Vec3F": (0x8002D520, "gpr"),
    "PickupObject__12CEnvironmentUcUc": (0x80031560, "gpr"),
    "StartBouncingText__4COSDPcT1ffbT5": (0x8005FB44, None),
    "func_8005F3A0": (0x8005F3A0, None),
    "func_8006255C": (0x8006255C, None),
    "RenderPauseMenu__4COSD": (0x800626AC, None),
    "func_8006573C": (0x8006573C, None),
    "ENV_HandleEvents__FUiUiUi": (0x8002F4EC, None),
    "LoadAndInitMusic__6CAudiob": (0x8007AEE0, None),
    "func_8005EE68": (0x8005EE68, None),
    "func_800563B0": (0x800563B0, None),
    "func_800623BC": (0x800623BC, None),
    "ProcessMysteryGeneration__12CEnvironment": (0x8002DD08, None),
    "RenderTeamOSD__4COSDUcUc": (0x800635DC, None),
    "LoadObjectRenderInfo__12CEnvironmentUcPUcUc": (0x80030380, None),
    # Batch 17 Functions
    "TIME_GetElapsedGameTime__Fv": (0x80029FF0, "gpr"),
    "ResetRoundTickCounter": (0x80029ED8, None),
    "TIME_ResetAll__Fv": (0x80029EE8, None),
    "func_80029EAC": (0x80029EAC, None),
    "SAVE_GetUnlockedCharacter__FUc": (0x800297C4, "gpr"),
    "APP_ResetTempMemHeap__Fv": (0x8000F4B4, None),
    "TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F": (0x8006FA88, "gpr"),
    "func_80079634": (0x80079634, "gpr"),
    "func_8007963C": (0x8007963C, "gpr"),
    "setGDS__9C2DSpriteP7PSR_GDS": (0x800101B8, None),
    "func_800101C0": (0x800101C0, "fpr"),
    "func_800101C8": (0x800101C8, "fpr"),
    "func_8001083C": (0x8001083C, None),
    "func_80010844": (0x80010844, None),
    "func_8001084C": (0x8001084C, None),
    "func_80010854": (0x80010854, None),
    # Batch 18 Functions
    "func_800091C8": (0x800091C8, None),
    "func_8000D23C": (0x8000D23C, None),
    "func_8000D240": (0x8000D240, None),
    "func_8000D244": (0x8000D244, None),
    "func_8000F504": (0x8000F504, None),
    "func_8000FC40": (0x8000FC40, None),
    "InitialiseMPEG__9CFrontEnd": (0x80014540, None),
    "func_80009F98": (0x80009F98, "gpr"),
    "func_8000A468": (0x8000A468, "gpr"),
    "func_8000F518": (0x8000F518, "gpr"),
    "func_80012AC0": (0x80012AC0, None),
    "func_80012AC8": (0x80012AC8, "gpr"),
    "func_80012B50": (0x80012B50, None),
    "func_8001598C": (0x8001598C, None),
    "func_80015994": (0x80015994, "gpr"),
    "func_8002C028": (0x8002C028, None),
    # Batch 19 Functions
    "func_800C71D8": (0x800C71D8, None),
    "func_800C71E4": (0x800C71E4, None),
    "func_800C7270": (0x800C7270, None),
    "sceSifLoadModule": (0x800C71DC, "gpr"),
    "func_800C71E8": (0x800C71E8, "gpr"),
    "func_800087C8": (0x800087C8, None),
    "func_80009FA0": (0x80009FA0, "gpr"),
    "func_8000FC34": (0x8000FC34, "gpr"),
    "func_800103C8": (0x800103C8, None),
    "func_800123A8": (0x800123A8, None),
    "func_8002BD94": (0x8002BD94, None),
    "func_800091B8": (0x800091B8, None),
    "func_8000F508": (0x8000F508, None),
    "func_80009F80": (0x80009F80, None),
    "func_8000A470": (0x8000A470, "gpr"),
    "APP_AreWeInGameMode__Fv": (0x8000C6E4, "gpr"),
    # Batch 20 Functions
    "func_8009E36C": (0x8009E36C, "gpr"),
    "func_800C7274": (0x800C7274, None),
    "func_800C7280": (0x800C7280, None),
    "func_800C728C": (0x800C728C, None),
    "func_800077D4": (0x800077D4, "gpr"),
    "func_8000781C": (0x8000781C, "gpr"),
    "func_80007838": (0x80007838, "gpr"),
    "func_80007854": (0x80007854, "gpr"),
    "func_80007870": (0x80007870, "gpr"),
    "func_8000788C": (0x8000788C, "gpr"),
    "func_800078A8": (0x800078A8, "gpr"),
    "func_800078C4": (0x800078C4, "gpr"),
    "func_80009664": (0x80009664, None),
    "func_8000C684": (0x8000C684, None),
    "func_8000916C": (0x8000916C, None),
    "func_800091CC": (0x800091CC, None),
    # Batch 21 Functions
    "func_8000898C": (0x8000898C, None),
    "func_80010E74": (0x80010E74, None),
    "func_800087B0": (0x800087B0, "gpr"),
    "func_80010E5C": (0x80010E5C, None),
    "func_80009D30": (0x80009D30, None),
    "func_8000FC44": (0x8000FC44, None),
    "func_80010660": (0x80010660, None),
    "GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc": (0x8006FA64, "gpr"),
    "sceGsSyncV": (0x800C71F0, "gpr"),
    "func_80009190": (0x80009190, None),
    "func_8000A074": (0x8000A074, None),
    "func_8000C620": (0x8000C620, None),
    "func_80010378": (0x80010378, None),
    "func_800103A0": (0x800103A0, None),
    "func_8009FC98": (0x8009FC98, None),
    "func_800C6FC8": (0x800C6FC8, None),
    # Batch 22 Functions
    "DBClose": (0x800AC010, None),
    "DBOpen": (0x800AC014, None),
    "func_800AE7A4": (0x800AE7A4, None),
    "func_800AECAC": (0x800AECAC, None),
    "func_800AEE8C": (0x800AEE8C, None),
    "PSR_SetFieldBlendLevel": (0x800B6AA0, None),
    "PSR_SetBlackAsAlpha": (0x800B6AA4, None),
    "func_800B6D84": (0x800B6D84, None),
    "PSR_SFX_SetDebugConsole": (0x800B6D88, None),
    "func_800B6DB4": (0x800B6DB4, None),
    "func_800B6DC0": (0x800B6DC0, None),
    "func_800B6DC4": (0x800B6DC4, None),
    "PSR_FlipBuffers": (0x800B9D18, None),
    "func_800BBCCC": (0x800BBCCC, None),
    "func_800BBCE4": (0x800BBCE4, None),
    "func_800BF4C0": (0x800BF4C0, None),
    # Batch 23 Functions
    "func_800C0368": (0x800C0368, None),
    "func_800C10AC": (0x800C10AC, None),
    "func_800C57BC": (0x800C57BC, None),
    "func_800CB15C": (0x800CB15C, None),
    "func_800CBDB0": (0x800CBDB0, None),
    "func_800CCA60": (0x800CCA60, None),
    "func_800CDC58": (0x800CDC58, None),
    "func_8008005C": (0x8008005C, "gpr"),
    "func_800AF424": (0x800AF424, "gpr"),
    "func_800B6A90": (0x800B6A90, "gpr"),
    "func_800B6A98": (0x800B6A98, "gpr"),
    "func_800B6DAC": (0x800B6DAC, "gpr"),
    "func_800B6DB8": (0x800B6DB8, "gpr"),
    "func_800D01DC": (0x800D01DC, None),
    "func_800D01F0": (0x800D01F0, None),
    "func_800B27B0": (0x800B27B0, "gpr"),
    # Batch 24 Functions
    "func_80088414": (0x80088414, None),
    "func_8008841C": (0x8008841C, None),
    "func_80088424": (0x80088424, None),
    "func_8008842C": (0x8008842C, None),
    "func_80088434": (0x80088434, None),
    "func_8008843C": (0x8008843C, None),
    "PPCMfmsr": (0x800883C0, "gpr"),
    "PPCMfhid0": (0x800883D0, "gpr"),
    "PPCMthid0": (0x800883D8, None),
    "PPCMfl2cr": (0x800883E0, "gpr"),
    "PPCMtdec": (0x800883F0, None),
    "PPCMfhid2": (0x8008848C, "gpr"),
    "PPCMthid2": (0x80088494, None),
    "PPCMtwpar": (0x8008849C, None),
    "PPCSetFpNonIEEEMode": (0x800884CC, None),
    "func_800C7868": (0x800C7868, None),
    # Batch 25 Functions
    "func_800814C8": (0x800814C8, "fpr"),
    "func_8007C24C": (0x8007C24C, None),
    "musunk_FUN_8007c2f0": (0x8007C2F0, None),
    "func_800C5A54": (0x800C5A54, None),
    "func_800BB340": (0x800BB340, None),
    "func_800BCF9C": (0x800BCF9C, None),
    "func_800BF40C": (0x800BF40C, None),
    "func_800BF42C": (0x800BF42C, None),
    "func_800BF44C": (0x800BF44C, None),
    "func_800C10B0": (0x800C10B0, None),
    "func_800B5CF8": (0x800B5CF8, None),
    "func_800B5D18": (0x800B5D18, None),
    "func_800B5D38": (0x800B5D38, None),
    "OSGetTick": (0x8008E860, "gpr"),
    "APP_Malloc__FUiUiUi": (0x8000F3B8, "gpr"),
    "func_800AE1A4": (0x800AE1A4, None),
    # Batch 26 Functions
    "func_8007C9BC": (0x8007C9BC, None),
    "func_8007C9D0": (0x8007C9D0, None),
    "func_800C5A78": (0x800C5A78, None),
    "func_800D01B4": (0x800D01B4, None),
    "func_800D01C8": (0x800D01C8, None),
    "func_800D04EC": (0x800D04EC, None),
    "OSInitThreadQueue": (0x8008CFE8, None),
    "ICFlashInvalidate": (0x80089E0C, None),
    "DCEnable": (0x80089CE0, None),
    "ICEnable": (0x80089E1C, None),
    "func_800B8518": (0x800B8518, "gpr"),
    "OSSetCurrentHeap": (0x80089940, "gpr"),
    "OSGetTime": (0x8008E848, "u64"),
    "func_800BBCD0": (0x800BBCD0, "gpr"),
    "__OSGetDIConfig": (0x80088F80, "gpr"),
    "CHR_ReturnNumberOfFrames": (0x800AF400, "gpr"),
    # Batch 27 Functions
    "PPCMtmsr": (0x800883C8, None),
    "func_80085E08": (0x80085E08, "gpr"),
    "OSGetArenaHi": (0x80089A2C, "gpr"),
    "OSGetArenaLo": (0x80089A34, "gpr"),
    "OSSetArenaHi": (0x80089A3C, None),
    "OSSetArenaLo": (0x80089A44, None),
    "func_800CAA44": (0x800CAA44, "gpr"),
    "func_800CBE48": (0x800CBE48, "gpr"),
    "func_800CCFF0": (0x800CCFF0, "gpr"),
    "func_800CCFF8": (0x800CCFF8, "gpr"),
    "func_800CDC5C": (0x800CDC5C, None),
    "func_800CDC64": (0x800CDC64, "gpr"),
    "func_800D0764": (0x800D0764, None),
    "func_800D076C": (0x800D076C, None),
    "func_800D0A90": (0x800D0A90, "gpr"),
    "func_800CAA38": (0x800CAA38, None),
    # Batch 28 Functions
    "OSGetCurrentContext": (0x8008A3F4, "gpr"),
    "OSGetCurrentThread": (0x8008CFF8, "gpr"),
    "func_800B3F1C": (0x800B3F1C, None),
    "func_800B3F28": (0x800B3F28, "fpr"),
    "func_800B3F48": (0x800B3F48, "gpr"),
    "func_800B4B5C": (0x800B4B5C, None),
    "func_800B4B68": (0x800B4B68, "gpr"),
    "PSR_SetCurrentBackgroundTexture": (0x800B5598, None),
    "PSR_SetCurrentLightingEnv": (0x800B5D58, None),
    "func_800B65EC": (0x800B65EC, "gpr"),
    "func_800B6E08": (0x800B6E08, "gpr"),
    "func_800B7F78": (0x800B7F78, None),
    "func_800B82F8": (0x800B82F8, "gpr"),
    "func_800B9DFC": (0x800B9DFC, "gpr"),
    "PSR_RegisterMalloc": (0x800B9E74, None),
    "func_800B9F20": (0x800B9F20, "gpr"),
    # Batch 29 Functions
    "PSR_SetShadowVolumeMode": (0x800BA0B0, None),
    "func_800CB980": (0x800CB980, "gpr"),
    "func_800CC814": (0x800CC814, "gpr"),
    "OSCreateAlarm": (0x80089018, None),
    "func_800B5AF4": (0x800B5AF4, None),
    "func_800C78A8": (0x800C78A8, "gpr"),
    "func_800CA694": (0x800CA694, None),
    "func_800B3F34": (0x800B3F34, "gpr"),
    "func_800B82E4": (0x800B82E4, "gpr"),
    "func_800C4C70": (0x800C4C70, "gpr"),
    "func_800CB160": (0x800CB160, None),
    "func_800CA0C0": (0x800CA0C0, "gpr"),
    "func_800C2A4C": (0x800C2A4C, None),
    "__OSGetExceptionHandler": (0x80088E24, "gpr"),
    "__OSSetExceptionHandler": (0x80088E08, "gpr"),
    "__DBIsExceptionMarked": (0x80092890, "gpr"),
    # Batch 30 Functions
    "__OSSyncSram": (0x8008CA7C, "gpr"),
    "SITransferCommands": (0x80091AEC, None),
    "func_800CA2D4": (0x800CA2D4, None),
    "DSPCheckMailToDSP": (0x800D0980, "gpr"),
    "func_800D0990": (0x800D0990, "gpr"),
    "func_8007FACC": (0x8007FACC, "gpr"),
    "__OSGetInterruptHandler": (0x8008B0C8, "gpr"),
    "SISetCommand": (0x80091AD8, None),
    "DSPSendMailToDSP": (0x800D09B8, None),
    "DSPReadMailFromDSP": (0x800D09A0, "gpr"),
    "__OSSetInterruptHandler": (0x8008B0AC, "gpr"),
    "func_800B654C": (0x800B654C, None),
    "func_800C7CB4": (0x800C7CB4, "gpr"),
    "func_800CA2E4": (0x800CA2E4, "gpr"),
    "func_80090EA8": (0x80090EA8, "gpr"),
    "func_800CA6F8": (0x800CA6F8, None),
    # Batch 31 Functions
    "func_800CA7A8": (0x800CA7A8, None),
    "func_800CA7C4": (0x800CA7C4, None),
    "func_800CA7E0": (0x800CA7E0, None),
    "func_800CEC8C": (0x800CEC8C, "gpr"),
    "func_80080D6C": (0x80080D6C, None),
    "func_800C9C24": (0x800C9C24, None),
    "func_800CA2B4": (0x800CA2B4, None),
    "func_800CA6D8": (0x800CA6D8, None),
    "func_800CA714": (0x800CA714, None),
    "func_800CA734": (0x800CA734, None),
    "func_800CA754": (0x800CA754, None),
    "func_800CEAE8": (0x800CEAE8, None),
    "rand": (0x800827AC, "gpr"),
    "PSR_SetRendererMaximum": (0x800B9E50, None),
    "func_800CB138": (0x800CB138, None),
    "OSGetConsoleType": (0x800885FC, "gpr"),
    # Batch 32 Functions
    "func_8007FAB4": (0x8007FAB4, "gpr"),
    "func_800C01AC": (0x800C01AC, None),
    "func_800C0D88": (0x800C0D88, "gpr"),
    "PSR_SetShadowVolumeIntensity": (0x800B9FF8, None),
    "func_800BF4F8": (0x800BF4F8, "gpr"),
    "func_800C0EBC": (0x800C0EBC, "fpr"),
    "func_800C21AC": (0x800C21AC, None),
    "func_800CEB08": (0x800CEB08, None),
    "func_800CEB30": (0x800CEB30, None),
    "func_800CEC64": (0x800CEC64, None),
    "func_800077F0": (0x800077F0, "gpr"),
    "func_80008A4C": (0x80008A4C, None),
    "UpdateGravityVector__12CEnvironmentP5Vec3F": (0x8002C174, None),
    "func_800CBD84": (0x800CBD84, None),
    "OSClearContext": (0x8008A560, None),
    "DBInit": (0x80092810, None),
    # Batch 33 Functions (Player, Combat, AI & Animation Subsystem)
    "func_800627FC": (0x800627FC, None),
    "func_800496F8": (0x800496F8, None),
    "func_8004D7F4": (0x8004D7F4, None),
    "func_8004DBC4": (0x8004DBC4, "gpr"),
    "func_8004AB18": (0x8004AB18, "gpr"),
    "Update__11CFacialAnimb": (0x8003CA64, None),
    "PLYR_AddInForcedInputs__FUlfUc": (0x8003DCE4, "u64"),
    "Process__8CPancakeP5Vec3FP10PSR_MATRIX": (0x8004629C, None),
    "FreezePlayer__11CPlayerAnimbN31": (0x8003B8C8, None),
    "PreRenderProcess__11CPlayerAnimb": (0x8003B4A4, None),
    "Reset__11CPlayerAnim": (0x8003665C, None),
    "Initialise__11CPlayerAnimP5Vec3FN21P15PLYR_BASIC_INFOUc": (0x800363E0, None),
    "Render__10CPlayerHatP10PSR_MATRIX": (0x8003D6F8, None),
    "func_8003CFF8": (0x8003CFF8, None),
    "ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb": (0x80045920, None),
    "func_80045C58": (0x80045C58, None),
    # Environment Batch 1 (Batch 33)
    "func_80008428": (0x80008428, "gpr"),
    "func_80008808": (0x80008808, None),
    "func_800089F4": (0x800089F4, None),
    "func_80008A20": (0x80008A20, None),
    "func_800087D4": (0x800087D4, None),
    "func_80008AB8": (0x80008AB8, "gpr"),
    "lbl_8006E61C": (0x8006E61C, None),
    "RemoveControlPoint__7CCameraUc": (0x8002B37C, None),
    "func_8002BFE8": (0x8002BFE8, None),
    "func_80007500": (0x80007500, None),
    "func_80007794": (0x80007794, None),
    "func_80008A78": (0x80008A78, None),
    "func_80008B58": (0x80008B58, None),
    "func_800089A0": (0x800089A0, None),
    "func_800083D0": (0x800083D0, None),
    "RemoveBoxingRingExtraControls__7CCamera": (0x8002C118, None),
    # Environment Batch 2 (Batch 34)
    "func_80008AEC": (0x80008AEC, "gpr"),
    "func_80008BA0": (0x80008BA0, None),
    "AddControlPoint__7CCameraP5Vec3FT1b": (0x8002B2E8, "gpr"),
    "func_800078E0": (0x800078E0, "gpr"),
    "CutImmediately__7CCameraf": (0x8002BE8C, None),
    "func_80007A1C": (0x80007A1C, None),
    "func_80007978": (0x80007978, None),
    "func_80008834": (0x80008834, "gpr"),
    "func_800088E0": (0x800088E0, "gpr"),
    "UpdateLocalControls__7CCamera": (0x8002BF24, None),
    "Reset__10CKitchenSE": (0x8006E554, None),
    "func_800082F4": (0x800082F4, "gpr"),
    "func_8002C030": (0x8002C030, None),
    "func_8002BDA0": (0x8002BDA0, None),
    "func_80007540": (0x80007540, "gpr"),
    "func_80008200": (0x80008200, "gpr"),
    # Environment Batch 3 (Batch 35)
    "func_80009114": (0x80009114, None),
    "func_80009140": (0x80009140, None),
    "func_80009980": (0x80009980, None),
    "func_800099AC": (0x800099AC, None),
    "func_80009D04": (0x80009D04, None),
    "func_80009B40": (0x80009B40, None),
    "func_80009F44": (0x80009F44, "gpr"),
    "func_800091F0": (0x800091F0, None),
    "func_80009A8C": (0x80009A8C, None),
    "func_800090C0": (0x800090C0, None),
    "func_8000992C": (0x8000992C, None),
    "func_80009A38": (0x80009A38, None),
    "func_80009CAC": (0x80009CAC, None),
    "func_80009C50": (0x80009C50, None),
    "func_800099D8": (0x800099D8, None),
    "func_80009BF0": (0x80009BF0, None),
    # Environment Batch 4 (Batch 36)
    "func_8002AB4C": (0x8002AB4C, None),
    "APP_RenderGameEnvironment__Fv": (0x8000D204, None),
    "func_80009FAC": (0x80009FAC, None),
    "func_80009ADC": (0x80009ADC, None),
    "func_80009B7C": (0x80009B7C, None),
    "func_8000974C": (0x8000974C, None),
    "func_80009684": (0x80009684, None),
    "func_8002B654": (0x8002B654, None),
    "SwitchOff__10CKitchenSE": (0x8006E858, None),
    "func_8002A6A8": (0x8002A6A8, "gpr"),
    "func_80009800": (0x80009800, None),
    "func_80007D10": (0x80007D10, "gpr"),
    "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21": (0x8002A090, None),
    "Initialise__7CCamera": (0x8002A218, None),
    "ObjectInRange__12CEnvironmentP5Vec3Ff": (0x80031260, "gpr"),
    "ProcessPropGenerators__12CEnvironment": (0x8002D6EC, None),
    # Batch 35 Functions (Combat, Player & Animation Subsystem)
    "ProcessWeaponGenerators__12CEnvironment": (0x8002D91C, None),
    "func_80061DA4": (0x80061DA4, None),
    "DetermineFinalSkeletonMatrices__11CPlayerAnim": (0x80037E1C, None),
    "SetPlayerLighting__12CPlayerLight": (0x8003E448, None),
    "func_80048318": (0x80048318, None),
    "PlayerHasFinishedIntro__11CPlayerAnim": (0x80037744, None),
    "func_8006160C": (0x8006160C, None),
    "ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb": (0x8003C490, None),
    "Reset__4COSD": (0x8005F4D8, None),
    "RenderHealthBar1__4COSDUc": (0x80063D4C, None),
    "RenderHealthBar2__4COSDUc": (0x800642BC, None),
    "RenderStaticOSDParts__4COSDUc": (0x80063784, None),
    "UpdateCarried__13CPlayerObjectP10PSR_MATRIX": (0x80045180, None),
    "ProcessExternalInteractions__11CPlayerAnimUc": (0x80038EBC, None),
    "func_80060C4C": (0x80060C4C, None),
    "func_8006C2DC": (0x8006C2DC, None),
    "func_80077A48": (0x80077A48, None),
    "func_8007776C": (0x8007776C, None),
    "DamagePlayer__12CPlayerStatsfb": (0x80047590, None),
    # Environment Batch 5 (Batch 37)
    "StartShake__7CCamerafUsUc": (0x8002AB00, None),
    "func_8000D248": (0x8000D248, None),
    "func_8000D814": (0x8000D814, "gpr"),
    "func_8000D748": (0x8000D748, None),
    "func_80070A6C": (0x80070A6C, "gpr"),
    "func_80070AB0": (0x80070AB0, None),
    "func_800700AC": (0x800700AC, None),
    "func_800700E4": (0x800700E4, None),
    "func_800701B8": (0x800701B8, None),
    "func_800701BC": (0x800701BC, "gpr"),
    "func_80007634": (0x80007634, None),
    "CalcThrowVelocity__12CEnvironmentP5Vec3FUc": (0x80031798, "gpr"),
    "func_800706C4": (0x800706C4, None),
    "func_8002D35C": (0x8002D35C, None),
    "func_80009478": (0x80009478, None),
    "func_8007087C": (0x8007087C, None),
    "ResetTextures__10CKitchenSEb": (0x8006E650, None),
    "ThrowObject__12CEnvironmentUcUcUcP5Vec3FT4Uc": (0x80031C28, "gpr"),
    "LoadAndInitialiseData__9CMarketSE": (0x80070484, None),
    "func_8007051C": (0x8007051C, None),
    "func_80070670": (0x80070670, None),
    # Environment Batch 6 (Batch 38)
    "func_8006E170": (0x8006E170, None),
    "func_8006E61C": (0x8006E61C, None),
    "func_8002C174": (0x8002C174, None),
    "func_8006FA64": (0x8006FA64, "gpr"),
    "func_80031690": (0x80031690, None),
    "func_800316AC": (0x800316AC, None),
    "func_80031708": (0x80031708, None),
    "stub_80031790": (0x80031790, "gpr"),
    "func_80031ECC": (0x80031ECC, "gpr"),
    "func_80030E00": (0x80030E00, None),
    "stub_8006FA88": (0x8006FA88, "gpr"),
    "func_80031560": (0x80031560, "gpr"),
    "func_8002C1A0": (0x8002C1A0, None),
    "func_8002C234": (0x8002C234, "gpr"),
    "func_80031F18": (0x80031F18, "gpr"),
    "func_80031B60": (0x80031B60, "gpr"),
    # Environment Batch 7 (Batch 39)
    "func_800795E8": (0x800795E8, "gpr"),
    "func_8006C540": (0x8006C540, None),
    "func_800779E0": (0x800779E0, None),
    "func_80068E7C": (0x80068E7C, None),
    "LoadAndInitialiseData__10CHauntedSE": (0x8006CBC4, None),
    "func_8006CC64": (0x8006CC64, None),
    "func_80076950": (0x80076950, None),
    "func_80076880": (0x80076880, None),
    "func_80074E1C": (0x80074E1C, "gpr"),
    "func_8006AF90": (0x8006AF90, None),
    "func_8007672C": (0x8007672C, None),
    "func_80068CF4": (0x80068CF4, None),
    "LoadAndInitialiseData__11CWildWestSE": (0x800775B4, None),
    "func_80077D08": (0x80077D08, None),
    "func_800773C8": (0x800773C8, None),
    "SCRAP_CarCubeDestroyed__FP5Vec3F": (0x8007283C, None),
    # Batch 36: Combat, Player & Environment Subsystem (16 functions)
    "func_8001F0C4": (0x8001F0C4, None),
    "Reset__12CEnvironment": (0x8002FA08, None),
    "func_8002B3BC": (0x8002B3BC, None),
    "Render__12CEnvironment": (0x8002FFF8, None),
    "func_8002A3B0": (0x8002A3B0, "gpr"),
    "func_8002A7C8": (0x8002A7C8, None),
    "func_8002AB78": (0x8002AB78, None),
    "LoadAndInitialise__12CEnvironmentUc": (0x8002F694, None),
    "func_8002FC74": (0x8002FC74, None),
    "DestroyObject__12CEnvironmentUcUcb": (0x80030E64, None),
    "ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc": (0x80030768, "gpr"),
    "func_8002DEB0": (0x8002DEB0, None),
    "SetLookatPoint__7CCamera": (0x8002AEBC, None),
    "ResetFlamers__8CHazardsUc": (0x8002E4B8, None),
    "func_8002EDA8": (0x8002EDA8, None),
    "func_8002B768": (0x8002B768, None),
}

PLAYER_BASE = 0x81500000
PLAYER_SIZE = 0xB400
OTHER_PLAYER_BASE = 0x81510000
ANIM_BASE = 0x81520000
ANIM_SIZE = 0x8000
HAT_BASE = 0x81530000
HAT_SIZE = 0x100
LIGHT_BASE = 0x81540000
LIGHT_SIZE = 0x100
COLLISION_BASE = 0x81550000
COLLISION_SIZE = 0x100
BASIC_INFO_BASE = 0x81560000
GLOB_BASE = 0x81380000
GLOB_SIZE = 0x30000
FACIAL_BASE = 0x81570000
GEOM_BASE = 0x81580000


def f32_to_ppc_fpr_u64(val: float) -> int:
    bits = struct.unpack(">I", struct.pack(">f", float(val)))[0]
    f32_val = struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]
    return struct.unpack(">Q", struct.pack(">d", f32_val))[0]


class PlayerMachine:
    def __init__(self, dol, functions, elf=None, use_original_symbols=False):
        self.dol = dol
        self.functions = functions
        self.cpu = Uc(UC_ARCH_PPC, UC_MODE_32 | UC_MODE_BIG_ENDIAN)
        self.cpu.mem_map(0x80000000, 0x2000000) # 32MB main RAM
        self.invalid_memory_access = None
        self.cpu.hook_add(UC_HOOK_MEM_INVALID, self._on_invalid_memory)
        for section in dol.sections:
            self.cpu.mem_write(section["address"], dol.read(section["address"], section["size"]))
        self.symbols = {name: entry[0] for name, entry in functions.items()}
        self.elf_symbols = {}
        if elf:
            elf_list = elf if isinstance(elf, (list, tuple)) else [elf]
            for elf_item in elf_list:
                with elf_item.open("rb") as file:
                    image = ELFFile(file)
                    for segment in image.iter_segments():
                        if segment["p_type"] == "PT_LOAD":
                            self.cpu.mem_write(segment["p_vaddr"], segment.data())
                    symbols = image.get_section_by_name(".symtab")
                    if symbols:
                        for s in symbols.iter_symbols():
                            if s.name:
                                self.elf_symbols[s.name] = s["st_value"]
            if not use_original_symbols:
                self.symbols = self.elf_symbols

        # Stub hardware MMIO & logger to prevent hangs
        self.cpu.mem_map(0xCC000000, 0x10000)
        self.cpu.mem_write(0x80090C8C, bytes.fromhex("4e800020")) # OSReport UART

        # Stub helpers for isolated verification
        self.cpu.mem_write(0x8007C2F0, bytes.fromhex("4e800020")) # musunk_FUN_8007c2f0
        self.cpu.mem_write(0x8007C274, bytes.fromhex("4e800020")) # musunk_FUN_8007c274
        # self.cpu.mem_write(0x8007B98C, bytes.fromhex("386000004e800020")) # IsEventActive (Batch 12 candidate)
        # self.cpu.mem_write(0x8007B9D4, bytes.fromhex("4e800020")) # StopEvent (Batch 12 candidate)
        # self.cpu.mem_write(0x8007AA0C, bytes.fromhex("386000004e800020")) # GetBankForCharacter (Batch 13 candidate)
        # self.cpu.mem_write(0x8007B8AC, bytes.fromhex("4e800020")) # StartSoundFromBank (Batch 13 candidate)
        self.cpu.mem_write(0x8004DFCC, bytes.fromhex("4e800020")) # CreateEffect
        self.cpu.mem_write(0x8000C440, bytes.fromhex("4e800020")) # APP_LoadGDS
        self.cpu.mem_write(0x800B6CC8, bytes.fromhex("386000004e800020")) # PSR_ReturnGeometryFromID (return 0)
        self.cpu.mem_write(0x800B1F58, bytes.fromhex("4e800020")) # PSR_SetObjectAlpha
        self.cpu.mem_write(0x800B0AFC, bytes.fromhex("4e800020")) # CHR_SetNumberOfLights
        self.cpu.mem_write(0x800B0B00, bytes.fromhex("4e800020")) # CHR_SetNumberOfLights (linker)
        self.cpu.mem_write(0x800B0B48, bytes.fromhex("4e800020")) # func_800B0B48
        self.cpu.mem_write(0x800B0B90, bytes.fromhex("4e800020")) # CHR_SetDirectionalLight
        self.cpu.mem_write(0x800B0B94, bytes.fromhex("4e800020")) # CHR_SetDirectionalLight (linker)
        # self.cpu.mem_write(0x800492B8, bytes.fromhex("386000014e800020")) # UndoCharredTextures (now verified candidate)
        self.cpu.mem_write(0x80040784, bytes.fromhex("386000014e800020")) # IsThisPlayerFacingOtherPlayer (return 1)
        # self.cpu.mem_write(0x8007B9F8, bytes.fromhex("4e800020")) # StopEventOrFree (Batch 12 candidate)
        self.cpu.mem_write(0x800B2124, bytes.fromhex("4e800020")) # PSR_SetMeshColor
        self.cpu.mem_write(0x8002C414, bytes.fromhex("4e800020")) # ENV_DoLandscapeCollisions
        self.cpu.mem_write(0x800AF188, bytes.fromhex("4e800020")) # func_800AF188
        self.cpu.mem_write(0x8000C36C, bytes.fromhex("3c608159606300004e800020")) # func_8000C36C (return 0x81590000)
        # self.cpu.mem_write(0x80044B7C, bytes.fromhex("4e800020")) # func_80044B7C (Batch 8 candidate)
        # self.cpu.mem_write(0x80031690, bytes.fromhex("4e800020")) # HeadswapObject (Batch 11 candidate)
        # self.cpu.mem_write(0x8002B2E8, bytes.fromhex("386000014e800020")) # func_8002B2E8 (Batch 34 candidate)
        self.cpu.mem_write(0x800066EC, bytes.fromhex("4e800020")) # func_800066EC
        self.cpu.mem_write(0x8000672C, bytes.fromhex("4e800020")) # func_8000672C
        self.cpu.mem_write(0x8000676C, bytes.fromhex("4e800020")) # func_8000676C
        self.cpu.mem_write(0x8003E448, bytes.fromhex("4e800020")) # func_8003E448
        self.cpu.mem_write(0x800B0BDC, bytes.fromhex("4e800020")) # func_800B0BDC
        self.cpu.mem_write(0x80043FB0, bytes.fromhex("4e800020")) # func_80043FB0
        self.cpu.mem_write(0x80035480, bytes.fromhex("4e800020")) # func_80035480
        self.cpu.mem_write(0x800433A4, bytes.fromhex("4e800020")) # func_800433A4
        # self.cpu.mem_write(0x8007B844, bytes.fromhex("4e800020")) # StartGenericSound (Batch 12 candidate)
        # Batch 7 stubs
        self.cpu.mem_write(0x800B6C24, bytes.fromhex("3c608159606300004e800020")) # PSR_ReturnIndependentShaderFromID (return 0x81590000)
        self.cpu.mem_write(0x800B0F68, bytes.fromhex("4e800020")) # CHR_OverrideSkinnedCharacterShader
        self.cpu.mem_write(0x800B0F04, bytes.fromhex("4e800020")) # CHR_UndoOverrideSkinnedCharacterShader
        # self.cpu.mem_write(0x800AF400, bytes.fromhex("386000204e800020")) # CHR_ReturnNumberOfFrames (Batch 26 candidate)
        self.cpu.mem_write(0x800B0914, bytes.fromhex("3c608159606300004e800020")) # CHR_ReturnFrameConstructor (return 0x81590000)
        self.cpu.mem_write(0x800AF534, bytes.fromhex("4e800020")) # CHR_FrameInterpolate
        self.cpu.mem_write(0x800B08EC, bytes.fromhex("4e800020")) # CHR_CalculateCharacterJoints
        # self.cpu.mem_write(0x80049428, bytes.fromhex("4e800020")) # Reset__12CCharacterAI (Batch 8 candidate)
        self.cpu.mem_write(0x8003EF28, bytes.fromhex("4e800020")) # Reset__7CPlayer
        self.cpu.mem_write(0x80048318, bytes.fromhex("4e800020")) # func_80048318
        cand_8318 = self.elf_symbols.get("func_80048318")
        if cand_8318:
            self.saved_cand_8318 = bytes(self.cpu.mem_read(cand_8318, 4))
            self.cpu.mem_write(cand_8318, bytes.fromhex("4e800020"))
        # Batch 8 stubs
        self.cpu.mem_write(0x800065FC, bytes.fromhex("3c603f009061fffcc021fffc4e800020")) # func_800065fc (return 0.5f in f1)
        self.cpu.mem_write(0x80006838, bytes.fromhex("386000014e800020")) # func_80006838 (return 1)
        self.cpu.mem_write(0x8000685C, bytes.fromhex("386000014e800020")) # func_8000685C (return 1)
        self.cpu.mem_write(0x80006894, bytes.fromhex("386000014e800020")) # func_80006894 (return 1)
        self.cpu.mem_write(0x8000687C, bytes.fromhex("386000014e800020")) # func_8000687c (return 1)
        # self.cpu.mem_write(0x8007B7F4, bytes.fromhex("4e800020")) # func_8007b7f4 (Batch 13 candidate)
        self.cpu.mem_write(0x8006AF90, bytes.fromhex("4e800020")) # func_8006af90
        self.cpu.mem_write(0x80047590, bytes.fromhex("4e800020")) # DamagePlayer
        # self.cpu.mem_write(0x80045920, bytes.fromhex("4e800020")) # ThrowOtherPlayer (Batch 33 candidate)
        self.cpu.mem_write(0x80072570, bytes.fromhex("4e800020")) # func_80072570
        self.cpu.mem_write(0x80030E64, bytes.fromhex("4e800020")) # func_80030e64
        # self.cpu.mem_write(0x80031E44, bytes.fromhex("4e800020")) # func_80031e44 (Batch 14 candidate)
        self.cpu.mem_write(0x800427DC, bytes.fromhex("4e800020")) # func_800427DC
        self.cpu.mem_write(0x80040BD8, bytes.fromhex("4e800020")) # func_80040BD8
        self.cpu.mem_write(0x800488A4, bytes.fromhex("4e800020")) # func_800488a4
        # self.cpu.mem_write(0x800496F8, bytes.fromhex("4e800020")) # func_800496f8 (Batch 33 candidate)
        # Batch 11 stubs
        # self.cpu.mem_write(0x800302D4, bytes.fromhex("4e800020")) # func_800302d4 (Batch 14 candidate)
        self.cpu.mem_write(0x80030768, bytes.fromhex("386000004e800020")) # ActivateObject (return 0)
        # self.cpu.mem_write(0x80030E00, bytes.fromhex("4e800020")) # DeactivateObject (Batch 13 candidate)
        # self.cpu.mem_write(0x8002D35C, bytes.fromhex("4e800020")) # func_8002d35c (Batch 37 candidate)
        self.cpu.mem_write(0x800556EC, bytes.fromhex("4e800020")) # UpdateEffects__4Csfx
        # Batch 12 stubs
        self.cpu.mem_write(0x8007CBB0, bytes.fromhex("4e800020")) # func_8007cbb0
        self.cpu.mem_write(0x8007C34C, bytes.fromhex("386000014e800020")) # func_8007c34c (return 1)
        self.cpu.mem_write(0x8007C314, bytes.fromhex("4e800020")) # func_8007c314
        # self.cpu.mem_write(0x8007BBB8, bytes.fromhex("4e800020")) # func_8007bbb8 (Batch 15 candidate)
        # self.cpu.mem_write(0x8007BCE4, bytes.fromhex("4e800020")) # func_8007bce4 (Batch 14 candidate)
        self.cpu.mem_write(0x8007CACC, bytes.fromhex("4e800020")) # func_8007cacc
        self.cpu.mem_write(0x800BFACC, bytes.fromhex("4e800020")) # func_800bfacc
        # Batch 13 stubs
        self.cpu.mem_write(0x800BFA78, bytes.fromhex("4e800020")) # func_800bfa78
        self.cpu.mem_write(0x800BF40C, bytes.fromhex("4e800020")) # func_800bf40c
        self.cpu.mem_write(0x8007BE70, bytes.fromhex("4e800020")) # func_8007be70
        self.cpu.mem_write(0x8008CA8C, bytes.fromhex("386000014e800020")) # func_8008ca8c (return 1)
        self.cpu.mem_write(0x8007CCF8, bytes.fromhex("4e800020")) # func_8007ccf8
        self.cpu.mem_write(0x8007BF28, bytes.fromhex("4e800020")) # func_8007bf28
        self.cpu.mem_write(0x800BFB0C, bytes.fromhex("4e800020")) # func_800bfb0c
        # self.cpu.mem_write(0x8002B37C, bytes.fromhex("4e800020")) # func_8002b37c (Batch 33 candidate)
        # Batch 14 stubs
        self.cpu.mem_write(0x800BF854, bytes.fromhex("4e800020")) # func_800bf854
        self.cpu.mem_write(0x800BF520, bytes.fromhex("386000004e800020")) # func_800bf520 (return 0)
        self.cpu.mem_write(0x800B1B00, bytes.fromhex("4e800020")) # func_800b1b00
        self.cpu.mem_write(0x800B1EC4, bytes.fromhex("386000004e800020")) # func_800b1ec4 (return 0)
        self.cpu.mem_write(0x8007CB48, bytes.fromhex("4e800020")) # func_8007cb48
        self.cpu.mem_write(0x8007C7E0, bytes.fromhex("4e800020")) # func_8007c7e0
        self.cpu.mem_write(0x800AD818, bytes.fromhex("4e800020")) # func_800ad818
        self.cpu.mem_write(0x800B5BCC, bytes.fromhex("4e800020")) # func_800b5bcc
        self.cpu.mem_write(0x800B5B6C, bytes.fromhex("4e800020")) # func_800b5b6c
        self.cpu.mem_write(0x800B5C08, bytes.fromhex("4e800020")) # func_800b5c08
        self.cpu.mem_write(0x8007C274, bytes.fromhex("4e800020")) # func_8007c274
        self.cpu.mem_write(0x8000650C, bytes.fromhex("386000014e800020")) # func_8000650c (return 1)
        # Batch 15 stubs
        self.cpu.mem_write(0x8007BD64, bytes.fromhex("4e800020")) # func_8007bd64
        self.cpu.mem_write(0x8004DFCC, bytes.fromhex("4e800020")) # func_8004dfcc
        self.cpu.mem_write(0x80029FFC, bytes.fromhex("4e800020")) # func_80029ffc
        self.cpu.mem_write(0x8000B91C, bytes.fromhex("4e800020")) # func_8000b91c
        self.cpu.mem_write(0x800BF8CC, bytes.fromhex("4e800020")) # func_800bf8cc
        self.cpu.mem_write(0x800BF97C, bytes.fromhex("4e800020")) # func_800bf97c
        self.cpu.mem_write(0x800BFC30, bytes.fromhex("4e800020")) # func_800bfc30
        self.cpu.mem_write(0x8006093C, bytes.fromhex("4e800020")) # func_8006093c
        self.cpu.mem_write(0x800612E4, bytes.fromhex("4e800020")) # func_800612e4
        self.cpu.mem_write(0x80060C4C, bytes.fromhex("4e800020")) # func_80060c4c
        self.cpu.mem_write(0x8006160C, bytes.fromhex("4e800020")) # func_8006160c
        self.cpu.mem_write(0x80061ACC, bytes.fromhex("4e800020")) # func_80061acc
        self.cpu.mem_write(0x80061DA4, bytes.fromhex("4e800020")) # func_80061da4
        self.cpu.mem_write(0x800621A4, bytes.fromhex("4e800020")) # func_800621a4
        # self.cpu.mem_write(0x800037F8, bytes.fromhex("4e800020")) # func_800037f8
        # self.cpu.mem_write(0x80031798, bytes.fromhex("4e800020")) # func_80031798 (Batch 37 candidate)
        self.cpu.mem_write(0x800B6C24, bytes.fromhex("386000004e800020")) # func_800b6c24 (return 0)
        # Batch 16 stubs
        self.cpu.mem_write(0x80030768, bytes.fromhex("386000004e800020")) # func_80030768 (return 0)
        self.cpu.mem_write(0x80030E64, bytes.fromhex("4e800020")) # func_80030e64
        # self.cpu.mem_write(0x8002B37C, bytes.fromhex("4e800020")) # RemoveControlPoint (Batch 33 candidate)
        self.cpu.mem_write(0x80006650, bytes.fromhex("4e800020")) # func_80006650
        self.cpu.mem_write(0x800036E8, bytes.fromhex("4e800020")) # func_800036e8
        self.cpu.mem_write(0x8000650C, bytes.fromhex("386000004e800020")) # func_8000650c (return 0)
        self.cpu.mem_write(0x80003604, bytes.fromhex("4e800020")) # func_80003604
        self.cpu.mem_write(0x80062A44, bytes.fromhex("4e800020")) # func_80062a44
        # self.cpu.mem_write(0x800627FC, bytes.fromhex("4e800020")) # func_800627fc (Batch 33 candidate)
        self.cpu.mem_write(0x8003C490, bytes.fromhex("4e800020")) # ProcessAndResolveCollisionChecking
        self.cpu.mem_write(0x800B44EC, bytes.fromhex("4e800020")) # func_800b44ec
        self.cpu.mem_write(0x8000FFD4, bytes.fromhex("386000004e800020")) # func_8000ffd4 (return 0)
        self.cpu.mem_write(0x80043174, bytes.fromhex("4e800020")) # func_80043174
        self.cpu.mem_write(0x800347E0, bytes.fromhex("4e800020")) # func_800347e0
        self.cpu.mem_write(0x80060024, bytes.fromhex("4e800020")) # func_80060024
        self.cpu.mem_write(0x800642BC, bytes.fromhex("4e800020")) # func_800642bc
        self.cpu.mem_write(0x80063784, bytes.fromhex("4e800020")) # func_80063784
        self.cpu.mem_write(0x80063D4C, bytes.fromhex("4e800020")) # func_80063d4c
        self.cpu.mem_write(0x800B0B90, bytes.fromhex("4e800020")) # CHR_SetDirectionalLight
        self.cpu.mem_write(0x80064C18, bytes.fromhex("4e800020")) # func_80064c18
        self.cpu.mem_write(0x80064840, bytes.fromhex("4e800020")) # func_80064840
        self.cpu.mem_write(0x80064F5C, bytes.fromhex("4e800020")) # RenderGrabTimer__4COSDUc
        self.cpu.mem_write(0x8006512C, bytes.fromhex("4e800020")) # func_8006512c
        self.cpu.mem_write(0x80065528, bytes.fromhex("4e800020")) # RenderBombTimer__4COSDUc
        self.cpu.mem_write(0x800B6CC8, bytes.fromhex("386000004e800020")) # PSR_ReturnGeometryFromID (return 0)
        # Batch 17 stubs
        self.cpu.mem_write(0x80029E1C, bytes.fromhex("4e800020")) # func_80029e1c (blr)
        # Batch 20 stubs
        # func_800B9F20 is now recovered: retain its real global-value getter.
        self.cpu.mem_write(0x800C75D8, bytes.fromhex("4e800020")) # func_800c75d8 (blr)
        # Batch 21 stubs
        self.cpu.mem_write(0x800C7214, bytes.fromhex("4e800020")) # func_800c7214 (blr)
        # func_800B9DFC is now recovered: retain its real global-value getter.
        self.cpu.mem_write(0x80097A98, bytes.fromhex("4e800020")) # func_80097a98 (blr)
        self.cpu.mem_write(0x800C7444, bytes.fromhex("4e800020")) # func_800c7444 (blr)
        self.cpu.mem_write(0x800B425C, bytes.fromhex("4e800020")) # func_800b425c (blr)
        self.cpu.mem_write(0x800B42A4, bytes.fromhex("4e800020")) # func_800b42a4 (blr)
        self.cpu.mem_write(0x8009F708, bytes.fromhex("4e800020")) # func_8009f708 (blr)
        self.cpu.mem_write(0x800898C4, bytes.fromhex("4e800020")) # func_800898c4 (blr)
        # Batch 33 stubs
        self.cpu.mem_write(0x8009B524, bytes.fromhex("4e800020")) # func_8009b524
        # self.cpu.mem_write(0x8002BF24, bytes.fromhex("4e800020")) # UpdateLocalControls__7CCamera (Batch 34 candidate)
        self.cpu.mem_write(0x8002B768, bytes.fromhex("4e800020")) # func_8002b768
        self.cpu.mem_write(0x80007634, bytes.fromhex("4e800020")) # func_80007634
        self.cpu.mem_write(0x8008C36C, bytes.fromhex("386000014e800020")) # func_8008c36c (return 1)
        # Batch 34 stubs
        self.cpu.mem_write(0x8008D540, bytes.fromhex("386000014e800020")) # OSCreateThread (return 1)
        self.cpu.mem_write(0x8008D9C8, bytes.fromhex("4e800020")) # OSResumeThread
        self.cpu.mem_write(0x80008C34, bytes.fromhex("4e800020")) # func_80008c34
        self.cpu.mem_write(0x8002AEBC, bytes.fromhex("4e800020")) # func_8002aebc
        self.cpu.mem_write(0x80004404, bytes.fromhex("3c6040009061fffcc021fffc4e800020")) # func_80004404 (return 2.0f)
        self.cpu.mem_write(0x80089D50, bytes.fromhex("4e800020")) # DCFlushRange
        self.cpu.mem_write(0x80089CF4, bytes.fromhex("4e800020")) # DCInvalidateRange
        self.cpu.mem_write(0x8009B594, bytes.fromhex("3d208010380000009009c1e44e800020")) # func_8009b594 (clear 0x800FC1E4)
        self.cpu.mem_write(0x80009234, bytes.fromhex("4e800020")) # func_80009234
        self.cpu.mem_write(0x80007ABC, bytes.fromhex("386000004e800020")) # func_80007abc (return 0)
        self.cpu.mem_write(0x800A2008, bytes.fromhex("386000004e800020")) # func_800a2008 (return 0)
        self.cpu.mem_write(0x8009E4C8, bytes.fromhex("386000004e800020")) # func_8009e4c8 (return 0)
        self.cpu.mem_write(0x800A068C, bytes.fromhex("4e800020")) # func_800a068c
        self.cpu.mem_write(0x800A0ED4, bytes.fromhex("386000004e800020")) # func_800a0ed4 (return 0)
        self.cpu.mem_write(0x8009E2C0, bytes.fromhex("4e800020")) # func_8009e2c0
        self.cpu.mem_write(0x80008454, bytes.fromhex("386000004e800020")) # func_80008454 (return 0)
        # Environment Batch 4 stubs
        for stub_addr in (0x800B88DC, 0x800B8B14, 0x800B9D1C, 0x800B44EC, 0x800A7350, 0x800A6684, 0x800A60AC, 0x800A615C, 0x800A6A08, 0x800A5964, 0x800A7B34):
            self.cpu.mem_write(stub_addr, bytes.fromhex("4e800020"))

    def _on_invalid_memory(self, cpu, access, address, size, value, user_data):
        self.invalid_memory_access = (access, address, size, value)
        return False



    def call_ext(self, name, *args, fargs=(), stack_words=(), instruction_budget=200000):
        self.invalid_memory_access = None
        for i in range(32):
            self.cpu.reg_write(UC_PPC_REG_0 + i, 0)
        self.cpu.reg_write(UC_PPC_REG_1, STACK)
        self.cpu.reg_write(UC_PPC_REG_0 + 2, 0x802713A0) # r2 (_SDA2_BASE_)
        self.cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0) # r13 (_SDA_BASE_)
        self.cpu.reg_write(UC_PPC_REG_LR, STOP)
        self.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        for register in (UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR):
            self.cpu.reg_write(register, 0)
        for i, val in enumerate(args):
            self.cpu.reg_write(UC_PPC_REG_3 + i, val & 0xFFFFFFFF)
        for i, fval in enumerate(fargs):
            fpr_val = f32_to_ppc_fpr_u64(fval)
            self.cpu.reg_write(UC_PPC_REG_FPR1 + i, fpr_val)
        for i, word in enumerate(stack_words):
            self.cpu.mem_write(STACK + 8 + i * 4, struct.pack(">I", word & 0xFFFFFFFF))

        try:
            self.cpu.ctl_flush_tb()
            self.cpu.emu_start(self.symbols[name], STOP, count=instruction_budget)
        except UcError as error:
            pc = self.cpu.reg_read(UC_PPC_REG_PC)
            lr = self.cpu.reg_read(UC_PPC_REG_LR)
            r1 = self.cpu.reg_read(UC_PPC_REG_1)
            r3 = self.cpu.reg_read(UC_PPC_REG_3)
            r4 = self.cpu.reg_read(UC_PPC_REG_4)
            fault = self.invalid_memory_access
            fault_text = (f", invalid_memory=(access={fault[0]}, address={fault[1]:#x}, "
                          f"size={fault[2]}, value={fault[3]:#x})" if fault else "")
            raise RuntimeError(f"UcError in {name}: PC={pc:#x}, LR={lr:#x}, r1={r1:#x}, r3={r3:#x}, r4={r4:#x}{fault_text}: {error}") from error

        if self.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise RuntimeError(f"{name}: instruction budget exhausted")

        kind = self.functions[name][1]
        if kind == "gpr":
            return self.cpu.reg_read(UC_PPC_REG_3)
        if kind == "u64":
            r3 = self.cpu.reg_read(UC_PPC_REG_3)
            r4 = self.cpu.reg_read(UC_PPC_REG_4)
            return (r3 << 32) | r4
        if kind == "fpr":
            val = self.cpu.reg_read(UC_PPC_REG_FPR1)
            double_val = struct.unpack(">d", struct.pack(">Q", val))[0]
            return struct.unpack(">I", struct.pack(">f", float(double_val)))[0]
        return None


class PlayerHarness:
    def __init__(self, dol, elf):
        self.dol = dol
        self.original = PlayerMachine(dol, FUNCTIONS, elf=elf, use_original_symbols=True)
        self.candidate = PlayerMachine(dol, FUNCTIONS, elf=elf, use_original_symbols=False)
        self.compared_calls = {fn: 0 for fn in FUNCTIONS}
        self.patched_original_calls = {fn: 0 for fn in FUNCTIONS}

    def write_both(self, addr, data):
        self.original.cpu.mem_write(addr, data)
        self.candidate.cpu.mem_write(addr, data)

    def read_orig(self, addr, size):
        return self.original.cpu.mem_read(addr, size)

    def read_cand(self, addr, size):
        return self.candidate.cpu.mem_read(addr, size)

    def compare(self, name, *args, fargs=(), stack_words=(), mem_ranges=()):
        span = PLAYER_FUNCTION_SPANS[name]
        address, size = span["address"], span["size"]
        pristine = self.original.dol.read(address, size)
        current = bytes(self.original.cpu.mem_read(address, size))
        patched_target = current != pristine
        exp = self.original.call_ext(name, *args, fargs=fargs, stack_words=stack_words)
        got = self.candidate.call_ext(name, *args, fargs=fargs, stack_words=stack_words)
        if exp != got:
            raise AssertionError(f"{name} return mismatch: expected {exp}, got {got}")
        for addr, size in mem_ranges:
            m_orig = bytes(self.original.cpu.mem_read(addr, size))
            m_cand = bytes(self.candidate.cpu.mem_read(addr, size))
            if m_orig != m_cand:
                for i in range(len(m_orig)):
                    if m_orig[i] != m_cand[i]:
                        diff_off = i
                        break
                raise AssertionError(
                    f"{name} memory mismatch at {addr + diff_off:#x} (offset {diff_off:#x}): "
                    f"orig={m_orig[diff_off]:#x}, cand={m_cand[diff_off]:#x}"
                )
        self.compared_calls[name] += 1
        if patched_target:
            self.patched_original_calls[name] += 1


def setup_fixtures(h: PlayerHarness):
    # Initialize g_pGameGlob pointer at 0x801A5B44
    h.write_both(0x801A5B44, struct.pack(">I", GLOB_BASE))

    # Match state at GLOB_BASE + 0x518
    match_state_addr = 0x815E4000
    h.write_both(GLOB_BASE + 0x518, struct.pack(">I", match_state_addr))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 2)) # arenaId = 2

    # Player structures in g_pGameGlob at GLOB_BASE + 0x520 and PLAYER_BASE
    for pIdx in range(4):
        for base_ptr in (PLAYER_BASE + pIdx * 0xB400, GLOB_BASE + 0x520 + pIdx * 0xB400):
            # Initialize basic player fields
            h.write_both(base_ptr + 0x8740, struct.pack(">B", 0x3B)) # playerState
            h.write_both(base_ptr + 0x87AD, struct.pack(">B", 1))    # throwType
            h.write_both(base_ptr + 0xAFD0, struct.pack(">f", 3.5))  # bodyRadius
            h.write_both(base_ptr + 0xB300, struct.pack(">3f", 10.0, 0.0, 5.0)) # pos
            h.write_both(base_ptr + 0xB382, struct.pack(">B", pIdx)) # playerIndex
            h.write_both(base_ptr + 0xB383, struct.pack(">B", pIdx)) # charId
            h.write_both(base_ptr + 0xB380, struct.pack(">B", pIdx)) # charId at 0xB380
            h.write_both(base_ptr + 0xB2D7, struct.pack(">B", 50))   # strength
            h.write_both(base_ptr + 0xB2D9, struct.pack(">B", 50))   # berserk stat
            h.write_both(base_ptr + 0xB3EC, struct.pack(">B", 0))    # unkB3EC
            h.write_both(base_ptr + 0x87F0 + 1, struct.pack(">B", pIdx)) # shockId
            h.write_both(base_ptr + 0x8770, struct.pack(">I", base_ptr)) # player pointer in CPlayerObject
            h.write_both(base_ptr + 0x8770 + 0x3E, struct.pack(">B", 0x63)) # carried = none
        h.write_both(GLOB_BASE + pIdx * 0xB400 + 0xB8A0, struct.pack(">B", pIdx))

    # Float offsets for CPlayerObject at GLOB_BASE + 0x4F8
    float_offsets_addr = 0x815E0000
    h.write_both(GLOB_BASE + 0x4F8, struct.pack(">I", float_offsets_addr))
    h.write_both(float_offsets_addr, struct.pack(">6f", 1.0, 2.0, 3.0, 4.0, 5.0, 6.0))

    # Shock / Pad glob pointer at GLOB_BASE + 0x4FC
    shock_glob_addr = 0x815E0100
    h.write_both(GLOB_BASE + 0x4FC, struct.pack(">I", shock_glob_addr))

    # Nav pointer at GLOB_BASE + 0x4B8
    nav_addr = 0x815E6000
    h.write_both(GLOB_BASE + 0x4B8, struct.pack(">I", nav_addr))
    h.write_both(nav_addr + 0x7CC, struct.pack(">B", 0))

    # Environment pointer at GLOB_BASE + 0x2D87C
    env_addr = 0x815C0000
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", env_addr))
    # Headswap objects at env_addr + 0x3E40 + headswapIdx * 0x1BB0
    headswap_obj_addr = 0x815D0000
    for hIdx in range(4):
        slot_addr = env_addr + 0x3E40 + hIdx * 0x1BB0
        h.write_both(slot_addr, struct.pack(">I", headswap_obj_addr + hIdx * 0x100))
        h.write_both(headswap_obj_addr + hIdx * 0x100 + 0x7B, struct.pack(">B", hIdx + 1))

    # Environment 2 pointer at GLOB_BASE + 0x2D878
    h.write_both(GLOB_BASE + 0x2D878, struct.pack(">I", 0x815C8000))

    # Audio pointer at GLOB_BASE + 0x2D894
    h.write_both(GLOB_BASE + 0x2D894, struct.pack(">I", 0x815CE000))

    # Prop generator data pointer at GLOB_BASE + 0x4EC
    prop_gen_addr = 0x815E7000
    h.write_both(GLOB_BASE + 0x4EC, struct.pack(">I", prop_gen_addr))
    h.write_both(prop_gen_addr, bytes(0x200))

    # Combat pointer at GLOB_BASE + 0x2D888
    combat_addr = 0x815E8000
    h.write_both(GLOB_BASE + 0x2D888, struct.pack(">I", combat_addr))

    # Players count at GLOB_BASE + 0x2D874 and 0x2D875
    h.write_both(GLOB_BASE + 0x2D874, struct.pack(">B", 2))
    h.write_both(GLOB_BASE + 0x2D875, struct.pack(">B", 2))

    # Match setting unk2D8D8 at GLOB_BASE + 0x2D8D8
    h.write_both(GLOB_BASE + 0x2D8D8, struct.pack(">I", 0))
    h.write_both(GLOB_BASE + 0x2D8D0, struct.pack(">I", 0))
    h.write_both(GLOB_BASE + 0x2D8D4, struct.pack(">I", 0))

    # Global pause at 0x801A5BF8
    h.write_both(0x801A5BF8, struct.pack(">I", 0))

    # Player pointers in list at GLOB_BASE + 0x2D520 + j * 0x38
    for j in range(2):
        slot = GLOB_BASE + 0x2D520 + j * 0x38
        h.write_both(slot + 3, struct.pack(">B", 1)) # subNum = 1
        h.write_both(slot + 0x14, struct.pack(">I", PLAYER_BASE + j * 0xB400))

    # Frame rate at 0x800FC960
    h.write_both(0x800FC960, struct.pack(">I", 60))

    # Memory pointer at 0x801A5C8C
    h.write_both(0x801A5C8C, struct.pack(">I", 0x815F0000))
    h.write_both(0x815F0000, bytes(range(256)))

    # Environment fixtures
    h.write_both(0x816A0000, b"\x00" * 0x100)
    h.write_both(0x801F7D60, struct.pack(">I", 0x816A0100))


    # Audio list head pointer at 0x801AB9B4
    h.write_both(0x801AB9B4, struct.pack(">I", 0x815CB000))
    h.write_both(0x815CB000 + 8, struct.pack(">I", 0x815CB000))


def test_player_rotation_and_grab(h: PlayerHarness):
    p1_addr = PLAYER_BASE
    p2_addr = PLAYER_BASE + 0xB400
    anim_addr = ANIM_BASE
    info_addr = BASIC_INFO_BASE

    # Initialize anim structure
    other_player_ptr_addr = ANIM_BASE + 0x800
    pos_ptr_addr = ANIM_BASE + 0x804
    facing_ptr_addr = ANIM_BASE + 0x810

    h.write_both(pos_ptr_addr, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(facing_ptr_addr, struct.pack(">3f", 0.0, 0.0, 1.0))
    h.write_both(other_player_ptr_addr, struct.pack(">I", p2_addr))

    h.write_both(anim_addr + 0x834, struct.pack(">I", p1_addr))
    h.write_both(anim_addr + 0x848, struct.pack(">I", other_player_ptr_addr))
    h.write_both(anim_addr + 0x84C, struct.pack(">I", info_addr))
    h.write_both(anim_addr + 0x89C, struct.pack(">I", pos_ptr_addr))
    h.write_both(anim_addr + 0x8A0, struct.pack(">I", facing_ptr_addr))

    # Basic info
    h.write_both(info_addr + 2, struct.pack(">B", 0)) # playerIndex
    h.write_both(info_addr + 3, struct.pack(">B", 0)) # charId

    # 1. AnticipateHit__11CPlayerAnimf
    # Case A: otherPlayer is close (distance <= sumRadius) -> should rotate
    h.write_both(p2_addr + 0xB300, struct.pack(">3f", 2.0, 0.0, 2.0))
    h.compare(
        "AnticipateHit__11CPlayerAnimf",
        anim_addr,
        fargs=(5.0,),
        mem_ranges=((anim_addr + 0x8C0, 4), (anim_addr + 0x7E06, 1)),
    )
    # Case B: otherPlayer is far (distance > sumRadius) -> no rotate
    h.write_both(p2_addr + 0xB300, struct.pack(">3f", 50.0, 0.0, 50.0))
    h.compare(
        "AnticipateHit__11CPlayerAnimf",
        anim_addr,
        fargs=(1.0,),
        mem_ranges=((anim_addr + 0x8C0, 4), (anim_addr + 0x7E06, 1)),
    )

    # 2. StartRotationToFaceAngle__11CPlayerAnimf
    for angle in (0.0, 45.0, 90.0, 180.0, 270.0):
        h.compare(
            "StartRotationToFaceAngle__11CPlayerAnimf",
            anim_addr,
            fargs=(angle,),
            mem_ranges=((anim_addr + 0x8C0, 4), (anim_addr + 0x7E06, 1)),
        )

    # 3. StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff
    target_pos_addr = ANIM_BASE + 0x820
    for tx, tz in [(10.0, 10.0), (-5.0, 20.0), (0.0, 0.0)]:
        h.write_both(target_pos_addr, struct.pack(">3f", tx, 0.0, tz))
        h.compare(
            "StartRotationToFacePosition__11CPlayerAnimP5Vec3Ff",
            anim_addr, target_pos_addr,
            fargs=(0.0,),
            mem_ranges=((anim_addr + 0x8C0, 4), (anim_addr + 0x7E06, 1)),
        )

    # 4. StartRotationToFaceOtherPlayer__11CPlayerAnimf
    h.write_both(p2_addr + 0xB300, struct.pack(">3f", 12.0, 0.0, -8.0))
    h.compare(
        "StartRotationToFaceOtherPlayer__11CPlayerAnimf",
        anim_addr,
        fargs=(0.0,),
        mem_ranges=((anim_addr + 0x8C0, 4), (anim_addr + 0x7E06, 1)),
    )

    # 5. SpinByAngle__11CPlayerAnimf
    for delta in (10.0, 45.0, 120.0, 350.0):
        h.compare(
            "SpinByAngle__11CPlayerAnimf",
            anim_addr,
            fargs=(delta,),
            mem_ranges=((facing_ptr_addr, 12),),
        )

    # 6. UpdateRotateToFaceOtherPlayer__11CPlayerAnim
    for diff in (5.0, 45.0, 150.0, 200.0, 300.0):
        h.write_both(anim_addr + 0x8C0, struct.pack(">f", diff))
        h.compare(
            "UpdateRotateToFaceOtherPlayer__11CPlayerAnim",
            anim_addr,
            mem_ranges=((facing_ptr_addr, 12), (anim_addr + 0x8C0, 4)),
        )

    # 7. IsOtherPlayerGrabable__11CPlayerAnim
    # Vulnerable states: 0x3B, 0x16, 0x10, 0x11, 0x09, 0x32, 0x3A
    for state in (0x3B, 0x16, 0x10, 0x11, 0x09, 0x32, 0x3A, 0x00, 0x05, 0x20):
        h.write_both(p2_addr + 0x8740, struct.pack(">B", state))
        h.write_both(p2_addr + 0xB36C, struct.pack(">B", 0))
        h.write_both(p2_addr + 0xB3E0, struct.pack(">I", 0))
        h.compare("IsOtherPlayerGrabable__11CPlayerAnim", anim_addr)

    # Ungrabbable flag test
    h.write_both(p2_addr + 0x8740, struct.pack(">B", 0x3B))
    h.write_both(p2_addr + 0xB3E0, struct.pack(">I", 0x800))
    h.compare("IsOtherPlayerGrabable__11CPlayerAnim", anim_addr)


def test_player_attack_and_anim(h: PlayerHarness):
    p1_addr = PLAYER_BASE
    anim_addr = ANIM_BASE
    info_addr = BASIC_INFO_BASE

    h.write_both(anim_addr + 0x834, struct.pack(">I", p1_addr))
    h.write_both(anim_addr + 0x84C, struct.pack(">I", info_addr))

    # 1. IsCurrentAttackKicking__11CPlayerAnim
    for anim_id in range(12):
        h.write_both(anim_addr + 0x7E04, struct.pack(">B", anim_id))
        h.compare("IsCurrentAttackKicking__11CPlayerAnim", anim_addr)

    # 2. SetCurrentAttackType__11CPlayerAnim
    for mode in (0, 1, 2):
        h.write_both(p1_addr + 0x87EC, struct.pack(">B", mode))
        for anim_id in (0, 1, 2, 3, 4, 5, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x30):
            h.write_both(anim_addr + 0x7E04, struct.pack(">B", anim_id))
            h.compare(
                "SetCurrentAttackType__11CPlayerAnim",
                anim_addr,
                mem_ranges=((anim_addr + 0x92C, 1),),
            )

    # 3. IsThrowAnimReadyToReleaseObject__11CPlayerAnim
    # Case A: wrong anim
    h.write_both(anim_addr + 0x7E04, struct.pack(">B", 5))
    h.write_both(anim_addr + 0x7DFC, struct.pack(">I", 0))
    h.compare("IsThrowAnimReadyToReleaseObject__11CPlayerAnim", anim_addr)

    # Case B: anim 0x12, throwType 1, frame below threshold
    h.write_both(anim_addr + 0x7E04, struct.pack(">B", 0x12))
    h.write_both(anim_addr + 0x7DFC, struct.pack(">I", 0))
    h.write_both(p1_addr + 0x87AD, struct.pack(">B", 1))
    h.write_both(anim_addr + 0x1C40, struct.pack(">H", 1))
    h.compare("IsThrowAnimReadyToReleaseObject__11CPlayerAnim", anim_addr)

    # Case C: anim 0x12, throwType 1, frame above threshold
    h.write_both(anim_addr + 0x1C40, struct.pack(">H", 100))
    h.compare(
        "IsThrowAnimReadyToReleaseObject__11CPlayerAnim",
        anim_addr,
        mem_ranges=((anim_addr + 0x7DFC, 4),),
    )

    # Case D: anim 0x12, throwType 2, frame above threshold
    h.write_both(p1_addr + 0x87AD, struct.pack(">B", 2))
    h.write_both(anim_addr + 0x7DFC, struct.pack(">I", 0))
    h.write_both(anim_addr + 0x1C40, struct.pack(">H", 100))
    h.compare(
        "IsThrowAnimReadyToReleaseObject__11CPlayerAnim",
        anim_addr,
        mem_ranges=((anim_addr + 0x7DFC, 4),),
    )

    # 4. TurnOnOffSkeletonGeometry__11CPlayerAnimb
    for enable in (True, False):
        h.write_both(info_addr + 3, struct.pack(">B", 0)) # char 0
        h.compare(
            "TurnOnOffSkeletonGeometry__11CPlayerAnimb",
            anim_addr, int(enable),
            mem_ranges=((anim_addr + 0x7DFC, 4), (anim_addr + 0x1C52, 2)),
        )

    # Robot Cat character (char 9): geometry toggle skipped
    h.write_both(info_addr + 3, struct.pack(">B", 9))
    h.compare(
        "TurnOnOffSkeletonGeometry__11CPlayerAnimb",
        anim_addr, 1,
        mem_ranges=((anim_addr + 0x7DFC, 4), (anim_addr + 0x1C52, 2)),
    )

    # 5. IsPlayerInvulnerable__11CPlayerAnimb
    # Robot cat super shield
    h.write_both(info_addr + 3, struct.pack(">B", 9))
    h.write_both(p1_addr + 0x87D8, struct.pack(">I", 1))
    h.compare("IsPlayerInvulnerable__11CPlayerAnimb", anim_addr, 0)
    h.write_both(p1_addr + 0x87D8, struct.pack(">I", 0))
    h.compare("IsPlayerInvulnerable__11CPlayerAnimb", anim_addr, 0)

    # Anims with innate invulnerability
    for anim_id in (0x28, 0x36, 0x42, 0x43):
        h.write_both(info_addr + 3, struct.pack(">B", 0))
        h.write_both(anim_addr + 0x7E04, struct.pack(">B", anim_id))
        h.compare("IsPlayerInvulnerable__11CPlayerAnimb", anim_addr, 0)

    # 6. DecharOnCorrectFrame__11CPlayerAnim
    h.write_both(anim_addr + 0x7E04, struct.pack(">B", 0x3C))
    h.write_both(anim_addr + 0x7DEC, struct.pack(">f", 50.0))
    h.write_both(p1_addr + 0xB054 + 0x9C, struct.pack(">I", 1)) # charred flag
    h.compare("DecharOnCorrectFrame__11CPlayerAnim", anim_addr)

    # 7. func_8003C2F4
    for anim_id in (0x38, 0x3E, 0x1D, 0x06, 0x15, 0x4A, 0x50):
        h.write_both(anim_addr + 0x7E04, struct.pack(">B", anim_id))
        h.compare(
            "func_8003C2F4",
            anim_addr,
            mem_ranges=((p1_addr + 0xB3A4, 4),),
        )

    # 8. func_8003C364 and func_8003C3B4
    h.compare(
        "func_8003C364",
        1, 0xFFFF,
        mem_ranges=((0x801A5C38, 4),),
    )
    h.compare(
        "func_8003C3B4",
        mem_ranges=((0x801A5C38, 4),),
    )


def test_audio_and_collision(h: PlayerHarness):
    anim_addr = ANIM_BASE
    info_addr = BASIC_INFO_BASE
    col_addr = COLLISION_BASE

    # 1. StopAudioDueToAnimation__11CPlayerAnim
    for flag in (0, 1):
        h.write_both(anim_addr + 0x7E30, struct.pack(">I", flag))
        h.compare("StopAudioDueToAnimation__11CPlayerAnim", anim_addr)

    # 2. StartRobotcatIdleSound__11CPlayerAnim & StopRobotcatIdleSound__11CPlayerAnim
    # Non-robot cat (char 0)
    h.write_both(info_addr + 3, struct.pack(">B", 0))
    h.compare("StartRobotcatIdleSound__11CPlayerAnim", anim_addr)
    h.compare("StopRobotcatIdleSound__11CPlayerAnim", anim_addr)

    # Robot cat (char 9)
    h.write_both(info_addr + 3, struct.pack(">B", 9))
    h.compare(
        "StartRobotcatIdleSound__11CPlayerAnim",
        anim_addr,
        mem_ranges=((anim_addr + 0x7E24, 4),),
    )
    h.compare(
        "StopRobotcatIdleSound__11CPlayerAnim",
        anim_addr,
        mem_ranges=((anim_addr + 0x7E24, 4),),
    )

    # 3. Initialise__14CPlyrCollisionP15PLYR_BASIC_INFO
    for pIdx in (0, 1, 2, 3):
        h.write_both(info_addr + 2, struct.pack(">B", pIdx))
        h.write_both(info_addr + 3, struct.pack(">B", pIdx * 2))
        h.compare(
            "Initialise__14CPlyrCollisionP15PLYR_BASIC_INFO",
            col_addr, info_addr,
            mem_ranges=((col_addr, 0x44),),
        )

    # 4. func_8003C460
    h.compare(
        "func_8003C460",
        col_addr,
        mem_ranges=((col_addr, 0x44),),
    )


def test_player_hat_and_light(h: PlayerHarness):
    hat_addr = HAT_BASE
    light_addr = LIGHT_BASE

    # 1. Initialise__10CPlayerHatUcUc
    for costumeIdx in (0, 1, 2):
        for pIdx in (0, 1):
            h.compare(
                "Initialise__10CPlayerHatUcUc",
                hat_addr, pIdx, costumeIdx,
                mem_ranges=((hat_addr + 0x30, 4), (hat_addr + 0x54, 1)),
            )

    # 2. Reset__10CPlayerHat
    for hatId in (0, 1, 0x65):
        h.write_both(hat_addr + 0x54, struct.pack(">B", hatId))
        h.write_both(hat_addr + 8, struct.pack(">I", HAT_BASE + 0x80))
        h.compare(
            "Reset__10CPlayerHat",
            hat_addr,
            mem_ranges=((hat_addr + 0x4C, 12),),
        )

    # 3. KnockOff__10CPlayerHat
    # State = 1 (attached)
    h.write_both(hat_addr + 0x54, struct.pack(">B", 1))
    h.write_both(hat_addr + 0x4C, struct.pack(">I", 1))
    h.compare(
        "KnockOff__10CPlayerHat",
        hat_addr,
        mem_ranges=((hat_addr + 0x34, 0x24),),
    )

    # 4. Reset__12CPlayerLightUc
    for pIdx in (0, 1, 2, 3):
        h.compare(
            "Reset__12CPlayerLightUc",
            light_addr, pIdx,
            mem_ranges=((light_addr, 0x2C),),
        )

    # 5. StartDirectionalEffectLight__12CPlayerLightP5Vec3FT1
    color_addr = LIGHT_BASE + 0x80
    dir_addr = LIGHT_BASE + 0x90
    h.write_both(color_addr, struct.pack(">3f", 1.0, 0.5, 0.2))
    h.write_both(dir_addr, struct.pack(">3f", 0.0, 1.0, 0.0))
    h.compare(
        "StartDirectionalEffectLight__12CPlayerLightP5Vec3FT1",
        light_addr, color_addr, dir_addr,
        mem_ranges=((light_addr, 0x2C),),
    )

    # 6. StopDirectionalEffectLight__12CPlayerLight
    h.compare(
        "StopDirectionalEffectLight__12CPlayerLight",
        light_addr,
        mem_ranges=((light_addr + 0x28, 4),),
    )

    # 7. ModifyAmbientLight__12CPlayerLightP5Vec3FUc
    delta_addr = LIGHT_BASE + 0xA0
    h.write_both(delta_addr, struct.pack(">3f", 0.2, 0.1, -0.1))
    for mode in (0, 1, 2, 3):
        h.compare(
            "ModifyAmbientLight__12CPlayerLightP5Vec3FUc",
            light_addr, delta_addr, mode,
            mem_ranges=((light_addr + 0x1C, 12),),
        )

def test_extended_player_and_facial(h: PlayerHarness):
    anim_addr = ANIM_BASE
    p1_addr = PLAYER_BASE
    p2_addr = OTHER_PLAYER_BASE
    info_addr = BASIC_INFO_BASE
    hat_addr = HAT_BASE
    facial_addr = FACIAL_BASE
    geom_addr = GEOM_BASE

    # 1. IsPlayerInRangeForGrab__11CPlayerAnim
    h.write_both(p1_addr + 0xAFD0, struct.pack(">f", 5.0))
    h.write_both(p2_addr + 0xAFD0, struct.pack(">f", 5.0))
    h.write_both(p1_addr + 0xB300, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(p2_addr + 0xB300, struct.pack(">3f", 10.0, 0.0, 0.0))
    h.compare("IsPlayerInRangeForGrab__11CPlayerAnim", anim_addr)
    h.write_both(p2_addr + 0xB300, struct.pack(">3f", 30.0, 0.0, 0.0))
    h.compare("IsPlayerInRangeForGrab__11CPlayerAnim", anim_addr)

    # 2. func_800368C0
    h.compare("func_800368C0", anim_addr)

    # 3. CheckFootfalls__11CPlayerAnim
    h.write_both(info_addr + 3, struct.pack(">B", 0))
    for anim_id, frame in [(8, 5), (7, 6), (0x2F, 4), (0x10, 0)]:
        h.write_both(anim_addr + 0x7E04, struct.pack(">B", anim_id))
        h.write_both(anim_addr + 0x7DFC, struct.pack(">I", 0))
        h.write_both(anim_addr + 0x1C40, struct.pack(">H", frame))
        h.compare(
            "CheckFootfalls__11CPlayerAnim",
            anim_addr,
            mem_ranges=((anim_addr + 0x7DFC, 4),),
        )

    # 4. Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc
    func_data_addr = FACIAL_BASE + 0x80
    data_addr = FACIAL_BASE + 0xC0
    for charId in (0, 1, 2, 9):
        h.compare(
            "Reset__11CFacialAnimP23CHARACTER_FUNCTION_DATAPUcUc",
            facial_addr, func_data_addr, data_addr, charId,
            mem_ranges=((facial_addr, 0x40), (func_data_addr + 0x2E, 2)),
        )

    # 5. SetBlendFactorsForDesiredExpression__11CFacialAnim
    for expr in (0, 1, 2, 3, 4, 0xFF):
        h.write_both(facial_addr + 0x38, struct.pack(">B", expr))
        h.compare(
            "SetBlendFactorsForDesiredExpression__11CFacialAnim",
            facial_addr,
            mem_ranges=((facial_addr + 0x1C, 20),),
        )

    # 6. NewExpression__11CFacialAnimUc
    h.write_both(facial_addr + 0x39, struct.pack(">B", 0))
    h.write_both(facial_addr + 0x38, struct.pack(">B", 6))
    for expr in (0, 1, 2, 3, 4, 5, 6):
        h.compare(
            "NewExpression__11CFacialAnimUc",
            facial_addr, expr,
            mem_ranges=((facial_addr + 0x1C, 28),),
        )

    # 7. func_8003CF44
    h.compare("func_8003CF44", geom_addr)

    # 8. Process__10CPlayerHat
    h.write_both(hat_addr + 0x54, struct.pack(">B", 1))
    h.write_both(hat_addr + 0x4C, struct.pack(">I", 0))
    h.write_both(hat_addr + 0x50, struct.pack(">h", 100))
    h.write_both(hat_addr + 0x53, struct.pack(">B", 0))
    h.write_both(hat_addr + 0x34, struct.pack(">3f", 1.0, 5.0, -1.0))
    h.write_both(hat_addr + 0x40, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.compare(
        "Process__10CPlayerHat",
        hat_addr,
        mem_ranges=((hat_addr + 0x34, 0x20),),
    )

    # 9. PLYR_AddInCollisionInputs__FUlUi
    for hi, lo, flag in [
        (0x00000001, 0x00000000, 2),
        (0x00000001, 0x00000000, 0),
        (0x00000001, 0x00000000, 1),
        (0x12345678, 0x87654321, 2),
        (0x12345678, 0x87654321, 0),
        (0x12345678, 0x87654321, 4),
    ]:
        h.compare("PLYR_AddInCollisionInputs__FUlUi", hi, lo, flag)

    # 10. func_8003E1B0 & func_8003E338
    h.compare("func_8003E1B0", 1, 0xFFFF, mem_ranges=((0x801A5C3C, 72),))
    h.compare("func_8003E338", mem_ranges=((0x801A5C3C, 72),))


def test_combat_and_stats(h: PlayerHarness):
    obj_addr = 0x815B0000
    shock_addr = 0x81590000
    stats_addr = 0x815A0000
    info_addr = BASIC_INFO_BASE

    # 1. func_8003EA80
    h.write_both(0x801A5C8C, struct.pack(">I", 0x815F0000))
    h.write_both(0x815F0000, b"0123456789abcdef")
    h.compare("func_8003EA80", 0x815F8000, 16, mem_ranges=((0x801A5C8C, 4), (0x815F8000, 16)))

    # 2. LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv
    h.compare("LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv", info_addr, 0x815A0000, mem_ranges=((0x801A5C8C, 4),))
    h.compare("LoadCharacterFromMemory__FP24CHARACTERSET_INFORMATIONPv", info_addr, 0, mem_ranges=((0x801A5C8C, 4),))

    # 3. PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION
    filename_addr = 0x815E0200
    h.write_both(filename_addr, b"TEST.GCD\0")
    h.compare("PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION", filename_addr, info_addr)

    # 4. func_800449D8 & func_80044A28
    h.compare("func_800449D8", 1, 0xFFFF, mem_ranges=((0x801A5C90, 4),))
    h.compare("func_800449D8", 0, 0xFFFF, mem_ranges=((0x801A5C90, 4),))
    h.compare("func_800449D8", 1, 0x1234, mem_ranges=((0x801A5C90, 4),))
    h.compare("func_80044A28", mem_ranges=((0x801A5C90, 4),))

    # 5. Initialise__13CPlayerObjectUc
    for pIdx in (0, 1):
        h.write_both(PLAYER_BASE + pIdx * 0xB400 + 0xB3EC, struct.pack(">B", pIdx))
        h.compare("Initialise__13CPlayerObjectUc", obj_addr, pIdx, mem_ranges=((obj_addr, 0x50),))

    # 6. PickupHeadswap__13CPlayerObjectUc
    for headswapIdx in (0, 1, 2):
        h.compare("PickupHeadswap__13CPlayerObjectUc", obj_addr, headswapIdx, mem_ranges=((obj_addr, 0x50),))

    # 7. SetCarriedTranslation__13CPlayerObjectP5Vec3F
    trans_addr = 0x815E0300
    for vec in ((1.0, 2.0, 3.0), (-5.0, 12.0, 0.5)):
        h.write_both(trans_addr, struct.pack(">3f", *vec))
        h.compare("SetCarriedTranslation__13CPlayerObjectP5Vec3F", obj_addr, trans_addr, mem_ranges=((obj_addr + 8, 12),))

    # 8. func_8004577C
    for ctype, unk3f in [(0x63, 0), (0x63, 1), (0x01, 0), (0x01, 1), (0x01, 2), (0x01, 5)]:
        h.write_both(obj_addr + 0x3E, struct.pack(">B", ctype))
        h.write_both(obj_addr + 0x3F, struct.pack(">B", unk3f))
        h.compare("func_8004577C", obj_addr)

    # 9. IsCarriedObjWeapon__13CPlayerObject
    for ctype, unk3f in [(0x63, 2), (0x01, 1), (0x01, 2), (0x01, 3), (0x01, 4), (0x01, 5)]:
        h.write_both(obj_addr + 0x3E, struct.pack(">B", ctype))
        h.write_both(obj_addr + 0x3F, struct.pack(">B", unk3f))
        h.compare("IsCarriedObjWeapon__13CPlayerObject", obj_addr)

    # 10. IsCarriedObjOtherPlayer__13CPlayerObject
    out_idx_addr = 0x815E0400
    other_player_addr = PLAYER_BASE + 0xB400
    h.write_both(obj_addr + 0x48, struct.pack(">I", other_player_addr))
    h.write_both(other_player_addr + 0xB382, struct.pack(">B", 3))

    h.write_both(obj_addr + 0x3E, struct.pack(">H", 0xC763))
    h.compare("IsCarriedObjOtherPlayer__13CPlayerObject", obj_addr, out_idx_addr, mem_ranges=((out_idx_addr, 1),))
    h.compare("IsCarriedObjOtherPlayer__13CPlayerObject", obj_addr, 0)

    h.write_both(obj_addr + 0x3E, struct.pack(">H", 0x0102))
    h.compare("IsCarriedObjOtherPlayer__13CPlayerObject", obj_addr, out_idx_addr)

    # 11. PickupOtherPlayer__13CPlayerObject
    other_p_addr = PLAYER_BASE + 0xB400
    h.write_both(obj_addr + 0, struct.pack(">I", PLAYER_BASE))
    h.compare("PickupOtherPlayer__13CPlayerObject", obj_addr, other_p_addr,
              mem_ranges=((obj_addr, 0x50), (other_p_addr + 0xB3E0, 4), (other_p_addr + 0xB3A0, 4), (other_p_addr + 0xB3ED, 1), (PLAYER_BASE + 0x87E4, 2)))

    # 12. func_800466A0
    for sId in (0, 1, 0x63):
        h.compare("func_800466A0", shock_addr, sId, 2, 0, mem_ranges=((shock_addr, 0x10),))

    # 13. StopShocks__12CPlayerShock
    for sId in (0x63, 1, 2):
        h.write_both(shock_addr + 1, struct.pack(">B", sId))
        h.compare("StopShocks__12CPlayerShock", shock_addr, mem_ranges=((shock_addr, 0x10),))

    # 14. Start__12CPlayerShockUc
    for sId, stype, active, unk06 in [
        (0x63, 1, 0xFF, 0),
        (1, 0xFF, 0xFF, 0),
        (1, 2, 1, 0),
        (1, 7, 0xFF, 0),
        (1, 2, 0xFF, 1),
        (1, 2, 0xFF, 0),
        (1, 5, 0xFF, 0),
    ]:
        h.write_both(shock_addr + 1, struct.pack(">B", sId))
        h.write_both(shock_addr + 3, struct.pack(">B", active))
        h.write_both(shock_addr + 6, struct.pack(">B", unk06))
        h.compare("Start__12CPlayerShockUc", shock_addr, stype, mem_ranges=((shock_addr, 0x10),))

    # 15. SHK_DisableAll__Fv
    h.compare("SHK_DisableAll__Fv")

    # 16. ScoreBerserkPoints__12CPlayerStatsf
    h.write_both(stats_addr + 0, struct.pack(">B", 0))
    p0_addr = GLOB_BASE + 0x520
    for p in (PLAYER_BASE, p0_addr):
        h.write_both(p + 0xB2D9, struct.pack(">B", 50))
    for berserkActive in (0, 1):
        for unkB3EC in (0, 1):
            h.write_both(stats_addr + 0x1C, struct.pack(">I", berserkActive))
            h.write_both(stats_addr + 0x18, struct.pack(">f", 20.0))
            for p in (PLAYER_BASE, p0_addr):
                h.write_both(p + 0xB3EC, struct.pack(">B", unkB3EC))
                h.write_both(p + 0x938, struct.pack(">I", 1))
                h.write_both(p + 0xB383, struct.pack(">B", 1))
            for pts in (10.0, 50.0, 150.0):
                h.compare("ScoreBerserkPoints__12CPlayerStatsf", stats_addr, fargs=(pts,), mem_ranges=((stats_addr + 0x18, 4),))

    # 17. func_80047E10
    h.write_both(stats_addr + 0x0C, struct.pack(">2fB", 12.0, 34.0, 5))
    h.compare("func_80047E10", stats_addr, mem_ranges=((stats_addr + 0x0C, 12),))

    # 18. func_80047098
    for pIdx in (0, 1):
        for unk2D8D8 in (0, 1):
            h.write_both(GLOB_BASE + 0x2D8D8, struct.pack(">I", unk2D8D8))
            h.compare("func_80047098", stats_addr, pIdx, mem_ranges=((stats_addr, 0x34),))

    # 19. func_8004715C
    h.compare("func_8004715C", stats_addr)

    # 20. TagRechargeHealth__12CPlayerStats
    for hp in (20.0, 50.0, 99.99, 100.0, 120.0):
        h.write_both(stats_addr + 0x24, struct.pack(">f", hp))
        h.write_both(stats_addr + 0x2C, struct.pack(">f", hp))
        h.compare("TagRechargeHealth__12CPlayerStats", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))


def test_batch_6(h: PlayerHarness):
    stats_addr = 0x815A0000
    shock_addr = 0x81590000
    dummy_obj = 0x815B8000
    dummy_struct = 0x815E6000
    player0_addr = GLOB_BASE + 0x520
    match_state_addr = 0x815E4000

    # 1. func_8004664C
    h.write_both(dummy_obj + 0x2768, struct.pack(">I", PLAYER_BASE))
    for flags in (0, 0x10000):
        h.write_both(PLAYER_BASE + 0xB3E0, struct.pack(">I", flags))
        h.compare("func_8004664C", dummy_obj)

    # 2. func_80046984
    for shockId, unk06, activeType, unk07 in [
        (0x63, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 0xFF, 0),
        (0, 0, 0, 0xFF),
        (0, 0, 1, 2),
        (1, 0, 2, 3),
    ]:
        h.write_both(shock_addr, struct.pack(">4BH2B2I", 0, shockId, 0, activeType, 0, unk06, unk07, 0, 0))
        h.compare("func_80046984", shock_addr, mem_ranges=((shock_addr, 0x10),))

    # 3. func_80046A94
    h.write_both(GLOB_BASE + 0x2D874, struct.pack(">B", 2))
    h.write_both(GLOB_BASE + 0x520 + 0x87F0 + 1, struct.pack(">B", 1))
    h.write_both(GLOB_BASE + 0x520 + 0xB400 + 0x87F0 + 1, struct.pack(">B", 2))
    for flag in (0, 1):
        for pause in (0, 1):
            h.write_both(0x801A5BF8, struct.pack(">I", pause))
            h.compare(
                "func_80046A94", flag,
                mem_ranges=((GLOB_BASE + 0x520 + 0x87F0, 0x10), (GLOB_BASE + 0x520 + 0xB400 + 0x87F0, 0x10)),
            )

    # 4. SHK_Pause__Fv
    h.write_both(GLOB_BASE + 0x2D875, struct.pack(">B", 2))
    h.compare(
        "SHK_Pause__Fv",
        mem_ranges=((PLAYER_BASE + 0x87FC, 4), (PLAYER_BASE + 0xB400 + 0x87FC, 4)),
    )

    # 5. SHK_Unpause__Fv
    h.write_both(GLOB_BASE + 0x2D875, struct.pack(">B", 2))
    for pause in (0, 1):
        h.write_both(0x801A5BF8, struct.pack(">I", pause))
        h.compare(
            "SHK_Unpause__Fv",
            mem_ranges=((PLAYER_BASE + 0x87F0, 0x10), (PLAYER_BASE + 0xB400 + 0x87F0, 0x10)),
        )

    # 6. func_80046CFC
    h.compare("func_80046CFC", stats_addr, mem_ranges=((stats_addr, 0x34),))

    # 7. EndBerserk__12CPlayerStats
    h.write_both(stats_addr + 0, struct.pack(">B", 0)) # playerIndex = 0
    # Case A: isBerserkActive = 0
    h.write_both(stats_addr + 0x1C, struct.pack(">I", 0))
    h.compare("EndBerserk__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x34),))

    # Case B: isBerserkActive = 1, charId = 0, arenaId = 1, unk2D8D8 = 0
    h.write_both(stats_addr + 0x1C, struct.pack(">I", 1))
    h.write_both(stats_addr + 0x20, struct.pack(">h", 100))
    h.write_both(stats_addr + 0x22, struct.pack(">B", 5))
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 0))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 1))
    h.write_both(GLOB_BASE + 0x2D8D8, struct.pack(">I", 0))
    h.compare(
        "EndBerserk__12CPlayerStats", stats_addr,
        mem_ranges=((stats_addr, 0x34), (0x815E8000 + 0x78, 4)),
    )

    # Case C: isBerserkActive = 1, charId = 8, unk5BF = 2 -> sets lbl_8017F108 = 1
    h.write_both(stats_addr + 0x1C, struct.pack(">I", 1))
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 8))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 2))
    h.write_both(0x8017F108, struct.pack(">I", 0))
    h.compare(
        "EndBerserk__12CPlayerStats", stats_addr,
        mem_ranges=((stats_addr, 0x34), (0x8017F108, 4), (0x815E8000 + 0x78, 4)),
    )

    # Case D: isBerserkActive = 1, charId = 9 (RobotCat)
    h.write_both(stats_addr + 0x1C, struct.pack(">I", 1))
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 9))
    h.compare(
        "EndBerserk__12CPlayerStats", stats_addr,
        mem_ranges=((stats_addr, 0x34), (0x815E8000 + 0x78, 4)),
    )

    # Case E: isBerserkActive = 1, charId = 0, unk2D8D8 = 1
    h.write_both(stats_addr + 0x1C, struct.pack(">I", 1))
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 0))
    h.write_both(GLOB_BASE + 0x2D8D8, struct.pack(">I", 1))
    h.compare(
        "EndBerserk__12CPlayerStats", stats_addr,
        mem_ranges=((stats_addr, 0x34), (0x815E8000 + 0x78, 4)),
    )
    h.write_both(GLOB_BASE + 0x2D8D8, struct.pack(">I", 0))

    # 8. StartBerserk__12CPlayerStats
    h.write_both(stats_addr + 0, struct.pack(">B", 0))
    # StartGenericSound reads the audio bank at +0x1D. Give both machines a
    # valid audio object whose no-bank sentinel makes the sound handle empty;
    # leaving this pointer uninitialized lets prior test data become a bogus
    # event pointer and makes the candidate refcount path read address 0x46.
    audio_addr = 0x815F0000
    h.write_both(GLOB_BASE + 0x2D894, struct.pack(">I", audio_addr))
    h.write_both(audio_addr + 0x1D, struct.pack(">B", 0xC7))
    # Case A: charId = 0
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 0))
    h.compare("StartBerserk__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x34),))

    # Case B: charId = 9
    h.write_both(player0_addr + 0xB383, struct.pack(">B", 9))
    h.write_both(player0_addr + 0x87A0, struct.pack(">f", 0.0))
    h.compare(
        "StartBerserk__12CPlayerStats", stats_addr,
        mem_ranges=((stats_addr, 0x34), (player0_addr + 0x87A0, 4)),
    )

    # 9. ModifyDamageAmountByCharacterStrength__12CPlayerStatsUs
    h.write_both(stats_addr + 0, struct.pack(">B", 0))
    for dmg in (10, 50, 100):
        for strength in (20, 50, 80, 100):
            h.write_both(player0_addr + 0xB2D7, struct.pack(">B", strength))
            h.compare("ModifyDamageAmountByCharacterStrength__12CPlayerStatsUs", stats_addr, dmg)

    # 10. func_800474FC
    h.write_both(stats_addr + 0, struct.pack(">B", 0))
    # Case A: unkB38C = 0 (no decay)
    h.write_both(player0_addr + 0xB38C, struct.pack(">I", 0))
    h.write_both(stats_addr + 0x24, struct.pack(">f", 80.0))
    h.write_both(stats_addr + 0x2C, struct.pack(">f", 80.0))
    h.compare("func_800474FC", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))

    # Case B: unkB38C = 1, unk2D8D4 = 1
    h.write_both(player0_addr + 0xB38C, struct.pack(">I", 1))
    h.write_both(GLOB_BASE + 0x2D8D4, struct.pack(">I", 1))
    h.compare("func_800474FC", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))
    h.write_both(GLOB_BASE + 0x2D8D4, struct.pack(">I", 0))

    # Case C: unkB38C = 1, unk2D8D0 = 1
    h.write_both(player0_addr + 0xB38C, struct.pack(">I", 1))
    h.write_both(GLOB_BASE + 0x2D8D0, struct.pack(">I", 1))
    h.compare("func_800474FC", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))
    h.write_both(GLOB_BASE + 0x2D8D0, struct.pack(">I", 0))

    # Case D: unkB38C = 1, health = 80.0f
    h.write_both(player0_addr + 0xB38C, struct.pack(">I", 1))
    h.write_both(stats_addr + 0x24, struct.pack(">f", 80.0))
    h.write_both(stats_addr + 0x2C, struct.pack(">f", 80.0))
    h.compare("func_800474FC", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))

    # Case E: unkB38C = 1, health = 0.5f (clamps to 1.0f)
    h.write_both(stats_addr + 0x24, struct.pack(">f", 0.5))
    h.write_both(stats_addr + 0x2C, struct.pack(">f", 0.5))
    h.compare("func_800474FC", stats_addr, mem_ranges=((stats_addr + 0x24, 4), (stats_addr + 0x2C, 4)))

    # 11. func_80047C9C
    for hp in (20.0, 95.0):
        for heal in (10, 50, 100):
            h.write_both(stats_addr + 0x24, struct.pack(">f", hp))
            h.compare("func_80047C9C", stats_addr, heal, mem_ranges=((stats_addr + 0x24, 4),))

    # 12. func_80047E2C
    h.write_both(dummy_struct, bytes(range(0x38)))
    h.compare("func_80047E2C", dummy_struct, mem_ranges=((dummy_struct, 0x38),))

    # 13. func_80048218
    p0 = PLAYER_BASE
    p1 = PLAYER_BASE + 0xB400
    p2 = GLOB_BASE + 0x520
    h.write_both(p0 + 0xB388, struct.pack(">I", 1))
    h.write_both(p1 + 0xB388, struct.pack(">I", 0))
    h.write_both(p2 + 0xB388, struct.pack(">I", 1))
    h.write_both(dummy_struct + 1, struct.pack(">B", 3)) # num = 3
    h.write_both(dummy_struct + 8, struct.pack(">3I", p0, p1, p2))
    h.compare("func_80048218", dummy_struct, mem_ranges=((dummy_struct, 0x38),))

    # 14. func_800482A8
    h.write_both(dummy_struct + 8, struct.pack(">2I", p0, p1))
    # Case A: w0 != 0x00020101
    h.write_both(dummy_struct, struct.pack(">I", 0x00010101))
    h.compare("func_800482A8", dummy_struct)

    # Case B: w0 == 0x00020101, num = 1
    h.write_both(dummy_struct, struct.pack(">I", 0x00020101))
    h.write_both(dummy_struct + 1, struct.pack(">B", 1))
    h.compare("func_800482A8", dummy_struct)

    # Case C: w0 == 0x00020101, num = 2, idx = 0, other = p1, playerFlags = 0x1000
    h.write_both(dummy_struct + 1, struct.pack(">B", 2))
    h.write_both(dummy_struct + 0x24, struct.pack(">B", 0))
    h.write_both(p1 + 0xB3E0, struct.pack(">I", 0x1000))
    h.compare("func_800482A8", dummy_struct)

    # Case D: playerFlags = 0, val = 0.0f <= 0.0f
    h.write_both(p1 + 0xB3E0, struct.pack(">I", 0))
    h.write_both(p1 + 0x87E0, struct.pack(">f", 0.0))
    h.compare("func_800482A8", dummy_struct)

    # Case E: val = 5.0f > 0.0f
    h.write_both(p1 + 0x87E0, struct.pack(">f", 5.0))
    h.compare("func_800482A8", dummy_struct)

    # Case F: idx = 1, other = p0, val = 10.0f
    h.write_both(dummy_struct + 0x24, struct.pack(">B", 1))
    h.write_both(p0 + 0xB3E0, struct.pack(">I", 0))
    h.write_both(p0 + 0x87E0, struct.pack(">f", 10.0))
    h.compare("func_800482A8", dummy_struct)

    # 15. func_80048D3C
    h.write_both(dummy_struct + 3, struct.pack(">B", 2)) # count = 2
    h.write_both(dummy_struct + 0x14, struct.pack(">2I", p0, p1))
    h.write_both(p0 + 0xB394, struct.pack(">I", 0x11223344))
    h.write_both(p1 + 0xB394, struct.pack(">I", 0x55667788))
    h.compare("func_80048D3C", dummy_struct, mem_ranges=((p0 + 0xB3A0, 4), (p1 + 0xB3A0, 4)))
    h.write_both(p0 + 0xB394, struct.pack(">I", 0))
    h.write_both(p1 + 0xB394, struct.pack(">I", 0))

    # 16. func_80048DA8
    h.write_both(dummy_struct + 1, struct.pack(">B", 2)) # count = 2
    h.write_both(dummy_struct + 8, struct.pack(">2I", p0, p1))
    h.write_both(p0 + 0x8738, struct.pack(">I", 0x10))
    h.write_both(p1 + 0x8738, struct.pack(">I", 0))
    h.write_both(p0 + 0xB3E6, struct.pack(">H", 0x1234))
    h.write_both(p1 + 0xB3E6, struct.pack(">H", 0x5678))
    h.compare("func_80048DA8", dummy_struct, mem_ranges=((p0 + 0xB3E6, 2), (p1 + 0xB3E6, 2)))


def test_batch_7(h: PlayerHarness):
    tex_addr = 0x815E2000
    char_info = 0x815E3000
    pancake_info = 0x815E3500
    ai_addr = 0x815E5000
    dummy_struct = 0x815E6000
    pancake_addr = 0x815E7000
    stats_addr = 0x815E8500
    arr_addr = 0x815EA000
    match_state_addr = 0x815E4000
    p0 = PLAYER_BASE
    p1 = PLAYER_BASE + 0xB400
    p2 = GLOB_BASE + 0x520
    info_addr = BASIC_INFO_BASE

    # 1. Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc
    h.write_both(tex_addr, b"\x00" * 0x280)
    h.compare("Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc", tex_addr, char_info, 0, 0, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr, b"\x00" * 0x280)
    h.compare("Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc", tex_addr, char_info, 1, 0, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr, b"\x00" * 0x280)
    h.compare("Initialise__8CTexSwapP24CHARACTERSET_INFORMATIONUcUc", tex_addr, char_info, 1, 1, mem_ranges=((tex_addr, 0x280),))

    # 2. SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x90, struct.pack(">2B", 0, 0))
    h.compare("SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION", tex_addr, pancake_info, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x90, struct.pack(">2B", 0, 0))
    h.compare("SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION", tex_addr, pancake_info, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x90, struct.pack(">2B", 2, 2))
    h.compare("SetupPancakeTextures__8CTexSwapP24CHARACTERSET_INFORMATION", tex_addr, pancake_info, mem_ranges=((tex_addr, 0x280),))

    # 3. func_8004909C
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 0))
    h.compare("func_8004909C", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 1))
    h.compare("func_8004909C", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 4. SwapToCharredTextures__8CTexSwap
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 1))
    h.compare("SwapToCharredTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 1))
    h.compare("SwapToCharredTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 5. SwapToAltTextures__8CTexSwap
    h.write_both(tex_addr + 0x98, struct.pack(">I", 1))
    h.compare("SwapToAltTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 0))
    h.compare("SwapToAltTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 6. SwapToAltPancakeTextures__8CTexSwap
    h.write_both(tex_addr + 0xA0, struct.pack(">I", 1))
    h.compare("SwapToAltPancakeTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0xA0, struct.pack(">I", 0))
    h.write_both(tex_addr + 0x94, struct.pack(">B", 2))
    h.write_both(tex_addr + 0x93, struct.pack(">B", 0))
    h.compare("SwapToAltPancakeTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 7. UndoCharredTextures__8CTexSwap
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 0))
    h.compare("UndoCharredTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 0))
    h.compare("UndoCharredTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x9C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x27C, struct.pack(">I", 1))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 0))
    h.compare("UndoCharredTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 8. UndoAltTextures__8CTexSwap
    h.write_both(tex_addr + 0x98, struct.pack(">I", 0))
    h.compare("UndoAltTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))
    h.write_both(tex_addr + 0x98, struct.pack(">I", 1))
    h.compare("UndoAltTextures__8CTexSwap", tex_addr, mem_ranges=((tex_addr, 0x280),))

    # 9. Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc
    h.write_both(info_addr + 2, struct.pack(">2B", 0, 0))
    h.write_both(ai_addr, b"\x00" * 0x100)
    h.compare("Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc", ai_addr, info_addr, 3, 7, mem_ranges=((ai_addr, 0x100),))
    h.compare("Inititalise__12CCharacterAIP15PLYR_BASIC_INFOUcUc", ai_addr, info_addr, 0, 0, mem_ranges=((ai_addr, 0x100),))

    # 10. func_80049E34
    h.write_both(ai_addr, b"\x00" * 0x60)
    h.compare("func_80049E34", ai_addr, mem_ranges=((ai_addr, 0x60),))

    # 11. PowerupInput__12CPlayerStats
    h.write_both(stats_addr, struct.pack(">B", 0)) # playerIndex = 0
    # Case A: charId == 9
    h.write_both(GLOB_BASE + 0x520 + 0xB383, struct.pack(">B", 9))
    h.compare("PowerupInput__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x30),))
    # Case B: charId != 9, unk2D8B4 == 0
    h.write_both(GLOB_BASE + 0x520 + 0xB383, struct.pack(">B", 0))
    h.write_both(GLOB_BASE + 0x2D8B4, struct.pack(">I", 0))
    h.compare("PowerupInput__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x30),))
    # Case C: unk2D8B4 != 0, unk14 == 0
    h.write_both(GLOB_BASE + 0x2D8B4, struct.pack(">I", 1))
    h.write_both(stats_addr + 0x14, struct.pack(">I", 0))
    h.compare("PowerupInput__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x30),))
    # Case D: unk2D8B4 != 0, unk14 == 1, isBerserkActive == 0
    h.write_both(stats_addr + 0x14, struct.pack(">I", 1))
    h.write_both(stats_addr + 0x0C, struct.pack(">f", 50.0))
    h.write_both(stats_addr + 0x23, struct.pack(">B", 0))
    h.write_both(GLOB_BASE + 0x520 + 0xB2DA, struct.pack(">B", 40))
    h.compare("PowerupInput__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x30),))
    # Case E: unk14 == 1, isBerserkActive == 1
    h.write_both(stats_addr + 0x23, struct.pack(">B", 1))
    h.write_both(stats_addr + 0x0C, struct.pack(">f", 99.0))
    h.compare("PowerupInput__12CPlayerStats", stats_addr, mem_ranges=((stats_addr, 0x30),))

    # 12. func_80047EA8
    h.write_both(arr_addr, struct.pack(">3I", p0, p1, p2))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 0))
    h.compare("func_80047EA8", dummy_struct, 1, 2, 2, arr_addr, mem_ranges=((dummy_struct, 0x38), (p0 + 0xB356, 2), (p1 + 0xB356, 2)))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 2))
    h.compare("func_80047EA8", dummy_struct, 1, 2, 1, arr_addr, mem_ranges=((dummy_struct, 0x38), (p0 + 0xB356, 2), (p1 + 0xB356, 2)))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 1))
    h.compare("func_80047EA8", dummy_struct, 0, 1, 1, arr_addr, mem_ranges=((dummy_struct, 0x38), (p0 + 0xB356, 2)))

    # 13. func_80048060
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 0))
    h.write_both(dummy_struct, struct.pack(">4B", 0, 2, 1, 1))
    h.write_both(dummy_struct + 8, struct.pack(">2I", p0, p1))
    h.write_both(dummy_struct + 0x28, struct.pack(">B", 0))
    h.compare("func_80048060", dummy_struct, mem_ranges=((dummy_struct, 0x38), (p0 + 0x8740, 4), (p1 + 0x8740, 4)))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 2))
    h.write_both(dummy_struct, struct.pack(">4B", 1, 2, 2, 2))
    h.write_both(dummy_struct + 8, struct.pack(">2I", p0, p1))
    h.write_both(dummy_struct + 0x28, struct.pack(">B", 1))
    h.compare("func_80048060", dummy_struct, mem_ranges=((dummy_struct, 0x38), (p0 + 0x8740, 4), (p1 + 0x8740, 4)))

    # 14. Initialise__8CPancakeP15PLYR_BASIC_INFO
    h.write_both(info_addr + 2, struct.pack(">2B", 0, 0))
    h.write_both(pancake_addr, b"\x00" * 0x2800)
    h.compare("Initialise__8CPancakeP15PLYR_BASIC_INFO", pancake_addr, info_addr, mem_ranges=((pancake_addr + 0x2700, 0x90), (pancake_addr + 0x26F8, 8)))
    h.write_both(info_addr + 2, struct.pack(">2B", 0, 2))
    h.write_both(GLOB_BASE + 0x520 + 0x8743, struct.pack(">B", 2))
    h.compare("Initialise__8CPancakeP15PLYR_BASIC_INFO", pancake_addr, info_addr, mem_ranges=((pancake_addr + 0x2700, 0x90), (pancake_addr + 0x26F8, 8)))

    # 15. StartPancake__8CPancake
    h.write_both(pancake_addr + 0x2768, struct.pack(">I", p0))
    h.compare("StartPancake__8CPancake", pancake_addr, mem_ranges=((pancake_addr + 0x2710, 0x80), (p0 + 0xB31C, 4), (p0 + 0xB3E0, 4)))

    # 16. PreRenderProcess__8CPancake
    h.write_both(pancake_addr + 0x2770, struct.pack(">I", 0x12345678))
    h.write_both(pancake_addr + 0x2714, struct.pack(">H", 5))
    h.write_both(pancake_addr + 0x2716, struct.pack(">H", 10))
    h.write_both(pancake_addr + 0x2710, struct.pack(">f", 1.5))
    h.write_both(pancake_addr + 0x271A, struct.pack(">H", 20))
    h.compare("PreRenderProcess__8CPancake", pancake_addr, mem_ranges=((pancake_addr + 0x26F8, 8),))


def test_batch_8(h: PlayerHarness):
    p0 = PLAYER_BASE
    p1 = OTHER_PLAYER_BASE
    info0 = BASIC_INFO_BASE
    anim0 = ANIM_BASE

    # 1. func_8003CE3C
    hat_cache_addr = 0x815E1000
    geom_buf = 0x815E1400
    h.write_both(hat_cache_addr, b"\x00" * 0x280)
    h.write_both(geom_buf, b"\x11" * 0x400)
    h.write_both(0x801AB980 + 8, struct.pack(">I", geom_buf))
    h.compare("func_8003CE3C", hat_cache_addr, mem_ranges=((hat_cache_addr, 0x278),))

    # 2. PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc
    waggle_addr = 0x815E2000
    h.write_both(waggle_addr, struct.pack(">2B", 0, 0))
    h.compare("PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc", 0, waggle_addr, 0, mem_ranges=((waggle_addr, 2),))
    h.compare("PLYR_CheckStickWaggle__FP7CPlayerP12STICK_WAGGLEUc", 0, waggle_addr, 1, mem_ranges=((waggle_addr, 2),))

    # 3. PLYR_CheckRightStickInput__FUcUcUc
    h.compare("PLYR_CheckRightStickInput__FUcUcUc", 0, 0, 0)
    h.compare("PLYR_CheckRightStickInput__FUcUcUc", 1, 1, 0)

    # 4. PLYR_InputGetInputs__FUcUcUc
    h.compare("PLYR_InputGetInputs__FUcUcUc", 0x63, 0, 0)
    h.compare("PLYR_InputGetInputs__FUcUcUc", 0, 0, 0)
    h.compare("PLYR_InputGetInputs__FUcUcUc", 1, 1, 0)

    # 5. UnFreezePlayer__11CPlayerAnim
    match_state_addr = 0x815E4000
    h.write_both(anim0 + 0x834, struct.pack(">I", p0))
    h.write_both(anim0 + 0x84C, struct.pack(">I", info0))
    h.write_both(p0 + 0xB3E0, struct.pack(">I", 0x800 | 0x2000 | 0x8000 | 0x10000))
    h.write_both(anim0 + 0x7E04, struct.pack(">B", 0x3D))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 0))
    h.compare("UnFreezePlayer__11CPlayerAnim", anim0, mem_ranges=((p0 + 0xB3E0, 4), (anim0 + 0x7DE4, 4)))
    h.write_both(p0 + 0xB3E0, struct.pack(">I", 0x800))
    h.write_both(anim0 + 0x7E04, struct.pack(">B", 0))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 4))
    h.compare("UnFreezePlayer__11CPlayerAnim", anim0, mem_ranges=((p0 + 0xB3E0, 4), (anim0 + 0x7DE4, 4)))

    # 6. KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24
    pos_force = 0x815E3000
    pos_player = 0x815E3020
    h.write_both(pos_force, struct.pack(">3f", 5.0, 0.0, 5.0))
    h.write_both(pos_player, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(anim0 + 0x89C, struct.pack(">I", pos_player))
    h.write_both(anim0 + 0x834, struct.pack(">I", p0))
    h.write_both(anim0 + 0x84C, struct.pack(">I", info0))
    h.write_both(p0 + 0xB36C, struct.pack(">B", 0))
    h.write_both(info0 + 3, struct.pack(">B", 0))
    h.compare("KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24", anim0, pos_force, 1, 0, 0, fargs=(10.0, 50.0), mem_ranges=((p0 + 0xB2DC, 12), (anim0 + 0x7DF4, 4)))
    h.compare("KnockedOverByForce__11CPlayerAnimP5Vec3FffbN24", anim0, pos_force, 0, 1, 1, fargs=(10.0, 50.0), mem_ranges=((p0 + 0xB2DC, 12), (anim0 + 0x7DF4, 4)))

    # 7. DropCarried__13CPlayerObjectb
    obj_addr = 0x815E3800
    h.write_both(obj_addr, struct.pack(">I", p0))
    h.write_both(obj_addr + 0x3E, struct.pack(">B", 0x63))
    h.compare("DropCarried__13CPlayerObjectb", obj_addr, 0, mem_ranges=((obj_addr + 0x30, 0x18),))
    h.write_both(obj_addr + 0x3E, struct.pack(">B", 0xC7))
    h.compare("DropCarried__13CPlayerObjectb", obj_addr, 0, mem_ranges=((obj_addr + 0x30, 0x18),))
    h.write_both(obj_addr + 0x3E, struct.pack(">B", 197))
    h.write_both(p0 + 0xB3EC, struct.pack(">B", 0))
    h.write_both(p0 + 0x87D8, struct.pack(">I", 0))
    h.compare("DropCarried__13CPlayerObjectb", obj_addr, 0, mem_ranges=((obj_addr + 0x30, 0x18),))
    h.write_both(obj_addr + 0x3E, struct.pack(">B", 5))
    h.write_both(obj_addr + 0x38, struct.pack(">I", 0))
    h.compare("DropCarried__13CPlayerObjectb", obj_addr, 1, mem_ranges=((obj_addr + 0x30, 0x18),))

    # 8. func_80048758
    dummy_struct = 0x815E4800
    h.write_both(dummy_struct + 0x25, struct.pack(">B", 0))
    h.write_both(dummy_struct + 1, struct.pack(">B", 2))
    h.write_both(dummy_struct + 8, struct.pack(">2I", p0, p1))
    h.write_both(match_state_addr + 0x5BF, struct.pack(">B", 0))
    h.compare("func_80048758", dummy_struct)
    h.write_both(dummy_struct + 0x25, struct.pack(">B", 4))
    h.write_both(dummy_struct + 3, struct.pack(">B", 1))
    h.write_both(dummy_struct + 0x14, struct.pack(">I", p0))
    h.compare("func_80048758", dummy_struct)

    # 9. func_80048BF0
    h.write_both(dummy_struct + 0x25, struct.pack(">B", 0))
    h.compare("func_80048BF0", dummy_struct)
    h.write_both(dummy_struct + 0x25, struct.pack(">B", 6))
    h.compare("func_80048BF0", dummy_struct)

    # 10. func_8004A0F4
    box_addr = 0x815E5000
    h.write_both(box_addr + 0x10, struct.pack(">f", 10.0))
    posA = 0x815E5080
    posB = 0x815E50A0
    timer_addr = 0x815E50C0
    h.write_both(posA, struct.pack(">3f", 0.0, 1.0, 0.0))
    h.write_both(posB, struct.pack(">3f", 1.0, 2.0, 1.0))
    h.write_both(timer_addr, struct.pack(">B", 0))
    h.compare("func_8004A0F4", 0, box_addr, posA, posB, timer_addr, mem_ranges=((timer_addr, 1),))
    h.write_both(timer_addr, struct.pack(">B", 10))
    h.compare("func_8004A0F4", 0, box_addr, posA, posB, timer_addr, mem_ranges=((timer_addr, 1),))

    # 11. func_8004A414
    nav_addr = 0x815E6000
    h.write_both(GLOB_BASE + 0x4B8, struct.pack(">I", nav_addr))
    h.write_both(nav_addr + 0x7CC, struct.pack(">B", 1))
    h.write_both(nav_addr, struct.pack(">3f", -10.0, -10.0, -10.0))
    h.write_both(nav_addr + 0xC, struct.pack(">3f", 10.0, 10.0, 10.0))
    h.write_both(nav_addr + 0x18, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(nav_addr + 0x79, struct.pack(">B", 1))
    h.compare("func_8004A414", 0, posA, posB, mem_ranges=((posB, 12),))

    # 12. Reset__12CCharacterAI
    ai_addr = 0x815E7000
    h.write_both(ai_addr, b"\x00" * 0x320)
    h.write_both(ai_addr + 0x60, struct.pack(">I", info0))
    h.write_both(info0 + 3, struct.pack(">B", 0))
    h.compare("Reset__12CCharacterAI", ai_addr, mem_ranges=((ai_addr, 0x320),))

    # 13. func_80049F08
    out_pos = 0x815E5100
    h.compare("func_80049F08", ai_addr, posA, posB, out_pos, mem_ranges=((out_pos, 12), (ai_addr + 0xA0, 4)))

    # 14. func_8004A1B4
    h.compare("func_8004A1B4", ai_addr, posA, posB, out_pos, mem_ranges=((out_pos, 12), (ai_addr + 0xA0, 4)))

    # 15. Update__12CPlayerShock
    shock_addr = 0x815E8000
    h.write_both(shock_addr, b"\x00" * 0x20)
    h.write_both(shock_addr + 1, struct.pack(">B", 0))
    h.write_both(shock_addr + 3, struct.pack(">B", 0))
    h.write_both(shock_addr + 4, struct.pack(">H", 0))
    h.write_both(shock_addr + 7, struct.pack(">B", 0))
    h.write_both(0x8017F370, struct.pack(">HBB", 0, 0, 0xFF) + struct.pack(">HBB", 10, 0, 0) + b"\x00" * 40 + struct.pack(">B", 2))
    h.compare("Update__12CPlayerShock", shock_addr, mem_ranges=((shock_addr, 0x10),))

    # 16. Update__12CPlayerStatsUl
    stats_addr = 0x815E9000
    h.write_both(stats_addr, b"\x00" * 0x40)
    h.write_both(stats_addr + 0, struct.pack(">B", 0))
    h.write_both(stats_addr + 0x24, struct.pack(">f", 80.0))
    h.write_both(stats_addr + 0x2C, struct.pack(">f", 90.0))
    h.write_both(stats_addr + 0x10, struct.pack(">f", 20.0))
    h.write_both(p0 + 0xB8A8, struct.pack(">I", 1))
    h.compare("Update__12CPlayerStatsUl", stats_addr, 0, 0, 0, mem_ranges=((stats_addr, 0x40),))
    h.compare("Update__12CPlayerStatsUl", stats_addr, 0, 0, 0x4000, mem_ranges=((stats_addr, 0x40),))



def test_batch_9(h: PlayerHarness):
    env_addr = 0x815EA000
    h.write_both(env_addr, b"\x00" * 0x4000)

    # 1. ActivateAllObjects__12CEnvironment
    h.compare("ActivateAllObjects__12CEnvironment", env_addr, mem_ranges=((env_addr + 0x1FF0, 4),))

    # 2. RenderHazards__8CHazards
    h.compare("RenderHazards__8CHazards", env_addr)

    # 3. SwitchDeadFlamerOn__8CHazardsUc
    flamer_addr = env_addr + 0x1A0
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 5))
    h.compare("SwitchDeadFlamerOn__8CHazardsUc", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 3))
    h.compare("SwitchDeadFlamerOn__8CHazardsUc", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))

    # 4. func_8002EBCC
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 2))
    h.compare("func_8002EBCC", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 0))
    h.compare("func_8002EBCC", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))

    # 5. DeactivateFlamer__8CHazardsUc
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 1))
    h.compare("DeactivateFlamer__8CHazardsUc", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))

    # 6. func_8002EB60
    sfx_addr = 0x815EC000
    h.write_both(GLOB_BASE + 0x2D888, struct.pack(">I", sfx_addr))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 0))
    h.compare("func_8002EB60", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 3))
    h.compare("func_8002EB60", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))

    # 7. ActivateFlamer__8CHazardsUc
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 1))
    h.compare("ActivateFlamer__8CHazardsUc", env_addr, 1, mem_ranges=((flamer_addr + 0x19C, 1),))

    # 8. KillAllLevelFlamers__8CHazards
    h.write_both(env_addr + 0x16C0, struct.pack(">B", 2))
    h.write_both(env_addr + 0x19C, struct.pack(">B", 2))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 3))
    h.write_both(env_addr + 0x194, struct.pack(">I", 123))
    h.write_both(env_addr + 0x194 + 0x1A0, struct.pack(">I", 456))
    h.compare("KillAllLevelFlamers__8CHazards", env_addr, mem_ranges=((env_addr + 0x194, 0x400),))
    h.write_both(env_addr + 0x16C0, struct.pack(">B", 0))
    h.write_both(env_addr + 0x19C, struct.pack(">B", 0))
    h.write_both(flamer_addr + 0x19C, struct.pack(">B", 0))

    # 9. func_8002E490
    h.write_both(0x800FC960, struct.pack(">I", 60))
    h.compare("func_8002E490", mem_ranges=((0x801A5C18, 6),))

    # 10. func_8002F3EC
    h.compare("func_8002F3EC", 1, 0xFFFF, mem_ranges=((0x801A5C18, 6),))
    h.compare("func_8002F3EC", 0, 0xFFFF, mem_ranges=((0x801A5C18, 6),))

    # 11. func_8002F434
    h.compare("func_8002F434", mem_ranges=((0x801A5C18, 6),))

    # 12. InformGeneratorsOfObjDestruction__12CEnvironmentUc
    obj_idx = 2
    obj_addr = env_addr + obj_idx * 0x1BB0
    h.write_both(obj_addr + 0x3E53, struct.pack(">B", 0)) # prop
    h.write_both(env_addr + 0x2000, struct.pack(">B", 3)) # 3 prop generators
    gen_addr = env_addr + 0x1B3C
    h.write_both(gen_addr + 0x1B, struct.pack(">B", obj_idx))
    h.write_both(gen_addr + 0x1A, struct.pack(">B", 1))
    h.compare("InformGeneratorsOfObjDestruction__12CEnvironmentUc", env_addr, obj_idx, mem_ranges=((gen_addr, 0x1C * 3),))

    h.write_both(obj_addr + 0x3E53, struct.pack(">B", 1)) # weapon
    h.write_both(env_addr + 0x2001, struct.pack(">B", 4)) # 4 weapon generators
    gen_w_addr = env_addr + 0x1C54
    h.write_both(gen_w_addr + 0x1C + 0x1B, struct.pack(">B", obj_idx))
    h.write_both(gen_w_addr + 0x1C + 0x1A, struct.pack(">B", 1))
    h.compare("InformGeneratorsOfObjDestruction__12CEnvironmentUc", env_addr, obj_idx, mem_ranges=((gen_w_addr, 0x1C * 4),))

    # 13. func_8002D1F4
    h.write_both(env_addr + 0x2001, struct.pack(">B", 4))
    h.compare("func_8002D1F4", env_addr, mem_ranges=((env_addr + 0x2004, 16), (env_addr + 0x2014, 1)))

    # 14. func_8002D2AC
    h.write_both(env_addr + 0x2016, struct.pack(">B", 4))
    h.compare("func_8002D2AC", env_addr, mem_ranges=((env_addr + 0x2009, 16), (env_addr + 0x2013, 1)))

    # 15. func_8004A524
    nav_addr = 0x815E6000
    h.write_both(GLOB_BASE + 0x4B8, struct.pack(">I", nav_addr))
    h.write_both(nav_addr + 0x7CC, struct.pack(">B", 1))
    h.write_both(nav_addr + 0x79, struct.pack(">B", 4)) # flag 4
    h.write_both(nav_addr + 0, struct.pack(">3f", -10.0, -10.0, -10.0))
    h.write_both(nav_addr + 0xC, struct.pack(">3f", 10.0, 10.0, 10.0))
    pos_inside = 0x815EA800
    pos_outside = 0x815EA820
    h.write_both(pos_inside, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(pos_outside, struct.pack(">3f", 20.0, 0.0, 0.0))
    h.compare("func_8004A524", 0, pos_inside)
    h.compare("func_8004A524", 0, pos_outside)

    # 16. func_8004A5C4
    h.write_both(nav_addr + 0x79, struct.pack(">B", 2)) # flag 2
    h.compare("func_8004A5C4", 0, pos_inside)
    h.compare("func_8004A5C4", 0, pos_outside)



def test_batch_10(h: PlayerHarness):
    p0 = PLAYER_BASE
    info0 = BASIC_INFO_BASE
    anim0 = ANIM_BASE
    env_addr = 0x815EA000
    nav_addr = 0x815E6000
    match_state_addr = 0x815E4000
    ai_addr = 0x815E7000

    pos_in = 0x815EB000
    pos_out = 0x815EB020
    h.write_both(pos_in, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(pos_out, struct.pack(">3f", 50.0, 50.0, 50.0))

    # 1. func_8004A664
    h.write_both(ai_addr + 0x2C2, struct.pack(">b", 0))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 6)) # arenaId = 6
    h.compare("func_8004A664", ai_addr, pos_in)
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 2)) # arenaId = 2
    h.compare("func_8004A664", ai_addr, pos_in)
    h.compare("func_8004A664", ai_addr, pos_out)

    # 2. func_8004A714
    h.compare("func_8004A714", 0, pos_in)

    # 3. func_8004AA84
    h.write_both(ai_addr + 0x2C0, struct.pack(">B", 2))
    h.write_both(ai_addr + 0x158, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(ai_addr + 0x164, struct.pack(">f", 5.0))
    h.write_both(ai_addr + 0x158 + 0x14, struct.pack(">3f", 20.0, 0.0, 0.0))
    h.write_both(ai_addr + 0x164 + 0x14, struct.pack(">f", 5.0))
    h.compare("func_8004AA84", ai_addr, pos_in, fargs=(1.0,))
    h.compare("func_8004AA84", ai_addr, pos_out, fargs=(1.0,))

    # 4. func_8004DB2C
    h.write_both(ai_addr + 0x132, struct.pack(">h", 5))
    h.compare("func_8004DB2C", ai_addr, mem_ranges=((ai_addr + 0x132, 2),))
    h.write_both(ai_addr + 0x132, struct.pack(">h", 0))
    h.compare("func_8004DB2C", ai_addr, mem_ranges=((ai_addr + 0x132, 2),))

    # 5. func_8004DF58
    sfx_obj = 0x815EC100
    h.write_both(sfx_obj, b"\x00" * 0x100)
    h.write_both(p0 + 0xB382, struct.pack(">B", 2))
    h.compare("func_8004DF58", sfx_obj, p0, mem_ranges=((sfx_obj + 0x6C, 0x20),))

    # 6. func_8004DF84
    h.compare("func_8004DF84", sfx_obj, p0, mem_ranges=((sfx_obj + 0x6C, 0x20),))

    # 7. func_8004DFB0
    h.write_both(sfx_obj + 0x78 + 2 * 4, struct.pack(">I", 999))
    h.compare("func_8004DFB0", sfx_obj, p0, mem_ranges=((sfx_obj + 0x78, 0x10),))

    # 8. SetInternalVariables__4Csfx
    h.compare("SetInternalVariables__4Csfx", sfx_obj, mem_ranges=((sfx_obj, 0x100),))

    # 9. func_80055614
    h.compare("func_80055614", sfx_obj, mem_ranges=((sfx_obj, 0x100),))

    # 10. Render__11CPlayerAnim
    h.write_both(anim0 + 0x834, struct.pack(">I", p0))
    h.write_both(anim0 + 0x930, struct.pack(">I", 0))
    h.write_both(p0 + 0xB3E0, struct.pack(">I", 0x20))
    h.compare("Render__11CPlayerAnim", anim0, mem_ranges=((p0 + 0xB3E0, 4),))
    h.write_both(anim0 + 0x930, struct.pack(">I", 1))
    h.write_both(anim0 + 0x7DFC, struct.pack(">I", 0))
    h.write_both(anim0 + 0x7E07, struct.pack(">B", 0))
    h.write_both(p0 + 0xB3E0, struct.pack(">I", 0x00010000 | 0x20))
    h.compare("Render__11CPlayerAnim", anim0, mem_ranges=((p0 + 0xB3E0, 4),))

    # 11. func_8004DB48
    ai_info = 0x815EC400
    h.write_both(ai_addr + 0x64, struct.pack(">I", ai_info))
    h.write_both(ai_info + 0xB392, struct.pack(">B", 1))
    h.write_both(ai_info + 0xB380, struct.pack(">B", 0))
    h.write_both(ai_info + 0xB394, struct.pack(">I", p0))
    h.write_both(p0 + 0xB380, struct.pack(">B", 1))
    h.compare("func_8004DB48", ai_addr)
    h.write_both(p0 + 0xB380, struct.pack(">B", 0))
    h.compare("func_8004DB48", ai_addr)

    # 12. func_8004AE64
    out_pos = 0x815EC500
    h.write_both(ai_addr + 0x154, struct.pack(">f", 10.0))
    h.compare("func_8004AE64", ai_addr, out_pos)
    h.write_both(ai_addr + 0x154, struct.pack(">f", -5.0))
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", env_addr))
    obj_item = env_addr + 0x22AC
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 3))
    prop_info = 0x815EC600
    h.write_both(obj_item + 0x1B94, struct.pack(">I", prop_info))
    h.write_both(prop_info + 0x7B, struct.pack(">B", 5)) # type 5
    h.write_both(p0 + 0x87E0, struct.pack(">f", 10.0))
    h.write_both(obj_item + 0x1B6C, struct.pack(">3f", 1.0, 2.0, 3.0))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))

    # Branch coverage for the bounded environment-object scan. Use an isolated
    # environment so these cases do not disturb other fixtures in this batch.
    scan_env = 0x81700000
    scan_obj = scan_env + 0x22AC
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", scan_env))
    h.write_both(scan_env + 0x22AC, b"\x00" * (50 * 0x1BB0))
    h.write_both(ai_addr + 0x154, struct.pack(">f", -5.0))
    h.write_both(ai_addr + 0x2C2, struct.pack(">b", -1))
    # A state outside {3, 7}, and an unsupported prop type, are ignored.
    h.write_both(scan_obj + 0x1BA4, struct.pack(">B", 2))
    h.write_both(scan_obj + 0x1B94, struct.pack(">I", prop_info))
    h.write_both(prop_info + 0x7B, struct.pack(">B", 5))
    h.write_both(p0 + 0x87E0, struct.pack(">f", 10.0))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))
    h.write_both(scan_obj + 0x1BA4, struct.pack(">B", 7))
    h.write_both(prop_info + 0x7B, struct.pack(">B", 4))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))
    # Type 5 accepts values strictly below the threshold, then continues to a
    # later object when the first candidate fails that threshold.
    h.write_both(prop_info + 0x7B, struct.pack(">B", 5))
    h.write_both(p0 + 0x87E0, struct.pack(">f", 25.0))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))
    h.write_both(scan_obj + 0x1BA4, struct.pack(">B", 2))
    later_obj = scan_obj + 0x1BB0
    h.write_both(later_obj + 0x1BA4, struct.pack(">B", 3))
    h.write_both(later_obj + 0x1B94, struct.pack(">I", prop_info))
    h.write_both(later_obj + 0x1B6C, struct.pack(">3f", 4.0, 5.0, 6.0))
    h.write_both(p0 + 0x87E0, struct.pack(">f", 24.0))
    h.write_both(scan_obj + 0x1B6C, struct.pack(">3f", 1.0, 2.0, 3.0))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))
    # Cooldown gate prevents scanning regardless of an otherwise valid entry.
    h.write_both(ai_addr + 0x154, struct.pack(">f", 0.0))
    h.compare("func_8004AE64", ai_addr, out_pos, mem_ranges=((out_pos, 12),))
    h.write_both(ai_addr + 0x154, struct.pack(">f", -5.0))
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", env_addr))

    # 13. func_8004A928
    region_addr = 0x815EC700
    h.write_both(region_addr, struct.pack(">3f", -10.0, -10.0, -10.0))
    h.write_both(region_addr + 0xC, struct.pack(">3f", 10.0, 10.0, 10.0))
    h.write_both(region_addr + 0x78, struct.pack(">B", 2))
    h.write_both(region_addr + 0x18, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(region_addr + 0x18 + 0xC, struct.pack(">3f", 20.0, 20.0, 20.0))
    h.compare("func_8004A928", ai_addr, pos_in, region_addr, 0)
    h.compare("func_8004A928", ai_addr, pos_in, region_addr, 1)
    h.compare("func_8004A928", ai_addr, pos_in, region_addr, 2)

    # 14. func_8004A7C0
    dist_out = 0x815EC800
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 6))
    h.write_both(p0 + 0x87A4, struct.pack(">f", 0.0))
    h.write_both(prop_info + 0x7C, struct.pack(">B", 50))
    h.write_both(obj_item + 0x1B84, struct.pack(">3f", 100.0, 0.0, 0.0))
    h.compare("func_8004A7C0", ai_addr, dist_out, fargs=(10.0,), mem_ranges=((dist_out, 4),))

    # 15. PickupNearest__13CPlayerObject
    plyr_obj = 0x815EC900
    h.write_both(plyr_obj, struct.pack(">I", p0))
    h.write_both(plyr_obj + 0x3C, struct.pack(">B", 0x63))
    h.compare("PickupNearest__13CPlayerObject", plyr_obj)
    h.write_both(plyr_obj + 0x3C, struct.pack(">B", 0))
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 1))
    h.write_both(env_addr + 0x3E40, struct.pack(">I", prop_info))
    h.write_both(prop_info + 0x7B, struct.pack(">B", 1))
    h.compare("PickupNearest__13CPlayerObject", plyr_obj, mem_ranges=((plyr_obj + 0x30, 0x20),))

    # 16. ThrowCarried__13CPlayerObjectP5Vec3Ff
    h.write_both(plyr_obj + 0x3E, struct.pack(">B", 0x63))
    h.compare("ThrowCarried__13CPlayerObjectP5Vec3Ff", plyr_obj, pos_in, fargs=(10.0,))
    h.write_both(plyr_obj + 0x3E, struct.pack(">B", 1))
    h.write_both(plyr_obj + 0x3F, struct.pack(">B", 2))
    h.compare("ThrowCarried__13CPlayerObjectP5Vec3Ff", plyr_obj, pos_in, fargs=(10.0,), mem_ranges=((plyr_obj + 0x30, 0x20),))


def test_batch_11(h: PlayerHarness):
    env_addr = 0x815C0000
    pos_in = 0x815EC300
    obj_item = env_addr + 0x22AC
    sfx_obj = 0x815ECA00

    # 1. RenderObjectsDebugShit__12CEnvironment
    h.compare("RenderObjectsDebugShit__12CEnvironment", env_addr)

    # 2. UseHeldWeapon__12CEnvironmentUc
    h.compare("UseHeldWeapon__12CEnvironmentUc", env_addr, 0)
    h.compare("UseHeldWeapon__12CEnvironmentUc", env_addr, 1)

    # 3. HeadswapObject__12CEnvironmentUcUc
    h.compare("HeadswapObject__12CEnvironmentUcUc", env_addr, 2, 0, mem_ranges=((obj_item + 0x1BA0, 16),))
    h.compare("HeadswapObject__12CEnvironmentUcUc", env_addr, 5, 1, mem_ranges=((env_addr + 0x22AC + 0x1BB0 + 0x1BA0, 16),))

    # 4. func_8005EFF0
    h.compare("func_8005EFF0", 0, 0)
    h.compare("func_8005EFF0", 1, 1)
    h.compare("func_8005EFF0", 2, 0)

    # 5. CreateElectrocutedEffect__4CsfxUc
    h.compare("CreateElectrocutedEffect__4CsfxUc", sfx_obj, 0, mem_ranges=((sfx_obj, 0x30),))
    h.compare("CreateElectrocutedEffect__4CsfxUc", sfx_obj, 2, mem_ranges=((sfx_obj, 0x30),))

    # 6. func_8002FC54
    h.write_both(env_addr + 0x16C0, struct.pack(">B", 1))
    h.compare("func_8002FC54", env_addr, mem_ranges=((env_addr + 0x180, 0x30),))

    # 7. func_80030354
    h.compare("func_80030354")

    # 8. func_8005FA00
    h.compare("func_8005FA00", env_addr)

    # 9. DectivateAllObjects__12CEnvironment
    h.write_both(env_addr + 0x1FF0, struct.pack(">I", 0x12345678))
    h.compare("DectivateAllObjects__12CEnvironment", env_addr, mem_ranges=((env_addr + 0x1FF0, 4),))

    # 10. ENV_ResetSurfaces__Fv
    h.write_both(0x801A5C28, struct.pack(">4B", 1, 2, 3, 4))
    h.write_both(0x801A5C2C, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.compare("ENV_ResetSurfaces__Fv", mem_ranges=((0x801A5C28, 16),))

    # 11. func_80030530
    h.compare("func_80030530", env_addr)

    # 12. Reset__4Csfx
    h.write_both(sfx_obj + 0x64, struct.pack(">I", 0))
    h.write_both(sfx_obj + 0x68, struct.pack(">I", 0))
    h.compare("Reset__4Csfx", sfx_obj)
    h.write_both(sfx_obj + 0x64, struct.pack(">I", 1))
    h.compare("Reset__4Csfx", sfx_obj, mem_ranges=((sfx_obj + 0x80, 4),))

    # 13. func_8002E8EC
    h.write_both(env_addr + 0x16C0, struct.pack(">B", 2))
    h.write_both(env_addr + 0x194, struct.pack(">I", 0x11111111))
    h.write_both(env_addr + 0x19C, struct.pack(">B", 0xFF))
    h.write_both(env_addr + 0x1A0 + 0x194, struct.pack(">I", 0x22222222))
    h.write_both(env_addr + 0x1A0 + 0x19C, struct.pack(">B", 0xEE))
    h.compare("func_8002E8EC", env_addr, mem_ranges=((env_addr + 0x180, 0x200),))

    # 14. CreateMystery__12CEnvironmentP5Vec3F
    h.write_both(pos_in, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.compare("CreateMystery__12CEnvironmentP5Vec3F", env_addr, pos_in, mem_ranges=((obj_item + 0x1B60, 0x60),))

    # 15. CreateLaidMine__12CEnvironmentP5Vec3FN21
    dir_vec = 0x815EC100
    vel_vec = 0x815EC200
    h.write_both(dir_vec, struct.pack(">3f", 1.0, 0.0, 0.0))
    h.write_both(vel_vec, struct.pack(">3f", 5.0, 2.0, -3.0))
    h.compare("CreateLaidMine__12CEnvironmentP5Vec3FN21", env_addr, pos_in, dir_vec, vel_vec, mem_ranges=((obj_item + 0x1B60, 0x60),))

    # 16. CreateCostumeToken__12CEnvironmentP5Vec3FT1
    h.write_both(env_addr + 0x2017, struct.pack(">B", 1))
    h.compare("CreateCostumeToken__12CEnvironmentP5Vec3FT1", env_addr, pos_in, vel_vec)
    h.write_both(env_addr + 0x2017, struct.pack(">B", 3))
    h.compare("CreateCostumeToken__12CEnvironmentP5Vec3FT1", env_addr, pos_in, vel_vec, mem_ranges=((obj_item + 0x1B60, 0x60),))


def test_batch_12(h: PlayerHarness):
    env_addr = 0x815C0000
    audio_obj = 0x815CE000
    event_ptr = 0x815CE100
    handle = 0x815CE200
    scratch_buf = 0x815EC400

    # 1. func_8007BC70
    h.compare("func_8007BC70", scratch_buf, 0x12345678, mem_ranges=((scratch_buf, 4),))
    h.compare("func_8007BC70", scratch_buf, 0xDEADBEEF, mem_ranges=((scratch_buf, 4),))

    # 2. func_80079E40
    h.write_both(env_addr + 0xB38, struct.pack(">I", 0x12345678))
    h.compare("func_80079E40", env_addr, mem_ranges=((env_addr + 0xB38, 4),))

    # 3. func_8007BCC4
    h.compare("func_8007BCC4")

    # 4. StopMusic__6CAudio
    h.write_both(audio_obj + 0x34, struct.pack(">I", 0))
    h.compare("StopMusic__6CAudio", audio_obj)

    # 5. IsEventActive__6CAudioPv
    h.compare("IsEventActive__6CAudioPv", audio_obj, event_ptr)

    # 6. func_8007B9B0
    h.compare("func_8007B9B0", audio_obj, event_ptr)

    # 7. StopEvent__6CAudioPv
    h.compare("StopEvent__6CAudioPv", audio_obj, event_ptr)

    # 8. StartMusic__6CAudio
    h.compare("StartMusic__6CAudio", audio_obj)

    # 9. StopFeLevelSound__6CAudio
    h.write_both(audio_obj + 0x14, struct.pack(">I", 0))
    h.compare("StopFeLevelSound__6CAudio", audio_obj)
    h.write_both(audio_obj + 0x14, struct.pack(">I", 1))
    h.compare("StopFeLevelSound__6CAudio", audio_obj)

    # 10. StartGenericSound__6CAudioi
    h.write_both(audio_obj + 0x1D, struct.pack(">B", 3))
    h.compare("StartGenericSound__6CAudioi", handle, audio_obj, 10)

    # 11. StartCommentarySound__6CAudioi
    h.write_both(audio_obj + 0x1E, struct.pack(">B", 4))
    h.compare("StartCommentarySound__6CAudioi", handle, audio_obj, 15)

    # 12. func_8007B9F8
    h.compare("func_8007B9F8", audio_obj, event_ptr)

    # 13. Pause__6CAudio
    h.compare("Pause__6CAudio", audio_obj)

    # 14. Unpause__6CAudio
    h.compare("Unpause__6CAudio", audio_obj)

    # 15. func_8007BB74
    h.write_both(audio_obj + 4, struct.pack(">I", 0))
    h.compare("func_8007BB74", audio_obj)
    h.write_both(audio_obj + 4, struct.pack(">I", 1))
    h.write_both(audio_obj + 12, struct.pack(">I", 0))
    h.compare("func_8007BB74", audio_obj)
    h.write_both(audio_obj + 4, struct.pack(">I", 1))
    h.write_both(audio_obj + 12, struct.pack(">I", 1))
    h.write_both(audio_obj + 20, struct.pack(">I", 1))
    h.write_both(audio_obj + 28, struct.pack(">I", 1))
    h.compare("func_8007BB74", audio_obj)

    # 16. func_8007BC78
    h.write_both(audio_obj + 4, struct.pack(">I", 0))
    h.compare("func_8007BC78", audio_obj)
    h.write_both(audio_obj + 4, struct.pack(">I", 0x12345678))
    h.compare("func_8007BC78", audio_obj)


def test_batch_13(h: PlayerHarness):
    env_addr = 0x815C0000
    audio_obj = 0x815CE000
    handle = 0x815CE200
    osd_obj = 0x815ED000
    vol_obj = 0x815ED100
    obj_item = env_addr + 0x22AC
    vel_vec = 0x815EC200
    dummy_pos = 0x815EC300

    # 1. func_80060864
    h.write_both(osd_obj + 0x778, struct.pack(">I", 5))
    h.compare("func_80060864", osd_obj, mem_ranges=((osd_obj + 0x778, 4),))
    h.write_both(osd_obj + 0x778, struct.pack(">I", 0))
    h.compare("func_80060864", osd_obj, mem_ranges=((osd_obj + 0x778, 4),))

    # 2. func_80060324
    h.compare("func_80060324", osd_obj, 1, 0x42, mem_ranges=((osd_obj + 0x92C, 0x30),))

    # 3. func_80079644
    h.compare("func_80079644")

    # 4. StopBouncingText__4COSDb
    h.write_both(osd_obj + 0x7EC, struct.pack(">I", 1))
    h.compare("StopBouncingText__4COSDb", osd_obj, 1, mem_ranges=((osd_obj + 0x7EC, 4),))
    h.write_both(osd_obj + 0x7F0, struct.pack(">B", 3))
    h.compare("StopBouncingText__4COSDb", osd_obj, 0, mem_ranges=((osd_obj + 0x7F0, 0x100),))

    # 5. func_8007AE9C
    h.write_both(vol_obj, struct.pack(">2f", 0.5, 0.8))
    h.compare("func_8007AE9C", vol_obj)

    # 6. HowManyAvailableObjects__12CEnvironmentUc
    h.write_both(obj_item + 0x1BA7, struct.pack(">B", 2))
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 1))
    h.compare("HowManyAvailableObjects__12CEnvironmentUc", env_addr, 2)
    h.compare("HowManyAvailableObjects__12CEnvironmentUc", env_addr, 5)

    # 7. GetBankForCharacter__6CAudioUc
    h.write_both(audio_obj + 0x20, struct.pack(">B", 3))
    h.write_both(audio_obj + 0x21, struct.pack(">B", 10))
    h.write_both(audio_obj + 0x18, struct.pack(">3B", 1, 4, 7))
    h.compare("GetBankForCharacter__6CAudioUc", audio_obj, 4)
    h.compare("GetBankForCharacter__6CAudioUc", audio_obj, 9)

    # 8. StartSting__6CAudioUc
    h.compare("StartSting__6CAudioUc", audio_obj, 1)
    h.compare("StartSting__6CAudioUc", audio_obj, 2)

    # 9. StartLevelSound__6CAudioi
    h.write_both(audio_obj + 0x1F, struct.pack(">B", 2))
    h.compare("StartLevelSound__6CAudioi", handle, audio_obj, 10)
    h.compare("StartLevelSound__6CAudioi", handle, audio_obj, 0x3E6, mem_ranges=((handle, 8),))

    # 10. func_8007AA58
    h.compare("func_8007AA58", audio_obj, mem_ranges=((audio_obj + 8, 0x30),))

    # 11. PushObject__12CEnvironmentUcUcP5Vec3F
    h.write_both(vel_vec, struct.pack(">3f", 2.0, 4.0, 6.0))
    h.write_both(obj_item + 0x1BA7, struct.pack(">B", 0))
    h.compare("PushObject__12CEnvironmentUcUcP5Vec3F", env_addr, 1, 0, vel_vec, mem_ranges=((obj_item + 0x1B60, 0x60),))

    # 12. func_8007A9B0
    h.compare("func_8007A9B0")

    # 13. AUD_GenerateEventFromList
    h.compare("AUD_GenerateEventFromList", handle, audio_obj, 5, 2, dummy_pos)
    h.compare("AUD_GenerateEventFromList", handle, audio_obj, 0x50, 2, dummy_pos, mem_ranges=((handle, 8),))

    # 14. StartSoundFromBank__6CAudioiUc
    h.compare("StartSoundFromBank__6CAudioiUc", handle, audio_obj, 5, 2)
    h.compare("StartSoundFromBank__6CAudioiUc", handle, audio_obj, 5, 0xC7, mem_ranges=((handle, 8),))

    # 15. func_8007BB14
    h.write_both(audio_obj + 4, struct.pack(">I", 0x12345678))
    h.write_both(audio_obj + 8, struct.pack(">I", 0x87654321))
    h.compare("func_8007BB14", audio_obj, mem_ranges=((audio_obj + 4, 32),))

    # 16. DeactivateObject__12CEnvironmentUc
    gen_obj = env_addr + 0 * 0x1BB0
    h.write_both(gen_obj + 0x3E5A, struct.pack(">B", 0xC7))
    h.compare("DeactivateObject__12CEnvironmentUc", env_addr, 0, mem_ranges=((gen_obj + 0x3E50, 16),))
    h.write_both(gen_obj + 0x3E5A, struct.pack(">B", 5))
    h.compare("DeactivateObject__12CEnvironmentUc", env_addr, 0, mem_ranges=((gen_obj + 0x3E50, 16),))


def test_batch_14(h: PlayerHarness):
    osd_obj = 0x815E9000
    audio_obj = 0x815CE000
    env_addr = 0x815C0000
    handle = 0x815CE800
    mtx_addr = 0x815C7000
    pos_addr = 0x815C7100

    # 1. func_8005F33C
    h.compare("func_8005F33C", osd_obj, mem_ranges=((osd_obj, 0xA20),))

    # 2. StartFeSound__6CAudioi
    h.compare("StartFeSound__6CAudioi", audio_obj, 5)

    # 3. CheckAndStopBerserkCommentary__4COSD
    h.write_both(osd_obj + 0x778, struct.pack(">I", 0))
    h.compare("CheckAndStopBerserkCommentary__4COSD", osd_obj)
    h.write_both(osd_obj + 0x778, struct.pack(">I", 1))
    h.compare("CheckAndStopBerserkCommentary__4COSD", osd_obj, mem_ranges=((osd_obj + 0x770, 16),))

    # 4. func_8007BAA4
    h.write_both(audio_obj + 4, struct.pack(">I", 0x1000))
    h.write_both(audio_obj + 12, struct.pack(">I", 0x2000))
    h.compare("func_8007BAA4", audio_obj, mem_ranges=((audio_obj + 4, 32),))

    # 5. func_8007BA30
    h.compare("func_8007BA30", audio_obj, 0x10, 0x20, mem_ranges=((audio_obj + 4, 32), (audio_obj + 0x2C, 4)))

    # 6. func_800302D4
    h.compare("func_800302D4", 1, 0xFFFF, mem_ranges=((0x801A5C20, 8),))
    h.compare("func_800302D4", 0, 0xFFFF, mem_ranges=((0x801A5C20, 8),))
    h.compare("func_800302D4", 1, 0, mem_ranges=((0x801A5C20, 8),))

    # 7. func_8007A82C
    h.compare("func_8007A82C", audio_obj, 10)

    # 8. func_8007A8AC
    h.compare("func_8007A8AC", audio_obj, 10)

    # 9. StartGeneralCharacterSound__6CAudioiUc
    h.compare("StartGeneralCharacterSound__6CAudioiUc", handle, audio_obj, 0, 0)
    h.compare("StartGeneralCharacterSound__6CAudioiUc", handle, audio_obj, 1, 1, mem_ranges=((handle, 8),))

    # 10. func_8007BCE4
    h.write_both(0x801AB9B4, struct.pack(">I", 0x815CB000))
    h.write_both(0x815CB000 + 8, struct.pack(">I", 0x815CB000))
    h.compare("func_8007BCE4", fargs=(1.5,))

    # 11. func_8007A92C
    h.compare("func_8007A92C", audio_obj, mem_ranges=((audio_obj, 0x80),))

    # 12. SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX
    h.write_both(mtx_addr, struct.pack(">16f", *[float(i) for i in range(16)]))
    obj_item = env_addr + 0x22AC + 0 * 0x1BB0
    h.compare("SetHeldObjectMatrix__12CEnvironmentUcP10PSR_MATRIX", env_addr, 0, mtx_addr, mem_ranges=((obj_item + 0xFD8, 0x40), (obj_item + 0x1B6C, 12)))

    # 13. DropObject__12CEnvironmentUcP5Vec3F
    h.write_both(pos_addr, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 5))
    h.compare("DropObject__12CEnvironmentUcP5Vec3F", env_addr, 0, pos_addr, mem_ranges=((obj_item + 0x1B60, 0x50),))
    h.write_both(obj_item + 0x1BA4, struct.pack(">B", 0))
    h.compare("DropObject__12CEnvironmentUcP5Vec3F", env_addr, 0, pos_addr, mem_ranges=((obj_item + 0x1B60, 0x50),))

    # 14. InitLightingEnvironment__12CEnvironmentUc
    h.compare("InitLightingEnvironment__12CEnvironmentUc", env_addr, 0)
    h.compare("InitLightingEnvironment__12CEnvironmentUc", env_addr, 1)

    # 15. func_8007AB14
    h.compare("func_8007AB14", audio_obj, 0, mem_ranges=((audio_obj + 0x14, 4), (audio_obj + 0x60, 8)))
    h.compare("func_8007AB14", audio_obj, 1, mem_ranges=((audio_obj + 0x14, 4), (audio_obj + 0x60, 8)))

    # 16. func_80063548
    h.write_both(osd_obj + 0xA1B, struct.pack(">B", 0))
    h.write_both(osd_obj + 0xA1A, struct.pack(">B", 0))
    h.compare("func_80063548", osd_obj, 0x10)
    h.write_both(osd_obj + 0xA1B, struct.pack(">B", 1))
    h.compare("func_80063548", osd_obj, 0x10)


def test_batch_15(h: PlayerHarness):
    osd_obj = 0x815E9000
    audio_obj = 0x815CE000
    env_addr = 0x815C0000
    obj_item = env_addr + 0x22AC
    sub_obj = 0x815D8000
    sfx_obj = 0x815E8000
    hazards_obj = 0x815D6000
    match_state_addr = 0x815E4000
    pos = 0x815C7100
    dir = 0x815C7110

    # 1. SetMasterVolumes__6CAudioff
    h.compare("SetMasterVolumes__6CAudioff", audio_obj, fargs=(0.5, 0.8), mem_ranges=((audio_obj, 8),))
    h.compare("SetMasterVolumes__6CAudioff", audio_obj, fargs=(-1.0, 2.0), mem_ranges=((audio_obj, 8),))

    # 2. IsObjectABomb__12CEnvironmentP6OBJECT
    h.write_both(obj_item + 0x1B94, struct.pack(">I", sub_obj))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 3))
    h.write_both(sub_obj + 0x85, struct.pack(">B", 0))
    h.compare("IsObjectABomb__12CEnvironmentP6OBJECT", env_addr, obj_item)
    h.write_both(sub_obj + 0x85, struct.pack(">B", 1))
    h.compare("IsObjectABomb__12CEnvironmentP6OBJECT", env_addr, obj_item)

    # 3. FeLoad__6CAudio
    h.write_both(audio_obj + 0x1C, struct.pack(">B", 5))
    h.compare("FeLoad__6CAudio", audio_obj, mem_ranges=((audio_obj + 0x10, 8),))

    # 4. func_80056300
    h.compare("func_80056300", sfx_obj, 1)

    # 5. func_8002F338
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 1))
    h.write_both(hazards_obj + 0x16C0, struct.pack(">B", 4))
    for hi in range(2, 5):
        h_slot = hazards_obj + hi * 0x1A0
        h.write_both(h_slot + 0x19C, struct.pack(">B", 1))
        h.write_both(h_slot + 0x168, struct.pack(">3f", float(hi), float(hi*2), float(hi*3)))
    out_buf = 0x815D7000
    h.compare("func_8002F338", hazards_obj, out_buf, mem_ranges=((out_buf, 0x40),))

    # 6. RenderGenericOSD__4COSD
    h.write_both(osd_obj + 0x994, struct.pack(">I", 0x80))
    h.write_both(0x801A5C10, struct.pack(">I", 0x815E7000))
    h.compare("RenderGenericOSD__4COSD", osd_obj, mem_ranges=((osd_obj + 0x14, 4),))

    # 7. func_8007BBB8
    audio_music = audio_obj + 0x30
    h.write_both(audio_music, struct.pack(">I", 2))
    h.write_both(audio_music + 0x24, struct.pack(">I", 1))
    h.write_both(audio_music + 8 + 0 * 8, struct.pack(">I", 0x11111111))
    h.write_both(audio_music + 8 + 1 * 8, struct.pack(">I", 0x22222222))
    h.compare("func_8007BBB8", audio_music, 1, 0, mem_ranges=((audio_music + 0x20, 16),))
    h.write_both(audio_music, struct.pack(">I", 0))
    h.compare("func_8007BBB8", audio_music, 1, 0, mem_ranges=((audio_music + 0x20, 16),))

    # 8. func_8007AC50
    h.compare("func_8007AC50", audio_obj, mem_ranges=((audio_obj + 8, 32),))

    # 9. func_8006087C
    h.compare("func_8006087C", osd_obj, 0, 0, mem_ranges=((osd_obj + 0x9EC, 16),))
    h.compare("func_8006087C", osd_obj, 0, 1, mem_ranges=((osd_obj + 0x9EC, 16),))

    # 10. LayMine__12CEnvironmentUcP5Vec3FT2f
    h.write_both(pos, struct.pack(">3f", 10.0, 0.0, 20.0))
    h.write_both(dir, struct.pack(">3f", 1.0, 0.0, 0.0))
    h.write_both(GLOB_BASE + 0x2D8DC, struct.pack(">I", 0))
    h.write_both(obj_item + 0x1BA6, struct.pack(">B", 0))
    h.write_both(sub_obj + 0x7F, struct.pack(">B", 3))
    h.compare("LayMine__12CEnvironmentUcP5Vec3FT2f", env_addr, 0, pos, dir, fargs=(0.0,), mem_ranges=((obj_item + 0x1BA0, 16),))

    # 11. func_8007A30C
    cam_obj = 0x815DA000
    h.write_both(cam_obj + 0xB38, struct.pack(">I", 1))
    cam_sub = 0x815DB000
    h.write_both(cam_obj, struct.pack(">I", cam_sub))
    h.write_both(cam_sub + 0x2D0, struct.pack(">B", 5))
    out_f = 0x815C7200
    out_v1 = 0x815C7210
    out_v2 = 0x815C7220
    h.compare("func_8007A30C", cam_obj, 1, out_f, out_v1, out_v2, mem_ranges=((out_f, 4), (out_v1, 12), (out_v2, 12)))

    # 12. GetFadeLevel__4COSDP5Vec3FN21
    max_p = 0x815C7300
    min_p = 0x815C7310
    cur_p = 0x815C7320
    h.write_both(max_p, struct.pack(">3f", 100.0, 100.0, 100.0))
    h.write_both(min_p, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(cur_p, struct.pack(">3f", 50.0, 50.0, 50.0))
    h.compare("GetFadeLevel__4COSDP5Vec3FN21", osd_obj, max_p, min_p, cur_p)
    h.write_both(cur_p, struct.pack(">3f", 150.0, 150.0, 150.0))
    h.compare("GetFadeLevel__4COSDP5Vec3FN21", osd_obj, max_p, min_p, cur_p)

    # 13. CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc
    h.compare("CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc", env_addr, 0, pos, dir, 1)
    h.compare("CreateRobotCatFireball__12CEnvironmentUcP5Vec3FT2Uc", env_addr, 0, pos, dir, 5)

    # 14. DestroyClosestMines__12CEnvironmentUcP5Vec3Ff
    center = 0x815C7400
    h.write_both(center, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.compare("DestroyClosestMines__12CEnvironmentUcP5Vec3Ff", env_addr, 0, center, fargs=(10.0,))

    # 15. SetUpHeadImages__4COSDUcUcUc
    h.compare("SetUpHeadImages__4COSDUcUcUc", osd_obj, 0, 0, 0, mem_ranges=((osd_obj + 0x720, 0x40),))
    h.compare("SetUpHeadImages__4COSDUcUcUc", osd_obj, 1, 1, 0, mem_ranges=((osd_obj + 0x720, 0x40),))

    # 16. func_80056570
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 7))
    h.compare("func_80056570", sfx_obj, mem_ranges=((sfx_obj + 0x1C, 0x50),))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 0))
    h.compare("func_80056570", sfx_obj, mem_ranges=((sfx_obj + 0x1C, 0x50),))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 2))
    h.compare("func_80056570", sfx_obj, mem_ranges=((sfx_obj + 0x1C, 0x50),))


def test_batch_16(h):
    hazards_obj = 0x815D8000
    env_obj = 0x815D0000
    osd_obj = 0x815E9000
    audio_obj = 0x815C8000
    sfx_obj = 0x815EA000

    # 1. UpdateFlamerPosition__8CHazardsUcP5Vec3FT2
    flamer = hazards_obj + 1 * 0x1A0
    sub_pos = 0x815D9000
    h.write_both(sub_pos + 0x78, struct.pack(">B", 3))
    h.write_both(sub_pos, struct.pack(">3f", 1.0, 2.0, 3.0))
    h.write_both(flamer + 0x188, struct.pack(">I", sub_pos))
    pos = 0x815DA000
    dir = 0x815DA010
    h.write_both(pos, struct.pack(">3f", 10.0, 0.0, 20.0))
    h.write_both(dir, struct.pack(">3f", 1.0, 0.0, 0.0))
    h.compare("UpdateFlamerPosition__8CHazardsUcP5Vec3FT2", hazards_obj, 1, pos, dir, mem_ranges=((flamer + 4, 0x60),))

    # 2. IsRespawnPointFree__12CEnvironmentP5Vec3F
    respawn_pos = 0x815DA020
    h.write_both(respawn_pos, struct.pack(">3f", 50.0, 0.0, 50.0))
    h.compare("IsRespawnPointFree__12CEnvironmentP5Vec3F", env_obj, respawn_pos)

    # 3. PickupObject__12CEnvironmentUcUc
    obj = env_obj + 0x22AC + 1 * 0x1BB0
    sub_obj = 0x815DB000
    h.write_both(obj + 0x1B94, struct.pack(">I", sub_obj))
    h.write_both(obj + 0x1BA4, struct.pack(">B", 1))
    h.write_both(obj + 0x1BAE, struct.pack(">B", 0xC7))
    h.compare("PickupObject__12CEnvironmentUcUc", env_obj, 0, 1, mem_ranges=((obj + 0x1BA4, 4),))

    # 4. StartBouncingText__4COSDPcT1ffbT5
    h.compare("StartBouncingText__4COSDPcT1ffbT5", osd_obj, 0, 0, fargs=(1.0, 2.0), stack_words=(0, 1), mem_ranges=((osd_obj + 0x7EC, 0x50),))

    # 5. func_8005F3A0
    h.compare("func_8005F3A0", osd_obj, mem_ranges=((osd_obj + 0x5C, 180 * 8),))

    # 6. func_8006255C
    h.write_both(osd_obj + 0x28, struct.pack(">I", 0))
    h.write_both(osd_obj + 0xA18, struct.pack(">B", 4))
    h.compare("func_8006255C", osd_obj, mem_ranges=((osd_obj + 0xA18, 4),))

    # 7. RenderPauseMenu__4COSD
    h.write_both(osd_obj + 0x77D, struct.pack(">B", 2))
    h.write_both(osd_obj + 0x77E, struct.pack(">B", 0))
    h.write_both(osd_obj + 0x7CC, struct.pack(">2f", 10.0, 5.0))
    h.write_both(osd_obj + 0x7D4, struct.pack(">2f", 20.0, 40.0))
    h.compare("RenderPauseMenu__4COSD", osd_obj, mem_ranges=((osd_obj + 0x14, 4),))

    # 8. func_8006573C
    h.write_both(osd_obj + 0x3C, struct.pack(">I", 10))
    h.write_both(osd_obj + 0x50, struct.pack(">I", 1))
    h.write_both(osd_obj + 0x4C, struct.pack(">I", 10))
    h.write_both(osd_obj + 0x54, struct.pack(">I", 1))
    h.write_both(0x801A5C9C, struct.pack(">B", 0))
    h.compare("func_8006573C", osd_obj, mem_ranges=((osd_obj + 0x3C, 32),))

    # 9. ENV_HandleEvents__FUiUiUi
    h.compare("ENV_HandleEvents__FUiUiUi", 0x103, 0, 0)
    h.compare("ENV_HandleEvents__FUiUiUi", 0x105, 0, 0)

    # 10. LoadAndInitMusic__6CAudiob
    h.compare("LoadAndInitMusic__6CAudiob", audio_obj, 1, mem_ranges=((audio_obj + 0xC, 4),))

    # 11. func_8005EE68
    h.write_both(osd_obj + 0x9C4, struct.pack(">I", 1))
    h.write_both(osd_obj + 0x9C8, struct.pack(">I", 0))
    h.write_both(osd_obj + 0x9D4, struct.pack(">h", 10))
    h.compare("func_8005EE68", osd_obj, mem_ranges=((osd_obj + 0x9D0, 8),))

    # 12. func_800563B0
    h.compare("func_800563B0", sfx_obj, 1, 1, 0)

    # 13. func_800623BC
    h.write_both(osd_obj + 0x994, struct.pack(">I", 0x80))
    h.compare("func_800623BC", osd_obj, mem_ranges=((osd_obj + 0x14, 4),))

    # 14. ProcessMysteryGeneration__12CEnvironment
    h.write_both(env_obj + 0x1FF0, struct.pack(">I", 1))
    h.write_both(env_obj + 0x2017, struct.pack(">B", 1))
    h.write_both(env_obj + 0x2002, struct.pack(">H", 5))
    h.compare("ProcessMysteryGeneration__12CEnvironment", env_obj, mem_ranges=((env_obj + 0x2000, 4),))

    # 15. RenderTeamOSD__4COSDUcUc
    h.compare("RenderTeamOSD__4COSDUcUc", osd_obj, 0, 1)
    h.write_both(osd_obj + 0x9D8, struct.pack(">I", 1))
    h.write_both(osd_obj + 0x9E8, struct.pack(">B", 0))
    h.compare("RenderTeamOSD__4COSDUcUc", osd_obj, 0, 0)

    # 16. LoadObjectRenderInfo__12CEnvironmentUcPUcUc
    id_list = 0x815DC000
    h.write_both(id_list, bytes([0, 1]))
    table = 0x815DD000
    h.write_both(env_obj + 0x58B0C, struct.pack(">I", table))
    h.compare("LoadObjectRenderInfo__12CEnvironmentUcPUcUc", env_obj, 2, id_list, 0, mem_ranges=((env_obj + 0x2015, 5),))


def test_batch_17(h: PlayerHarness):
    print("Testing Batch 17 functions...")

    # 1. TIME_GetElapsedGameTime__Fv
    h.write_both(0x801740E0, struct.pack(">I", 123456))
    h.compare("TIME_GetElapsedGameTime__Fv")

    # 2. ResetRoundTickCounter
    h.write_both(0x801740E0, struct.pack(">I", 999))
    h.compare("ResetRoundTickCounter", mem_ranges=((0x801740E0, 4),))

    # 3. TIME_ResetAll__Fv
    h.write_both(0x801740E0, struct.pack(">I", 888))
    h.compare("TIME_ResetAll__Fv", mem_ranges=((0x801740E0, 4),))

    # 4. func_80029EAC
    h.compare("func_80029EAC")

    # 5. SAVE_GetUnlockedCharacter__FUc
    h.write_both(0x80174030 + 0x2F, b"\x01")
    h.compare("SAVE_GetUnlockedCharacter__FUc", 2)
    h.write_both(0x80174030 + 0x3F, b"\x05")
    h.compare("SAVE_GetUnlockedCharacter__FUc", 3)

    # 6. APP_ResetTempMemHeap__Fv
    h.write_both(0x800FCCA8, struct.pack(">I", 0))
    h.compare("APP_ResetTempMemHeap__Fv", mem_ranges=((0x800FCCA8, 4),))

    # 7. TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F
    h.compare("TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F", 0, 0, 0)

    # 8. func_80079634
    h.compare("func_80079634")

    # 9. func_8007963C
    h.compare("func_8007963C")

    # 10. setGDS__9C2DSpriteP7PSR_GDS
    sprite = 0x801C4000
    gds = 0x801C5000
    h.compare("setGDS__9C2DSpriteP7PSR_GDS", sprite, gds, mem_ranges=((sprite, 4),))

    # 11. func_800101C0
    h.write_both(sprite + 0x10, struct.pack(">f", 3.14159))
    h.compare("func_800101C0", sprite)

    # 12. func_800101C8
    h.write_both(sprite + 0x14, struct.pack(">f", 2.71828))
    h.compare("func_800101C8", sprite)

    # 13. func_8001083C
    h.compare("func_8001083C", sprite, 0x1234, mem_ranges=((sprite + 0x88, 2),))

    # 14. func_80010844
    h.compare("func_80010844", sprite, 0xAB, mem_ranges=((sprite + 0x8A, 1),))

    # 15. func_8001084C
    h.compare("func_8001084C", sprite, 0x5678, mem_ranges=((sprite + 0x7C, 2),))

    # 16. func_80010854
    h.compare("func_80010854", sprite, 0xDEADBEEF, mem_ranges=((sprite + 0x84, 4),))


def test_batch_18(h: PlayerHarness):
    print("Testing Batch 18 functions...")

    # 1. func_800091C8
    h.compare("func_800091C8")

    # 2. func_8000D23C
    h.compare("func_8000D23C")

    # 3. func_8000D240
    h.compare("func_8000D240")

    # 4. func_8000D244
    h.compare("func_8000D244")

    # 5. func_8000F504
    h.compare("func_8000F504")

    # 6. func_8000FC40
    h.compare("func_8000FC40")

    # 7. InitialiseMPEG__9CFrontEnd
    h.compare("InitialiseMPEG__9CFrontEnd", 0)

    # 8. func_80009F98
    h.compare("func_80009F98")

    # 9. func_8000A468
    obj = 0x815E0000
    h.write_both(obj + 1, b"\x42")
    h.compare("func_8000A468", obj)

    # 10. func_8000F518
    h.compare("func_8000F518")

    # 11. func_80012AC0
    h.compare("func_80012AC0", obj, 0x77, mem_ranges=((obj + 0x8ED, 1),))

    # 12. func_80012AC8
    h.write_both(obj + 0x8ED, b"\x55")
    h.compare("func_80012AC8", obj)

    # 13. func_80012B50
    h.compare("func_80012B50", obj, 0x99, mem_ranges=((obj + 0x8EC, 1),))

    # 14. func_8001598C
    h.compare("func_8001598C", obj, 0x11223344, mem_ranges=((obj + 0x258, 4),))

    # 15. func_80015994
    h.write_both(obj + 0x5C, struct.pack(">I", 0xCAFEBABE))
    h.compare("func_80015994", obj)

    # 16. func_8002C028
    h.compare("func_8002C028", obj, 0xAABBCCDD, mem_ranges=((obj + 0x250, 4),))


def test_batch_19(h: PlayerHarness):
    print("Testing Batch 19 functions...")

    # 1. func_800C71D8
    h.compare("func_800C71D8")

    # 2. func_800C71E4
    h.compare("func_800C71E4")

    # 3. func_800C7270
    h.compare("func_800C7270")

    # 4. sceSifLoadModule
    h.compare("sceSifLoadModule")

    # 5. func_800C71E8
    h.compare("func_800C71E8")

    # 6. func_800087C8
    h.write_both(0x800FC1E0, struct.pack(">I", 0))
    h.compare("func_800087C8", 0x12345678, mem_ranges=((0x800FC1E0, 4),))

    # 7. func_80009FA0
    h.compare("func_80009FA0")

    # 8. func_8000FC34
    h.compare("func_8000FC34")

    # 9. func_800103C8
    obj = 0x815E0000
    h.write_both(obj + 0x28, struct.pack(">I", 0x99999999))
    h.compare("func_800103C8", obj, mem_ranges=((obj + 0x28, 4),))

    # 10. func_800123A8
    h.write_both(obj + 0x73C, struct.pack(">I", 0))
    h.compare("func_800123A8", obj, mem_ranges=((obj + 0x73C, 4),))

    # 11. func_8002BD94
    h.write_both(obj + 0x254, b"\x00")
    h.compare("func_8002BD94", obj, mem_ranges=((obj + 0x254, 1),))

    # 12. func_800091B8
    h.write_both(obj + 1, b"\xFF\xFF")
    h.compare("func_800091B8", obj, mem_ranges=((obj + 1, 2),))

    # 13. func_8000F508
    h.write_both(0x801A5B18, struct.pack(">I", 0x12345678))
    h.compare("func_8000F508", mem_ranges=((0x801A5B18, 4),))

    # 14. func_80009F80
    h.write_both(obj, struct.pack(">4I", 1, 2, 3, 4))
    h.compare("func_80009F80", obj, mem_ranges=((obj, 16),))

    # 15. func_8000A470
    h.write_both(obj, bytes([5, 3]))
    h.compare("func_8000A470", obj)
    h.write_both(obj, bytes([2, 9]))
    h.compare("func_8000A470", obj)

    # 16. APP_AreWeInGameMode__Fv
    h.write_both(0x80194BB9, b"\x07")
    h.compare("APP_AreWeInGameMode__Fv")
    h.write_both(0x80194BB9, b"\x02")
    h.compare("APP_AreWeInGameMode__Fv")


def test_batch_20(h: PlayerHarness):
    print("Testing Batch 20 functions...")

    # 1. func_8009E36C
    h.write_both(0x80259CD8, struct.pack(">H", 0x1234))
    h.compare("func_8009E36C")

    # 2. func_800C7274
    h.write_both(0x80189DF0, struct.pack(">I", 0))
    h.compare("func_800C7274", 0x44332211, mem_ranges=((0x80189DF0, 4),))

    # 3. func_800C7280
    h.write_both(0x80189DF4, struct.pack(">I", 0))
    h.compare("func_800C7280", 0x55443322, mem_ranges=((0x80189DF4, 4),))

    # 4. func_800C728C
    h.write_both(0x80189DF8, struct.pack(">I", 0))
    h.compare("func_800C728C", 0x66554433, mem_ranges=((0x80189DF8, 4),))

    # 5-12. func_800077D4 family
    grid = 0x815E0000
    h.write_both(grid + 0xB4, b"\xB5")
    h.compare("func_800077D4", grid, 1, 2)
    h.compare("func_8000781C", grid, 1, 2)
    h.compare("func_80007838", grid, 1, 2)
    h.compare("func_80007854", grid, 1, 2)
    h.compare("func_80007870", grid, 1, 2)
    h.compare("func_8000788C", grid, 1, 2)
    h.compare("func_800078A8", grid, 1, 2)
    h.compare("func_800078C4", grid, 1, 2)

    # 13. func_80009664
    h.compare("func_80009664")

    # 14. func_8000C684
    h.compare("func_8000C684")

    # 15. func_8000916C
    h.write_both(grid, b"\xFF" * 16)
    h.compare("func_8000916C", grid, mem_ranges=((grid, 12),))

    # 16. func_800091CC
    h.compare("func_800091CC", grid, mem_ranges=((grid, 8), (0x800FC218, 4)))


def test_batch_21(h: PlayerHarness):
    print("Testing Batch 21 functions...")

    obj = 0x815E0000

    # 1. func_8000898C
    h.write_both(0x800FC1E8, struct.pack(">I", 100))
    h.compare("func_8000898C", 0, 30, mem_ranges=((0x800FC1E8, 4),))

    # 2. func_80010E74
    h.compare("func_80010E74", obj, fargs=(2.5,), mem_ranges=((obj + 0x74, 8),))

    # 3. func_800087B0
    h.compare("func_800087B0")

    # 4. func_80010E5C
    h.compare("func_80010E5C", obj, mem_ranges=((obj + 0x80, 4),))

    # 5. func_80009D30
    h.compare("func_80009D30", obj)

    # 6. func_8000FC44
    h.compare("func_8000FC44")

    # 7. func_80010660
    src = 0x815E1000
    h.write_both(src, struct.pack(">4I", 11, 22, 33, 44))
    h.compare("func_80010660", obj, src, mem_ranges=((obj + 0x58, 16),))

    # 8. GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc
    flags = 0x815E2000
    h.write_both(obj + 8, b"\x01")
    h.write_both(flags, b"\x00")
    h.compare("GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc", obj, 0, flags, mem_ranges=((flags, 1),))
    h.write_both(obj + 8, b"\x05")
    h.compare("GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc", obj, 0, flags, mem_ranges=((flags, 1),))

    # 9. sceGsSyncV
    h.compare("sceGsSyncV")

    # 10. func_80009190
    h.write_both(obj + 1, b"\xFF\xFF")
    h.compare("func_80009190", obj, 0x0F, mem_ranges=((obj, 8),))

    # 11. func_8000A074
    h.compare("func_8000A074", obj, mem_ranges=((obj, 12),))

    # 12. func_8000C620
    h.compare("func_8000C620", obj)

    # 13. func_80010378
    h.write_both(obj, struct.pack(">2I", 0x1111, 0x2222))
    h.compare("func_80010378", obj)

    # 14. func_800103A0
    h.write_both(obj, struct.pack(">2I", 0x3333, 0x4444))
    h.compare("func_800103A0", obj)

    # 15. func_8009FC98
    h.compare("func_8009FC98", obj, 0)

    # 16. func_800C6FC8
    h.compare("func_800C6FC8", obj)


def test_batch_22(h: PlayerHarness):
    print("Testing Batch 22 functions...")

    # 1. DBClose
    h.compare("DBClose")

    # 2. DBOpen
    h.compare("DBOpen")

    # 3. func_800AE7A4
    h.compare("func_800AE7A4")

    # 4. func_800AECAC
    h.compare("func_800AECAC")

    # 5. func_800AEE8C
    h.compare("func_800AEE8C")

    # 6. PSR_SetFieldBlendLevel
    h.compare("PSR_SetFieldBlendLevel")

    # 7. PSR_SetBlackAsAlpha
    h.compare("PSR_SetBlackAsAlpha")

    # 8. func_800B6D84
    h.compare("func_800B6D84")

    # 9. PSR_SFX_SetDebugConsole
    h.compare("PSR_SFX_SetDebugConsole")

    # 10. func_800B6DB4
    h.compare("func_800B6DB4")

    # 11. func_800B6DC0
    h.compare("func_800B6DC0")

    # 12. func_800B6DC4
    h.compare("func_800B6DC4")

    # 13. PSR_FlipBuffers
    h.compare("PSR_FlipBuffers")

    # 14. func_800BBCCC
    h.compare("func_800BBCCC")

    # 15. func_800BBCE4
    h.compare("func_800BBCE4")

    # 16. func_800BF4C0
    h.compare("func_800BF4C0")


def test_batch_23(h: PlayerHarness):
    print("Testing Batch 23 functions...")

    obj = 0x815E0000

    # 1. func_800C0368
    h.compare("func_800C0368")

    # 2. func_800C10AC
    h.compare("func_800C10AC")

    # 3. func_800C57BC
    h.compare("func_800C57BC")

    # 4. func_800CB15C
    h.compare("func_800CB15C")

    # 5. func_800CBDB0
    h.compare("func_800CBDB0")

    # 6. func_800CCA60
    h.compare("func_800CCA60")

    # 7. func_800CDC58
    h.compare("func_800CDC58")

    # 8. func_8008005C
    h.compare("func_8008005C")

    # 9. func_800AF424
    h.write_both(obj + 0x32, struct.pack(">H", 0x4321))
    h.compare("func_800AF424", obj)

    # 10. func_800B6A90
    h.compare("func_800B6A90")

    # 11. func_800B6A98
    h.compare("func_800B6A98")

    # 12. func_800B6DAC
    h.compare("func_800B6DAC")

    # 13. func_800B6DB8
    h.compare("func_800B6DB8")

    # 14. func_800D01DC
    h.write_both(obj, struct.pack(">4I", 0, 0, 0, 0))
    h.compare("func_800D01DC", obj, mem_ranges=((obj, 16),))

    # 15. func_800D01F0
    h.write_both(obj, struct.pack(">4I", 0, 0, 0, 0))
    h.compare("func_800D01F0", obj, mem_ranges=((obj, 16),))

    # 16. func_800B27B0
    h.compare("func_800B27B0", 0)
    h.compare("func_800B27B0", 1)
    h.compare("func_800B27B0", 2)
    h.compare("func_800B27B0", 16)
    h.compare("func_800B27B0", 255)


def test_batch_24(h: PlayerHarness):
    print("Testing Batch 24 functions...")

    # 1. func_80088414
    h.compare("func_80088414", 0x12345678)

    # 2. func_8008841C
    h.compare("func_8008841C", 0x23456789)

    # 3. func_80088424
    h.compare("func_80088424", 0x3456789A)

    # 4. func_8008842C
    h.compare("func_8008842C", 0x456789AB)

    # 5. func_80088434
    h.compare("func_80088434", 0x56789ABC)

    # 6. func_8008843C
    h.compare("func_8008843C", 0x6789ABCD)

    # 7. PPCMfmsr
    h.compare("PPCMfmsr")

    # 8. PPCMfhid0
    h.compare("PPCMfhid0")

    # 9. PPCMthid0
    h.compare("PPCMthid0", 0)

    # 10. PPCMfl2cr
    h.compare("PPCMfl2cr")

    # 11. PPCMtdec
    h.compare("PPCMtdec", 1000)

    # 12. PPCMfhid2
    h.compare("PPCMfhid2")

    # 13. PPCMthid2
    h.compare("PPCMthid2", 0)

    # 14. PPCMtwpar
    h.compare("PPCMtwpar", 0)

    # 15. PPCSetFpNonIEEEMode
    h.compare("PPCSetFpNonIEEEMode")

    # 16. func_800C7868
    h.compare("func_800C7868")


def test_batch_25(h: PlayerHarness):
    print("Testing Batch 25 functions...")

    obj = 0x815E0000
    src = 0x815E1000

    # 1. func_800814C8
    h.compare("func_800814C8", fargs=(-12.34,))
    h.compare("func_800814C8", fargs=(56.78,))

    # 2. func_8007C24C
    h.write_both(src, struct.pack(">2I", obj, 42))
    h.write_both(obj + 0x44, struct.pack(">I", 10))
    h.compare("func_8007C24C", obj + 0x100, src, mem_ranges=((obj + 0x100, 8), (obj + 0x44, 4)))

    # 3. musunk_FUN_8007c2f0
    h.write_both(src, struct.pack(">I", obj))
    h.write_both(obj + 0x44, struct.pack(">I", 10))
    h.compare("musunk_FUN_8007c2f0", src, mem_ranges=((src, 4), (obj + 0x44, 4)))

    # 4. func_800C5A54
    h.compare("func_800C5A54", obj, fargs=(1.0, 2.0, 3.0, 4.0), mem_ranges=((obj + 0x24, 0x14),))

    # 5. func_800BB340
    h.compare("func_800BB340")

    # 6. func_800BCF9C
    h.compare("func_800BCF9C")

    # 7. func_800BF40C
    h.compare("func_800BF40C")

    # 8. func_800BF42C
    h.compare("func_800BF42C")

    # 9. func_800BF44C
    h.compare("func_800BF44C")

    # 10. func_800C10B0
    h.compare("func_800C10B0")

    # 11. func_800B5CF8
    h.compare("func_800B5CF8")

    # 12. func_800B5D18
    h.compare("func_800B5D18")

    # 13. func_800B5D38
    h.compare("func_800B5D38")

    # 14. OSGetTick
    h.compare("OSGetTick")

    # 15. APP_Malloc__FUiUiUi
    h.compare("APP_Malloc__FUiUiUi", 128, 32, 0)

    # 16. func_800AE1A4
    h.compare("func_800AE1A4", obj, 1)
    h.compare("func_800AE1A4", obj, 0)


def test_batch_26(h: PlayerHarness):
    print("Testing Batch 26 functions...")

    obj = 0x815E0000
    sub = 0x815E1000

    # 1. func_8007C9BC
    h.write_both(obj + 4, struct.pack(">I", sub))
    h.write_both(sub + 4, struct.pack(">I", 10))
    h.compare("func_8007C9BC", obj, mem_ranges=((sub + 4, 4),))

    # 2. func_8007C9D0
    h.write_both(obj + 4, struct.pack(">I", sub))
    h.write_both(sub + 4, struct.pack(">I", 10))
    h.compare("func_8007C9D0", obj, mem_ranges=((sub + 4, 4),))

    # 3. func_800C5A78
    h.compare("func_800C5A78", obj, 0x12, mem_ranges=((obj + 0x50, 4),))
    h.compare("func_800C5A78", 0, 0x12)

    # 4. func_800D01B4
    h.write_both(obj, struct.pack(">4I", 0, 0, 0, 0))
    h.compare("func_800D01B4", obj, mem_ranges=((obj, 16),))

    # 5. func_800D01C8
    h.write_both(obj, struct.pack(">4I", 0, 0, 0, 0))
    h.compare("func_800D01C8", obj, mem_ranges=((obj, 16),))

    # 6. func_800D04EC
    h.write_both(obj + 0x10, struct.pack(">I", 0x12345678))
    h.compare("func_800D04EC", obj, sub, mem_ranges=((obj + 0x10, 4), (sub, 4)))

    # 7. OSInitThreadQueue
    h.write_both(obj, struct.pack(">4I", 0xFF, 0xFF, 0xFF, 0xFF))
    h.compare("OSInitThreadQueue", obj, mem_ranges=((obj, 8),))

    # 8. ICFlashInvalidate
    h.compare("ICFlashInvalidate")

    # 9. DCEnable
    h.compare("DCEnable")

    # 10. ICEnable
    h.compare("ICEnable")

    # 11. func_800B8518
    h.compare("func_800B8518")

    # 12. OSSetCurrentHeap
    h.write_both(0x802594E0, struct.pack(">I", 5))
    h.compare("OSSetCurrentHeap", 10, mem_ranges=((0x802594E0, 4),))

    # 13. OSGetTime
    h.compare("OSGetTime")

    # 14. func_800BBCD0
    h.compare("func_800BBCD0", 3)

    # 15. __OSGetDIConfig
    h.write_both(0xCC006024, struct.pack(">I", 0xAB))
    h.compare("__OSGetDIConfig")

    # 16. CHR_ReturnNumberOfFrames
    anim_table = 0x815E2000
    h.write_both(obj + 0x38, struct.pack(">I", anim_table))
    h.write_both(anim_table + 4, struct.pack(">H", 120))
    h.write_both(anim_table + 20, struct.pack(">H", 240))
    h.compare("CHR_ReturnNumberOfFrames", obj, 0)
    obj_null = 0x815E3000
    h.write_both(obj_null + 0x38, struct.pack(">I", 0))
    h.compare("CHR_ReturnNumberOfFrames", obj_null, 0)


def test_batch_27(h: PlayerHarness):
    print("Testing Batch 27 functions...")

    # 1. PPCMtmsr
    h.compare("PPCMtmsr", 0x40)

    # 2. func_80085E08
    h.compare("func_80085E08")

    # 3. OSGetArenaHi / 5. OSSetArenaHi
    h.write_both(0x802599F8, struct.pack(">I", 0x81700000))
    h.compare("OSGetArenaHi")
    h.compare("OSSetArenaHi", 0x81750000, mem_ranges=((0x802599F8, 4),))
    h.compare("OSGetArenaHi")

    # 4. OSGetArenaLo / 6. OSSetArenaLo
    h.write_both(0x802594E8, struct.pack(">I", 0x80300000))
    h.compare("OSGetArenaLo")
    h.compare("OSSetArenaLo", 0x80350000, mem_ranges=((0x802594E8, 4),))
    h.compare("OSGetArenaLo")

    # 7. func_800CAA44
    h.write_both(0x80259E08, struct.pack(">I", 0x12345678))
    h.compare("func_800CAA44")

    # 8. func_800CBE48
    h.write_both(0x80259E80, struct.pack(">I", 0x87654321))
    h.compare("func_800CBE48")

    # 9. func_800CCFF0
    h.write_both(0x80259E78, struct.pack(">I", 0x11223344))
    h.compare("func_800CCFF0")

    # 10. func_800CCFF8
    h.write_both(0x80259E7C, struct.pack(">I", 0x55667788))
    h.compare("func_800CCFF8")

    # 11. func_800CDC5C / 12. func_800CDC64
    h.compare("func_800CDC5C", 0xAABBCCDD, mem_ranges=((0x80259EA0, 4),))
    h.compare("func_800CDC64")

    # 13. func_800D0764
    h.compare("func_800D0764", fargs=(12.34,), mem_ranges=((0x80259EB0, 4),))

    # 14. func_800D076C
    h.compare("func_800D076C", fargs=(56.78,), mem_ranges=((0x80259EB4, 4),))

    # 15. func_800D0A90
    h.write_both(0x80259EB8, struct.pack(">I", 0x99887766))
    h.compare("func_800D0A90")

    # 16. func_800CAA38
    h.compare("func_800CAA38", 0x11112222, 0x33334444, mem_ranges=((0x80259DC8, 4), (0x80259DD0, 4)))


def test_batch_28(h: PlayerHarness):
    print("Testing Batch 28 functions...")

    # 1. OSGetCurrentContext
    h.write_both(0x800000D4, struct.pack(">I", 0x81440000))
    h.compare("OSGetCurrentContext")

    # 2. OSGetCurrentThread
    h.write_both(0x800000E4, struct.pack(">I", 0x81450000))
    h.compare("OSGetCurrentThread")

    # 3. func_800B3F1C / 4. func_800B3F28
    h.compare("func_800B3F1C", fargs=(42.5,), mem_ranges=((0x801886B4, 4),))
    h.compare("func_800B3F28")

    # 5. func_800B3F48
    h.write_both(0x801886B0, struct.pack(">I", 0x12344321))
    h.compare("func_800B3F48")

    # 6. func_800B4B5C / 7. func_800B4B68
    h.compare("func_800B4B5C", 0x55AA55AA, mem_ranges=((0x801886C4, 4),))
    h.compare("func_800B4B68")

    # 8. PSR_SetCurrentBackgroundTexture
    h.compare("PSR_SetCurrentBackgroundTexture", 0x81600000, mem_ranges=((0x80188728, 4),))

    # 9. PSR_SetCurrentLightingEnv
    h.compare("PSR_SetCurrentLightingEnv", 0x81610000, mem_ranges=((0x80188730, 4),))

    # 10. func_800B65EC
    h.write_both(0x80188760, struct.pack(">I", 0x77889900))
    h.compare("func_800B65EC")

    # 11. func_800B6E08
    h.write_both(0x801887C8, struct.pack(">I", 0x33445566))
    h.compare("func_800B6E08")

    # 12. func_800B7F78
    h.compare("func_800B7F78", 0xDEADBEEF, mem_ranges=((0x801887E0, 4),))

    # 13. func_800B82F8
    h.write_both(0x801F7A68, struct.pack(">I", 0xCAFEBABE))
    h.compare("func_800B82F8")

    # 14. func_800B9DFC
    h.write_both(0x80188770, struct.pack(">I", 0x99AABBCC))
    h.compare("func_800B9DFC")

    # 15. PSR_RegisterMalloc
    h.compare("PSR_RegisterMalloc", 0x80010000, mem_ranges=((0x8018887C, 4),))

    # 16. func_800B9F20
    h.write_both(0x801F7D60, struct.pack(">I", 0xFEEDFACE))
    h.compare("func_800B9F20")


def test_batch_29(h: PlayerHarness):
    print("Testing Batch 29 functions...")

    # 1. PSR_SetShadowVolumeMode
    h.compare("PSR_SetShadowVolumeMode", 3, mem_ranges=((0x80188970, 4),))

    # 2. func_800CB980
    h.compare("func_800CB980")

    # 3. func_800CC814
    h.compare("func_800CC814")

    # 4. OSCreateAlarm
    alarm_addr = 0x81680000
    h.write_both(alarm_addr, struct.pack(">II", 0x12345678, 0x87654321))
    h.compare("OSCreateAlarm", alarm_addr, mem_ranges=((alarm_addr, 8),))

    # 5. func_800B5AF4
    h.write_both(0x80188734, struct.pack(">I", 0x99))
    h.compare("func_800B5AF4", mem_ranges=((0x80188734, 4),))

    # 6. func_800C78A8
    out_obj = 0x81681000
    h.compare("func_800C78A8", 0, out_obj, mem_ranges=((out_obj + 4, 4),))

    # 7. func_800CA694
    h.write_both(0x80259DC8, struct.pack(">II", 0x11111111, 0x22222222))
    h.compare("func_800CA694", mem_ranges=((0x80259DC8, 8),))

    # 8. func_800B3F34
    h.write_both(0x801886B0, struct.pack(">I", 0x10203040))
    h.compare("func_800B3F34", 0x50607080, mem_ranges=((0x801886B0, 4),))

    # 9. func_800B82E4
    h.write_both(0x80188810 + 8, struct.pack(">I", 0xA1B2C3D4))
    h.compare("func_800B82E4", 2)

    # 10. func_800C4C70
    h.write_both(0x80259794, struct.pack(">I", 99))
    h.compare("func_800C4C70", mem_ranges=((0x80259794, 4),))

    # 11. func_800CB160
    h.write_both(0x80259E10, struct.pack(">I", 0x123))
    h.compare("func_800CB160", 0x456, mem_ranges=((0x80259E10, 4),))
    h.compare("func_800CB160", 0x456, mem_ranges=((0x80259E10, 4),))

    # 12. func_800CA0C0
    h.write_both(0x80229E90 + 12, struct.pack(">I", 0x55AA1122))
    h.compare("func_800CA0C0", 3)

    # 13. func_800C2A4C
    h.compare("func_800C2A4C", mem_ranges=((0x80259770, 4), (0x8025977C, 8),))

    # 14. __OSGetExceptionHandler / 15. __OSSetExceptionHandler
    exc_table = 0x81682000
    h.write_both(0x802599C4, struct.pack(">I", exc_table))
    h.write_both(exc_table + 4 * 5, struct.pack(">I", 0x80001000))
    h.compare("__OSGetExceptionHandler", 5)
    h.compare("__OSSetExceptionHandler", 5, 0x80002000, mem_ranges=((exc_table + 4 * 5, 4),))
    h.compare("__OSGetExceptionHandler", 5)

    # 16. __DBIsExceptionMarked
    db_info = 0x81683000
    h.write_both(0x80259A98, struct.pack(">I", db_info))
    h.write_both(db_info + 4, struct.pack(">I", 0x00000020)) # bit 5 set
    h.compare("__DBIsExceptionMarked", 5)
    h.compare("__DBIsExceptionMarked", 4)


def test_batch_30(h: PlayerHarness):
    print("Testing Batch 30 functions...")

    # 1. __OSSyncSram
    h.write_both(0x801ED6EC, struct.pack(">I", 0x12344321))
    h.compare("__OSSyncSram")

    # 2. SITransferCommands
    h.compare("SITransferCommands", mem_ranges=((0xCC006438, 4),))

    # 3. func_800CA2D4 / 14. func_800CA2E4
    node1 = 0x81684000
    node2 = 0x81684020
    h.write_both(0x80259DC0, struct.pack(">I", 0))
    h.compare("func_800CA2D4", node1, mem_ranges=((node1 + 8, 4), (0x80259DC0, 4),))
    h.compare("func_800CA2D4", node2, mem_ranges=((node2 + 8, 4), (0x80259DC0, 4),))
    h.compare("func_800CA2E4", mem_ranges=((0x80259DC0, 4),))
    h.compare("func_800CA2E4", mem_ranges=((0x80259DC0, 4),))

    # 4. DSPCheckMailToDSP
    h.write_both(0xCC005000, struct.pack(">H", 0x8000))
    h.compare("DSPCheckMailToDSP")
    h.write_both(0xCC005000, struct.pack(">H", 0x7FFF))
    h.compare("DSPCheckMailToDSP")

    # 5. func_800D0990
    h.write_both(0xCC005004, struct.pack(">H", 0x8000))
    h.compare("func_800D0990")
    h.write_both(0xCC005004, struct.pack(">H", 0x0000))
    h.compare("func_800D0990")

    # 6. func_8007FACC
    h.write_both(0xCC006828, struct.pack(">I", 0xFF))
    h.compare("func_8007FACC", mem_ranges=((0xCC006828, 4),))

    # 7. __OSGetInterruptHandler / 11. __OSSetInterruptHandler
    intr_table = 0x81685000
    h.write_both(0x80259A00, struct.pack(">I", intr_table))
    h.write_both(intr_table + 4 * 3, struct.pack(">I", 0x80003000))
    h.compare("__OSGetInterruptHandler", 3)
    h.compare("__OSSetInterruptHandler", 3, 0x80004000, mem_ranges=((intr_table + 4 * 3, 4),))
    h.compare("__OSGetInterruptHandler", 3)

    # 8. SISetCommand
    h.compare("SISetCommand", 2, 0x11223344, mem_ranges=((0xCC006400 + 2 * 12, 4),))

    # 9. DSPSendMailToDSP
    h.compare("DSPSendMailToDSP", 0xDEADBEEF, mem_ranges=((0xCC005000, 4),))

    # 10. DSPReadMailFromDSP
    h.write_both(0xCC005004, struct.pack(">HH", 0xCAFE, 0xBABE))
    h.compare("DSPReadMailFromDSP")

    # 12. func_800B654C
    out_a = 0x81686000
    out_b = 0x81686004
    h.write_both(0x80188770, struct.pack(">I", 0x77777777))
    h.write_both(0x8018876C, struct.pack(">I", 0x88888888))
    h.compare("func_800B654C", out_a, out_b, mem_ranges=((out_a, 4), (out_b, 4),))

    # 13. func_800C7CB4
    h.write_both(0x800F6CA1 + 2, struct.pack(">B", 1))
    h.write_both(0x800F6CA1 + 3, struct.pack(">B", 0))
    h.compare("func_800C7CB4", 2)
    h.compare("func_800C7CB4", 3)

    # 15. func_80090EA8
    h.write_both(0x80185D2C, struct.pack(">i", -1))
    h.compare("func_80090EA8")
    h.write_both(0x80185D2C, struct.pack(">i", 10))
    h.compare("func_80090EA8")

    # 16. func_800CA6F8
    out_ptr = 0x81686010
    h.write_both(0x80259DEC, struct.pack(">I", 2))
    h.compare("func_800CA6F8", out_ptr, mem_ranges=((out_ptr, 4),))


def test_batch_31(h: PlayerHarness):
    print("Testing Batch 31 functions...")

    # 1. func_800CA7A8
    out_1 = 0x81690000
    h.write_both(0x80259DEC, struct.pack(">I", 3))
    h.compare("func_800CA7A8", out_1, mem_ranges=((out_1, 4),))

    # 2. func_800CA7C4
    out_2 = 0x81690004
    h.write_both(0x80259DF0, struct.pack(">I", 4))
    h.compare("func_800CA7C4", out_2, mem_ranges=((out_2, 4),))

    # 3. func_800CA7E0
    out_3 = 0x81690008
    h.write_both(0x80259DF4, struct.pack(">I", 5))
    h.compare("func_800CA7E0", out_3, mem_ranges=((out_3, 4),))

    # 4. func_800CEC8C
    arg_obj = 0x81690010
    h.write_both(arg_obj + 0x18, struct.pack(">I", 2))
    h.write_both(0x80243580 + 2 * 0x60 + 0x1C, struct.pack(">I", 0xA1B2C3D4))
    h.compare("func_800CEC8C", arg_obj)

    # 5. func_80080D6C
    h.write_both(0x80183D00, struct.pack(">I", 0))
    h.write_both(0x80183A3C, struct.pack(">I", 99))
    h.compare("func_80080D6C", -0x8000, mem_ranges=((0x80183D00, 4), (0x80183A3C, 4),))
    h.compare("func_80080D6C", 100, mem_ranges=((0x80183D00, 4), (0x80183A3C, 4),))

    # 6. func_800C9C24
    node_6 = 0x81690030
    h.compare("func_800C9C24", node_6, 0x11111111, 0x22222222, mem_ranges=((node_6, 12),))
    h.compare("func_800C9C24", 0, 0x11111111, 0x22222222)

    # 7. func_800CA2B4
    node_7 = 0x81690040
    h.write_both(0x80229E90, struct.pack(">I", 0x81690000))
    h.compare("func_800CA2B4", node_7, mem_ranges=((node_7, 16), (0x80229E90, 4),))

    # 8. func_800CA6D8
    out_8 = 0x81690060
    h.write_both(0x80259DE8, struct.pack(">I", 1))
    h.compare("func_800CA6D8", out_8, mem_ranges=((out_8, 4),))

    # 9. func_800CA714
    out_9 = 0x81690064
    h.write_both(0x80259DEC, struct.pack(">I", 1))
    h.compare("func_800CA714", out_9, mem_ranges=((out_9, 4),))

    # 10. func_800CA734
    out_10 = 0x81690068
    h.write_both(0x80259DEC, struct.pack(">I", 1))
    h.compare("func_800CA734", out_10, mem_ranges=((out_10, 4),))

    # 11. func_800CA754
    out_11 = 0x8169006C
    h.write_both(0x80259DEC, struct.pack(">I", 1))
    h.compare("func_800CA754", out_11, mem_ranges=((out_11, 4),))

    # 12. func_800CEAE8
    arg_12 = 0x81690070
    h.write_both(arg_12 + 0x18, struct.pack(">I", 3))
    h.write_both(0x80243580 + 3 * 0x60, struct.pack(">I", 0x99999999))
    h.compare("func_800CEAE8", arg_12, mem_ranges=((0x80243580 + 3 * 0x60, 4),))

    # 13. rand
    rand_ctx = 0x81690080
    h.write_both(0x802594CC, struct.pack(">I", rand_ctx))
    h.write_both(rand_ctx + 0x58, struct.pack(">I", 12345))
    h.compare("rand", mem_ranges=((rand_ctx + 0x58, 4),))
    h.compare("rand", mem_ranges=((rand_ctx + 0x58, 4),))

    # 14. PSR_SetRendererMaximum
    h.compare("PSR_SetRendererMaximum", 5, 0x12345678, mem_ranges=((0x80188884 + 5 * 4, 4),))
    h.compare("PSR_SetRendererMaximum", 0x20, 0x12345678)
    h.compare("PSR_SetRendererMaximum", 5, 0)

    # 15. func_800CB138
    h.compare("func_800CB138", mem_ranges=((0x80259E00, 20),))

    # 16. OSGetConsoleType
    h.write_both(0x802599A0, struct.pack(">I", 0))
    h.compare("OSGetConsoleType")
    con_info = 0x81690100
    h.write_both(0x802599A0, struct.pack(">I", con_info))
    h.write_both(con_info + 0x2C, struct.pack(">I", 0x00000001))
    h.compare("OSGetConsoleType")


def test_batch_32(h: PlayerHarness):
    print("Testing Batch 32 functions...")

    # 1. func_8007FAB4
    h.write_both(0xCC006828, struct.pack(">I", 0x12345678))
    h.compare("func_8007FAB4", mem_ranges=((0xCC006828, 4),))

    # 2. func_800C01AC
    in_vec = 0x81691000
    h.write_both(in_vec, struct.pack(">fff", 1.5, 2.5, 3.5))
    h.compare("func_800C01AC", in_vec, mem_ranges=((0x80204504, 12),))

    # 3. func_800C0D88
    for initial in list(range(35)) + [0x7FFFFFFF, 0xFFFFFFE0, 0xFFFFFFFE, 0xFFFFFFFF]:
        h.write_both(0x80259744, struct.pack(">I", initial))
        h.compare("func_800C0D88", mem_ranges=((0x80259744, 4),))

    # 4. PSR_SetShadowVolumeIntensity
    h.compare("PSR_SetShadowVolumeIntensity", 50, mem_ranges=((0x80188968, 4),))
    h.compare("PSR_SetShadowVolumeIntensity", 200, mem_ranges=((0x80188968, 4),))

    # 5. func_800BF4F8
    val_ptr = 0x81691020
    h.write_both(val_ptr, struct.pack(">i", 123456))
    h.compare("func_800BF4F8", val_ptr)
    h.compare("func_800BF4F8", 0)
    h.compare("func_800BF4F8", -1)

    # 6. func_800C0EBC
    vec_a = 0x81691030
    vec_b = 0x81691040
    h.write_both(vec_a, struct.pack(">fff", 1.0, 2.0, 3.0))
    h.write_both(vec_b, struct.pack(">fff", 4.0, 5.0, 6.0))
    h.compare("func_800C0EBC", vec_a, vec_b)

    # 7. func_800C21AC
    h.write_both(0x80204970 + 0xB0, struct.pack(">I", 0x11223344))
    h.write_both(0x80204970 + 0xA8, struct.pack(">I", 0x55667788))
    h.compare("func_800C21AC", mem_ranges=((0x80204970 + 0xA4, 52),))

    # 8. func_800CEB08
    arg_8 = 0x81691060
    h.write_both(arg_8 + 0x18, struct.pack(">I", 1))
    h.write_both(0x80243580 + 1 * 0x60 + 4, struct.pack(">I", 0))
    h.compare("func_800CEB08", arg_8, 0xABCDEF01, mem_ranges=((0x80243580 + 1 * 0x60 + 4, 8),))

    # 9. func_800CEB30
    arg_9 = 0x81691070
    h.write_both(arg_9 + 0x18, struct.pack(">I", 2))
    h.write_both(0x80243580 + 2 * 0x60 + 4, struct.pack(">I", 0))
    h.compare("func_800CEB30", arg_9, 0x23456789, mem_ranges=((0x80243580 + 2 * 0x60 + 4, 12),))

    # 10. func_800CEC64
    arg_10 = 0x81691080
    h.write_both(arg_10 + 0x18, struct.pack(">I", 3))
    h.write_both(0x80243580 + 3 * 0x60 + 4, struct.pack(">I", 0))
    h.compare("func_800CEC64", arg_10, 0x3456789A, mem_ranges=((0x80243580 + 3 * 0x60 + 4, 28),))

    # 11. func_800077F0
    grid = 0x81691100
    h.write_both(grid + (1 * 0x18 + 2 * 0x30) + 0x50, struct.pack(">I", 1))
    h.write_both(grid + (2 * 0x18 + 2 * 0x30) + 0x50, struct.pack(">I", 0))
    h.compare("func_800077F0", grid, 2, 1)
    h.compare("func_800077F0", grid, 2, 2)

    # 12. func_80008A4C
    obj_12 = 0x81691200
    h.compare("func_80008A4C", obj_12, mem_ranges=((obj_12, 0x1330), (0x800FC1F0, 4),))

    # 13. UpdateGravityVector__12CEnvironmentP5Vec3F
    vec_13 = 0x81691300
    h.write_both(0x801A5C20, struct.pack(">f", -0.5))
    h.write_both(0x800F28E4, struct.pack(">f", -10.0))
    h.write_both(vec_13, struct.pack(">fff", 0.0, -9.8, 0.0))
    h.compare("UpdateGravityVector__12CEnvironmentP5Vec3F", 0, vec_13, mem_ranges=((vec_13, 12),))
    h.compare("UpdateGravityVector__12CEnvironmentP5Vec3F", 0, vec_13, mem_ranges=((vec_13, 12),))
    h.write_both(0x800F28E4, struct.pack(">f", -5.0))
    h.write_both(0x801A5C20, struct.pack(">f", 0.0))

    # 14. func_800CBD84
    h.write_both(0x80259E50, b"\xFF" * 36)
    h.compare("func_800CBD84", mem_ranges=((0x80259E50, 36),))

    # 15. OSClearContext
    ctx_15 = 0x81691400
    h.write_both(0x800000D8, struct.pack(">I", ctx_15))
    h.write_both(ctx_15 + 0x1A0, struct.pack(">HH", 0x1234, 0x5678))
    h.compare("OSClearContext", ctx_15, mem_ranges=((ctx_15 + 0x1A0, 4), (0x800000D8, 4),))

    # 16. DBInit
    h.compare("DBInit", mem_ranges=((0x80259A98, 8), (0x80000048, 4),))


def test_batch_33(h: PlayerHarness):
    print("Testing Batch 33 (Player, Combat, AI & Animation Subsystem)...")

    # 1. func_800627FC
    osd = 0x81694000
    h.write_both(osd, bytes(0x1000))
    h.write_both(osd + 0x20, bytes([1, 5]))
    h.write_both(osd + 0x77e, bytes([2]))
    h.write_both(osd + 0x7e0 + 8, struct.pack(">f", 1.5))
    h.compare("func_800627FC", osd, mem_ranges=((osd, 0x800),))

    # 2. func_800496F8
    ai_2 = 0x81695000
    h.write_both(ai_2, bytes(0x400))
    h.write_both(ai_2 + 0x99, bytes([1]))
    h.write_both(ai_2 + 0x2e5, bytes([20, 30, 40, 50, 60, 70, 80, 90]))
    h.compare("func_800496F8", ai_2, mem_ranges=((ai_2, 0x350),))

    # 3. func_8004D7F4
    ai_3 = 0x81695500
    h.write_both(ai_3, bytes(0x400))
    h.write_both(ai_3 + 0x2e9, bytes([30]))
    h.write_both(ai_3 + 0x2ed, bytes([40]))
    h.compare("func_8004D7F4", ai_3, mem_ranges=((ai_3, 0x300),))

    # 4. func_8004DBC4
    p_4 = PLAYER_BASE
    ai_4 = 0x81695800
    h.write_both(ai_4, bytes(0x200))
    h.write_both(ai_4 + 0x64, struct.pack(">I", p_4))
    h.write_both(ai_4 + 0x68, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(p_4 + 0xB392, struct.pack(">B", 2))
    h.write_both(p_4 + 0xB394, struct.pack(">II", p_4, OTHER_PLAYER_BASE))
    h.write_both(p_4 + 0xB38C, struct.pack(">I", 1))
    h.write_both(p_4 + 0xB388, struct.pack(">I", 1))
    h.write_both(OTHER_PLAYER_BASE + 0xB38C, struct.pack(">I", 1))
    h.write_both(OTHER_PLAYER_BASE + 0xB388, struct.pack(">I", 1))
    h.write_both(OTHER_PLAYER_BASE + 0xB380, struct.pack(">B", 1))
    h.compare("func_8004DBC4", ai_4)

    # 5. func_8004AB18
    ai_5 = 0x81695A00
    tgt_pos_5 = 0x81695B00
    my_pos_5 = 0x81695B10
    h.write_both(ai_5, bytes(0x350))
    h.write_both(ai_5 + 0x64, struct.pack(">I", p_4))
    h.write_both(ai_5 + 0x68, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(ai_5 + 0x2c2, bytes([0]))
    h.write_both(tgt_pos_5, struct.pack(">fff", 0.0, 0.0, 0.0))
    h.write_both(my_pos_5, struct.pack(">fff", 10.0, 0.0, 10.0))
    h.compare("func_8004AB18", ai_5, tgt_pos_5, my_pos_5)

    # 6. Update__11CFacialAnimb
    facial_6 = 0x81696000
    h.write_both(facial_6, bytes(0x400))
    facial_func_data = 0x81696100
    h.write_both(facial_func_data, bytes([7, 0, 0, 0]))
    facial_data = 0x81696400
    h.write_both(facial_data, bytes(0x200))
    h.write_both(facial_6 + 0, struct.pack(">I", facial_data))
    h.write_both(facial_6 + 4, struct.pack(">I", facial_func_data))
    h.write_both(facial_6 + 0x48, struct.pack(">I", 0x81696200))
    h.write_both(facial_6 + 0x4c, struct.pack(">I", 0x81696300))
    h.compare("Update__11CFacialAnimb", facial_6, 0, mem_ranges=((facial_6, 0x100), (facial_data, 0x100)))

    # 7. PLYR_AddInForcedInputs__FUlfUc
    p_7 = PLAYER_BASE
    h.compare("PLYR_AddInForcedInputs__FUlfUc", 0x81500000, 0x1000, 0, fargs=(0.0,))

    # 8. Process__8CPancakeP5Vec3FP10PSR_MATRIX
    pancake_8 = 0x81697000
    pos_8 = 0x81697500
    mtx_8 = 0x81697600
    h.write_both(pancake_8, bytes(0x2800))
    h.write_both(pancake_8 + 0x2768, struct.pack(">I", p_7))
    h.write_both(pancake_8 + 0x277C, struct.pack(">I", pos_8))
    h.write_both(pancake_8 + 0x2784, struct.pack(">I", pos_8))
    h.write_both(pancake_8 + 0x2788, struct.pack(">h", 30))
    h.write_both(pancake_8 + 0x2780, struct.pack(">f", 5.0))
    h.write_both(pos_8, struct.pack(">fff", 1.0, 2.0, 3.0))
    h.compare("Process__8CPancakeP5Vec3FP10PSR_MATRIX", pancake_8, pos_8, mtx_8, mem_ranges=((pos_8, 12),))

    # 9. FreezePlayer__11CPlayerAnimbN31
    anim_9 = 0x81698000
    h.write_both(anim_9, bytes(0x8000))
    h.write_both(anim_9 + 0x834, struct.pack(">I", p_7))
    h.compare("FreezePlayer__11CPlayerAnimbN31", anim_9, 0, 0, 0, 0)

    # 10. PreRenderProcess__11CPlayerAnimb
    anim_10 = 0x81699000
    vec_8a0 = 0x81699500
    h.write_both(anim_10, bytes(0x8000))
    h.write_both(vec_8a0, struct.pack(">fff", 0.0, 0.0, 1.0))
    h.write_both(anim_10 + 0x8a0, struct.pack(">I", vec_8a0))
    h.write_both(anim_10 + 0x834, struct.pack(">I", p_7))
    h.compare("PreRenderProcess__11CPlayerAnimb", anim_10, 0)

    # 11. Reset__11CPlayerAnim
    anim_11 = 0x8169A000
    h.write_both(anim_11, bytes(0x8000))
    h.write_both(anim_11 + 0x834, struct.pack(">I", p_7))
    h.write_both(anim_11 + 0x84c, struct.pack(">I", BASIC_INFO_BASE))
    h.write_both(BASIC_INFO_BASE, bytes([0, 0, 0, 0]))
    h.compare("Reset__11CPlayerAnim", anim_11)

    # 12. Initialise__11CPlayerAnimP5Vec3FN21P15PLYR_BASIC_INFOUc
    anim_12 = 0x8169B000
    pos_12 = 0x8169B500
    h.write_both(anim_12, bytes(0x8000))
    h.write_both(anim_12 + 0x834, struct.pack(">I", p_7))
    basic_12 = 0x8169B600
    h.write_both(basic_12, bytes([0, 0, 0, 0]))
    h.compare("Initialise__11CPlayerAnimP5Vec3FN21P15PLYR_BASIC_INFOUc", anim_12, pos_12, pos_12, pos_12, basic_12, 0)

    # 13. Render__10CPlayerHatP10PSR_MATRIX
    hat_13 = 0x8169C000
    mtx_13 = 0x8169C200
    h.write_both(hat_13, bytes(0x100))
    h.write_both(hat_13 + 0x24, struct.pack(">I", anim_11))
    h.write_both(hat_13 + 0x28, bytes([0]))
    h.compare("Render__10CPlayerHatP10PSR_MATRIX", hat_13, mtx_13)

    # 14. func_8003CFF8
    mgr_14 = 0x8169C500
    h.write_both(mgr_14, bytes(0x300))
    h.write_both(0x801A5C00, struct.pack(">I", 0))
    h.compare("func_8003CFF8", mgr_14, anim_11, mtx_13)

    # 15. ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb
    obj_15 = 0x8169D000
    dir_15 = 0x8169D200
    h.write_both(obj_15, bytes(0x100))
    h.write_both(obj_15 + 0, struct.pack(">I", p_7))
    h.write_both(obj_15 + 0x48, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(p_7 + 0xB3A0, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(dir_15, struct.pack(">fff", 0.0, 1.0, 0.0))
    h.compare("ThrowOtherPlayer__13CPlayerObjectP5Vec3Ffb", obj_15, dir_15, fargs=(10.0,), stack_words=(0,))

    # 16. func_80045C58
    h.write_both(obj_15 + 0, struct.pack(">I", p_7))
    h.write_both(obj_15 + 0x48, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(p_7 + 0xB3A0, struct.pack(">I", OTHER_PLAYER_BASE))
    h.compare("func_80045C58", obj_15, dir_15, fargs=(10.0,), stack_words=(0,))


def test_environment_batch_1(h):
    print("Testing Environment Batch 1 functions...")
    # 1. func_80008428
    data = b"\x01\x02\x03\x04\x05"
    p_data = 0x81691000
    h.write_both(p_data, data)
    h.compare("func_80008428", 0, p_data, len(data))

    # 2. func_80008808
    h.compare("func_80008808", mem_ranges=((0x800FC1E4, 4),))

    # 3. func_800089F4
    h.compare("func_800089F4")

    # 4. func_80008A20
    h.compare("func_80008A20")

    # 5. func_800087D4
    p_obj = 0x81691100
    h.write_both(p_obj + 8, struct.pack(">I", 0x81691200))
    h.compare("func_800087D4", p_obj)

    # 6. func_80008AB8
    h.compare("func_80008AB8")

    # 7. lbl_8006E61C
    k_obj = 0x81691300
    h.write_both(k_obj + 0xBC, struct.pack(">I", 1))
    h.compare("lbl_8006E61C", k_obj, mem_ranges=((k_obj + 0xBC, 4),))

    # 8. RemoveControlPoint__7CCameraUc
    cam_8 = 0x81691400
    h.write_both(cam_8 + 0x244, bytes([2]))
    h.write_both(cam_8 + 0x245, bytes([2]))
    h.write_both(cam_8 + 0x25, bytes([3]))
    h.compare("RemoveControlPoint__7CCameraUc", cam_8, 0, mem_ranges=((cam_8, 0x250),))

    # 9. func_8002BFE8
    h.compare("func_8002BFE8", cam_8, 0)

    # 10. func_80007500
    cell_10 = 0x81691500
    h.compare("func_80007500", cell_10)

    # 11. func_80007794
    h.write_both(cell_10, struct.pack(">I", 0xFF))
    h.compare("func_80007794", cell_10)

    # 12. func_80008A78
    h.compare("func_80008A78", p_obj, 1)

    # 13. func_80008B58
    h.write_both(p_obj + 4, struct.pack(">I", 1))
    h.compare("func_80008B58", p_obj)


    # 14. func_800089A0
    h.compare("func_800089A0", 0)
    h.compare("func_800089A0", 1)

    # 15. func_800083D0
    h.compare("func_800083D0", cell_10, 0)
    h.compare("func_800083D0", cell_10, 1)

    # 16. RemoveBoxingRingExtraControls__7CCamera
    h.write_both(cam_8 + 0x330, bytes([0, 1]))
    h.compare("RemoveBoxingRingExtraControls__7CCamera", cam_8, mem_ranges=((cam_8, 0x340),))


def test_environment_batch_2(h):
    print("Testing Environment Batch 2 functions...")
    # 1. func_80008AEC
    h.compare("func_80008AEC", 0x81693000)

    # 2. func_80008BA0
    h.compare("func_80008BA0", 0x81693100)

    # 3. AddControlPoint__7CCameraP5Vec3FT1b
    cam_3 = 0x81693200
    p1 = 0x81693280
    p2 = 0x81693290
    h.compare("AddControlPoint__7CCameraP5Vec3FT1b", cam_3, p1, p2, 1, 0, mem_ranges=((cam_3, 0x250),))

    # 4. func_800078E0
    cell_4 = 0x81693300
    h.compare("func_800078E0", cell_4, 0, 0, 0, mem_ranges=((cell_4, 4),))
    h.compare("func_800078E0", cell_4, 0, 0, 3, mem_ranges=((cell_4, 4),))
    h.compare("func_800078E0", cell_4, 0, 0, 4, mem_ranges=((cell_4, 4),))

    # 5. CutImmediately__7CCameraf
    cam_5 = 0x81693400
    h.compare("CutImmediately__7CCameraf", cam_5, fargs=(1.5,), mem_ranges=((cam_5 + 0x1FC, 4), (cam_5 + 0x24C, 4)))

    # 6. func_80007A1C
    h.compare("func_80007A1C", mem_ranges=((0x801A5B48, 208),))

    # 7. func_80007978
    arg_7 = 0x81693500
    h.compare("func_80007978", arg_7, mem_ranges=((0x80236740, 208),))

    # 8. func_80008834
    buf_8 = 0x81693600
    h.compare("func_80008834", 0, 10, buf_8, 64, mem_ranges=((0x800FC1E4, 4),))

    # 9. func_800088E0
    buf_9 = 0x81693700
    h.compare("func_800088E0", 0, 20, buf_9, 64, mem_ranges=((0x800FC1E4, 4),))

    # 10. UpdateLocalControls__7CCamera
    cam_10 = 0x81693800
    h.write_both(cam_10 + 0x1F4, struct.pack(">f", 10.0))
    h.write_both(cam_10 + 0x25, bytes([1]))
    h.write_both(cam_10, struct.pack(">I", 0x81693900))
    h.write_both(cam_10 + 4, struct.pack(">I", 0x81693910))
    h.write_both(0x81693900, struct.pack(">fff", 1.0, 20.0, 3.0))
    h.write_both(0x81693910, struct.pack(">fff", 4.0, 5.0, 6.0))
    h.compare("UpdateLocalControls__7CCamera", cam_10, mem_ranges=((cam_10 + 8, 32),))

    # 11. Reset__10CKitchenSE
    k_11 = 0x81693900
    h.write_both(0x800FC960, struct.pack(">i", 1))
    h.write_both(k_11 + 0xBC, struct.pack(">I", 1))
    h.compare("Reset__10CKitchenSE", k_11, mem_ranges=((k_11, 0x100),))

    # 12. func_800082F4
    ctx_12 = 0x81693A00
    h.write_both(0x800FC1D8, struct.pack(">I", 0))
    h.write_both(ctx_12 + 4, struct.pack(">I", 0))
    h.compare("func_800082F4", ctx_12, mem_ranges=((0x800FC1D8, 4),))

    # 13. func_8002C030
    cam_13 = 0x81693B00
    bounds_13 = 0x81693BC0
    glob_ptr = 0x81380000
    h.write_both(glob_ptr + 0x4F8, struct.pack(">I", bounds_13))
    h.write_both(bounds_13, struct.pack(">ffffff", 10.0, 20.0, 30.0, 40.0, 50.0, 60.0))
    h.compare("func_8002C030", cam_13, mem_ranges=((cam_13, 0x340),))

    # 14. func_8002BDA0
    cam_14 = 0x81693C00
    h.write_both(cam_14 + 0x254, struct.pack(">B", 3))
    h.write_both(cam_14 + 0x258, struct.pack(">f", 1.0))
    h.write_both(cam_14 + 0x264, struct.pack(">f", 2.0))
    h.compare("func_8002BDA0", cam_14, mem_ranges=((cam_14 + 0x254, 20),))

    # 15. func_80007540
    grid_15 = 0x81693D00
    h.compare("func_80007540", grid_15, mem_ranges=((grid_15, 0xB0), (0x801934F0, 8)))

    # 16. func_80008200
    ctx_16 = 0x81693E00
    h.write_both(0x800FC1D4, struct.pack(">I", 0))
    h.write_both(ctx_16 + 4, struct.pack(">I", 0))
    h.compare("func_80008200", ctx_16, mem_ranges=((0x800FC1D4, 4),))


def test_environment_batch_3(h):
    print("Testing Environment Batch 3 functions...")
    # 1. func_80009114
    h.compare("func_80009114")

    # 2. func_80009140
    h.compare("func_80009140")

    # 3. func_80009980
    h.compare("func_80009980")

    # 4. func_800099AC
    h.compare("func_800099AC", mem_ranges=((0x801948B8, 8), (0x800FC218, 4)))

    # 5. func_80009D04
    p_5 = 0x81694000
    h.write_both(p_5 + 0x2D0, struct.pack(">B", 2))
    h.compare("func_80009D04", p_5)

    # 6. func_80009B40
    p_6 = 0x81694100
    h.compare("func_80009B40", p_6)

    # 7. func_80009F44
    p_7 = 0x81694200
    h.compare("func_80009F44", p_7, mem_ranges=((p_7 + 0x10, 4),))

    # 8. func_800091F0
    p_8 = 0x81694300
    h.compare("func_800091F0", p_8, 0, mem_ranges=((p_8, 8), (0x800FC218, 4)))
    h.compare("func_800091F0", p_8, 1, mem_ranges=((p_8, 8), (0x800FC218, 4)))

    # 9. func_80009A8C
    p_9 = 0x81694400
    h.write_both(p_9 + 0x78, struct.pack(">B", 1))
    h.compare("func_80009A8C", p_9)

    # 10. func_800090C0
    h.compare("func_800090C0", 1, 0xFFFF)
    h.compare("func_800090C0", 0, 0xFFFF)
    h.compare("func_800090C0", 0, 0)

    # 11. func_8000992C
    h.compare("func_8000992C", 1, 0xFFFF)
    h.compare("func_8000992C", 0, 0xFFFF, mem_ranges=((0x801948B8, 8), (0x800FC218, 4)))
    h.compare("func_8000992C", 0, 0)

    # 12. func_80009A38
    p_12 = 0x81694500
    h.compare("func_80009A38", p_12)

    # 13. func_80009CAC
    p_13 = 0x81694600
    h.write_both(p_13 + 0x1C48, struct.pack(">B", 2))
    h.write_both(p_13 + 0x2D0, struct.pack(">B", 1))
    h.write_both(p_13 + 0x2D4 + 0x2D0, struct.pack(">B", 1))
    h.compare("func_80009CAC", p_13)

    # 14. func_80009C50
    p_14 = 0x81694700
    h.write_both(p_14, struct.pack(">B", 2))
    h.compare("func_80009C50", p_14)

    # 15. func_800099D8
    p_15 = 0x81694800
    h.compare("func_800099D8", p_15)

    # 16. func_80009BF0
    p_16 = 0x81694900
    h.compare("func_80009BF0", p_16)


def test_environment_batch_4(h):
    print("Testing Environment Batch 4 functions...")
    glob = 0x81380000

    # 1. func_8002AB4C
    cam_1 = 0x81701000
    h.write_both(cam_1, bytes(0x320))
    h.compare("func_8002AB4C", cam_1, mem_ranges=((cam_1 + 0x1E0, 0x70),))

    # 2. APP_RenderGameEnvironment__Fv
    env_ptr = 0x81701400
    h.write_both(glob + 0x2D87C, struct.pack(">I", env_ptr))
    h.compare("APP_RenderGameEnvironment__Fv")

    # 3. func_80009FAC
    p_3 = 0x81701500
    dst_3 = 0x81701600
    h.write_both(p_3, bytes(0x20))
    h.write_both(dst_3, bytes(0x40))
    h.write_both(p_3 + 8, struct.pack(">I", 10))
    h.compare("func_80009FAC", p_3, dst_3, mem_ranges=((dst_3, 32),))

    # 4. func_80009ADC
    p_4 = 0x81701700
    h.write_both(p_4, bytes(0x800))
    h.write_both(p_4 + 0x7CC, struct.pack(">B", 2))
    h.compare("func_80009ADC", p_4)

    # 5. func_80009B7C
    p_5 = 0x81702000
    h.write_both(p_5, bytes(0x200))
    h.write_both(p_5, struct.pack(">BB", 2, 2))
    h.compare("func_80009B7C", p_5)

    # 6. func_8000974C
    p_6 = 0x81702300
    cam_ptr = 0x81702400
    h.write_both(p_6, bytes(0x40))
    h.write_both(cam_ptr, bytes(0x320))
    h.write_both(glob + 0x2D878, struct.pack(">I", cam_ptr))
    h.compare("func_8000974C", p_6, mem_ranges=((0x80194848, 0x80),))

    # 7. func_80009684
    arg_7 = 0x81702800
    h.write_both(arg_7, bytes(0x40))
    h.write_both(0x80188760, struct.pack(">I", 0x816A0000))
    h.write_both(0x816A0000, b"\x00" * 0x100)
    h.compare("func_80009684", arg_7)

    # 8. func_8002B654
    cam_8 = 0x81703000
    h.write_both(cam_8, bytes(0x320))
    h.write_both(cam_8 + 0x25, bytes([2]))
    h.write_both(cam_8 + 8, struct.pack(">fff", 10.0, 20.0, 30.0))
    h.write_both(cam_8 + 0x14, struct.pack(">fff", 40.0, 50.0, 60.0))
    h.write_both(cam_8 + 0x2F8, struct.pack(">fff", 0.0, 0.0, 0.0))
    h.compare("func_8002B654", cam_8, mem_ranges=((cam_8, 0x320),))

    # 9. SwitchOff__10CKitchenSE
    k_9 = 0x81704000
    h.write_both(k_9, bytes(0x100))
    h.write_both(k_9 + 0xBC, struct.pack(">I", 1))
    h.write_both(k_9 + 0xDC, struct.pack(">B", 0xC7))
    h.write_both(glob + 0x2D874, bytes([0]))
    h.compare("SwitchOff__10CKitchenSE", k_9, mem_ranges=((k_9, 0xE0),))

    # 10. func_8002A6A8
    cam_10 = 0x81705000
    v1_10 = 0x81705400
    v2_10 = 0x81705420
    h.write_both(cam_10, bytes(0x200))
    h.write_both(v1_10, struct.pack(">fff", 0.0, 0.0, 0.0))
    h.write_both(v2_10, struct.pack(">fff", 0.0, 0.0, 0.0))
    h.write_both(cam_10 + 0x1E0, struct.pack(">I", v1_10))
    h.write_both(cam_10 + 0x1E4, struct.pack(">I", v2_10))
    p518 = 0x81705500
    h.write_both(p518, bytes(0x600))
    h.write_both(glob + 0x518, struct.pack(">I", p518))
    h.write_both(p518 + 0x5BD, bytes([4]))
    h.compare("func_8002A6A8", cam_10)

    # 11. func_80009800
    p_11 = 0x81706000
    h.write_both(p_11, bytes(0x40))
    h.compare("func_80009800", p_11, mem_ranges=((0x80194848, 0x80),))

    # 12. func_80007D10
    ctx_12 = 0x81707000
    buf_12 = 0x81707400
    h.write_both(ctx_12, bytes(0x200))
    h.write_both(buf_12, bytes(0x200))
    h.write_both(0x800FC1CC, struct.pack(">I", 0))
    h.write_both(ctx_12 + 4, struct.pack(">I", 0))
    h.compare("func_80007D10", ctx_12, buf_12, 0x200, mem_ranges=((0x800FC1CC, 4), (0x80193468, 4)))

    # 13. CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21
    out_13 = 0x81708000
    eye_13 = 0x81708100
    tgt_13 = 0x81708120
    up_13 = 0x81708140
    h.write_both(out_13, bytes(0x40))
    h.write_both(eye_13, struct.pack(">fff", 0.0, 10.0, 50.0))
    h.write_both(tgt_13, struct.pack(">fff", 0.0, 0.0, 0.0))
    h.write_both(up_13, struct.pack(">fff", 0.0, 1.0, 0.0))
    h.compare("CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21", out_13, eye_13, tgt_13, up_13, mem_ranges=((out_13, 64),))

    # 14. Initialise__7CCamera
    cam_14 = 0x81709000
    h.write_both(cam_14, bytes(0x340))
    h.write_both(glob + 0x4F8, struct.pack(">I", 0x81709400))
    h.compare("Initialise__7CCamera", cam_14, mem_ranges=((cam_14, 0x340),))

    # 15. ObjectInRange__12CEnvironmentP5Vec3Ff
    env_15 = 0x81710000
    pos_15 = 0x81710010
    h.write_both(env_15, bytes(0x100))
    h.write_both(pos_15, bytes(0x20))
    h.compare("ObjectInRange__12CEnvironmentP5Vec3Ff", env_15, pos_15, fargs=(50.0,))

    # 16. ProcessPropGenerators__12CEnvironment
    env_16 = 0x81720000
    h.write_both(env_16, bytes(0x2200))
    h.write_both(env_16 + 0x1FF0, struct.pack(">I", 0))
    h.compare("ProcessPropGenerators__12CEnvironment", env_16)
    h.write_both(env_16 + 0x1FF0, struct.pack(">I", 1))
    h.write_both(env_16 + 0x2000, struct.pack(">B", 4))
    h.compare("ProcessPropGenerators__12CEnvironment", env_16, mem_ranges=((env_16 + 0x1B00, 0x100),))


def test_environment_batch_5(h):
    print("Testing Environment Batch 5 functions...")
    glob = 0x81380000
    span = PLAYER_FUNCTION_SPANS["func_80007634"]
    h.original.cpu.mem_write(span["address"], h.original.dol.read(span["address"], span["size"]))
    h.original.cpu.ctl_flush_tb()

    # Batch 5 helper stubs (safe write_both for environment tests)
    for stub in (0x800B5598, 0x8000AF9C, 0x8000AFA4, 0x8000AFAC, 0x8000B91C, 0x8002D1F4, 0x8002D2AC, 0x8007B9D4, 0x8007B9F8, 0x800BFC80, 0x800BFCC8, 0x8007CACC, 0x8007BCE4, 0x80046B74, 0x80046C2C, 0x80006450, 0x800B8B68, 0x80009D7C, 0x800155BC, 0x800036E8, 0x8002B37C):
        h.write_both(stub, bytes.fromhex("4e800020"))
    for stub_zero in (0x8000655C, 0x8000650C, 0x8000FFD4, 0x800954B4, 0x800B1B00, 0x800B1EC4, 0x80030768):
        h.write_both(stub_zero, bytes.fromhex("386000004e800020"))
    h.write_both(0x800B6CC8, bytes.fromhex("386000014e800020"))

    # 1. StartShake__7CCamerafUsUc (0x8002AB00)
    cam_1 = 0x81730000
    h.write_both(cam_1, bytes(0x300))
    h.compare("StartShake__7CCamerafUsUc", cam_1, 100, 3, fargs=(5.0,), mem_ranges=((cam_1 + 0x220, 0x30),))

    # 2. func_8000D248 (0x8000D248)
    cam_2 = 0x81731000
    h.write_both(cam_2, bytes(0x300))
    h.write_both(glob + 0x2D878, struct.pack(">I", cam_2))
    p2d890 = 0x81732000
    h.write_both(p2d890, bytes(0x100))
    h.write_both(glob + 0x2D890, struct.pack(">I", p2d890))
    p518 = 0x81733000
    h.write_both(p518, bytes(0x600))
    h.write_both(glob + 0x518, struct.pack(">I", p518))
    arg_2 = 0x81734000
    h.write_both(arg_2, bytes(0x100))
    h.compare("func_8000D248", arg_2, mem_ranges=((p2d890 + 0x10, 0x10), (glob + 0x518, 4)))

    # 3. func_8000D814 (0x8000D814)
    h.write_both(glob + 0x2D8AC, struct.pack(">I", 0))
    h.write_both(glob + 0x2D874, bytes([2]))
    player0 = glob + 0x520
    h.write_both(player0 + 0xB3EC, bytes([0]))
    h.write_both(player0 + 0xB384, bytes([0]))
    h.compare("func_8000D814", arg_2)
    h.write_both(glob + 0x2D8AC, struct.pack(">I", 1))
    h.compare("func_8000D814", arg_2)
    h.write_both(glob + 0x2D8AC, struct.pack(">I", 0))

    # 4. func_8000D748 (0x8000D748)
    h.compare("func_8000D748")

    # 5. func_80070A6C and func_80070AB0
    h.compare("func_80070A6C")
    m_5 = 0x81735000
    h.write_both(m_5, bytes(0x1000))
    h.write_both(m_5 + 0x160, bytes([1]))
    h.write_both(m_5 + 0x161, bytes([2]))
    h.write_both(m_5 + 0x164, struct.pack(">I", 1))
    h.compare("func_80070AB0", m_5, mem_ranges=((m_5 + 0x150, 0x30), (m_5 + 0xF50, 0x10), (m_5 + 0x10, 8)))

    # 6. func_800700AC, func_800700E4, func_800701B8, func_800701BC
    l_6 = 0x81736000
    h.write_both(l_6, bytes(0x100))
    h.write_both(l_6 + 0x20, struct.pack(">I", 4))
    h.compare("func_800700AC", l_6, mem_ranges=((l_6 + 0x54, 0x20),))
    h.compare("func_800700E4", l_6)
    h.compare("func_800701B8", l_6)
    h.compare("func_800701BC", l_6)

    # 7. func_80007634 (0x80007634)
    f_7 = 0x81737000
    h.write_both(f_7, bytes(0x100))
    h.write_both(f_7, struct.pack(">I", 0))
    h.write_both(f_7 + 0x2C, struct.pack(">I", 0))
    h.compare("func_80007634", f_7, mem_ranges=((f_7, 0x40),))
    h.write_both(f_7, struct.pack(">I", 0xFF))
    h.compare("func_80007634", f_7, mem_ranges=((f_7, 0x40),))
    # Read/dispatch paths use controlled dependencies but execute the complete
    # original and candidate target bodies. The service stub returns flag + 5,
    # so the two stream modes must remain distinguishable in the result.
    h.write_both(0x80007E74, bytes.fromhex("386300054e800020"))
    for state in (1, 3, 4, 5, 6, 2):
        h.write_both(f_7, bytes(0x100))
        h.write_both(f_7, struct.pack(">I", state))
        h.write_both(0x800FC1CC, struct.pack(">I", 2))
        h.write_both(0x800FC1D4, struct.pack(">I", 0))
        h.write_both(0x800FC1D8, struct.pack(">I", 2))
        h.compare("func_80007634", f_7,
                  mem_ranges=((f_7, 0x60), (0x800FC1CC, 0x20)))

    # 8. CalcThrowVelocity__12CEnvironmentP5Vec3FUc (0x80031798)
    out_8 = 0x81738000
    env_8 = 0x81738100
    dir_8 = 0x81738200
    h.write_both(out_8, bytes(0x20))
    h.write_both(dir_8, struct.pack(">fff", 10.0, 5.0, 20.0))
    h.write_both(0x801A5C20, struct.pack(">f", -9.8))
    h.compare("CalcThrowVelocity__12CEnvironmentP5Vec3FUc", out_8, env_8, dir_8, 0, mem_ranges=((out_8, 0x10),))
    h.compare("CalcThrowVelocity__12CEnvironmentP5Vec3FUc", out_8, env_8, dir_8, 1, mem_ranges=((out_8, 0x10),))
    h.compare("CalcThrowVelocity__12CEnvironmentP5Vec3FUc", out_8, env_8, dir_8, 2, mem_ranges=((out_8, 0x10),))

    # 9. func_800706C4 (0x800706C4)
    m_9 = 0x81739000
    h.write_both(m_9, bytes(0x200))
    h.compare("func_800706C4", m_9, 0, mem_ranges=((m_9 + 0x180, 0x20),))
    h.compare("func_800706C4", m_9, 1, mem_ranges=((m_9 + 0x180, 0x20),))

    # 10. func_8002D35C (0x8002D35C)
    env_10 = 0x8173A000
    p4ec = 0x8173B000
    h.write_both(env_10, bytes(0x2200))
    h.write_both(p4ec, bytes(0x300))
    h.write_both(p4ec, bytes([2, 2]))
    h.write_both(glob + 0x4EC, struct.pack(">I", p4ec))
    h.compare("func_8002D35C", env_10, mem_ranges=((env_10 + 0x1B30, 0x200), (env_10 + 0x2000, 0x20)))

    # 11. func_80009478 (0x80009478)
    p_11 = 0x8173C000
    h.write_both(p_11, bytes(0x100))
    h.compare("func_80009478", p_11, 0)
    h.compare("func_80009478", p_11, 5)

    # 12. func_8007087C (0x8007087C)
    m_12 = 0x8173D000
    h.write_both(m_12, bytes(0x1200))
    h.compare("func_8007087C", m_12, mem_ranges=((m_12 + 0x190, 0x100), (m_12 + 0x10, 0x40)))

    # 13. ResetTextures__10CKitchenSEb (0x8006E650)
    k_13 = 0x8173F000
    h.write_both(k_13, bytes(0x200))
    h.compare("ResetTextures__10CKitchenSEb", k_13, 0, mem_ranges=((k_13 + 0xD0, 0x10),))
    h.compare("ResetTextures__10CKitchenSEb", k_13, 1, mem_ranges=((k_13 + 0xD0, 0x10),))

    # 14. ThrowObject__12CEnvironmentUcUcUcP5Vec3FT4Uc (0x80031C28)
    env_14 = 0x81740000
    dir_14 = 0x81745000
    pos_14 = 0x81745010
    h.write_both(env_14, bytes(0x5000))
    h.write_both(dir_14, struct.pack(">fff", 1.0, 0.0, 0.0))
    h.write_both(pos_14, struct.pack(">fff", 0.0, 10.0, 0.0))
    obj_ptr = env_14 + 0x22AC
    h.write_both(obj_ptr + 0x1BA4, bytes([5]))
    info_14 = 0x81745100
    h.write_both(info_14, bytes(0x100))
    h.write_both(info_14 + 0x7F, bytes([10]))
    h.write_both(obj_ptr + 0x1B94, struct.pack(">I", info_14))
    h.compare("ThrowObject__12CEnvironmentUcUcUcP5Vec3FT4Uc", env_14, 1, 2, 0, dir_14, pos_14, 0, mem_ranges=((obj_ptr + 0x1B60, 0x50),))

    # 15. LoadAndInitialiseData__9CMarketSE
    m_15 = 0x81746000
    h.write_both(m_15, bytes(0x1000))
    p4f8 = 0x81747000
    h.write_both(p4f8, struct.pack(">ffffff", 10.0, 20.0, 30.0, 40.0, 50.0, 60.0))
    h.write_both(glob + 0x4F8, struct.pack(">I", p4f8))
    h.compare("LoadAndInitialiseData__9CMarketSE", m_15, mem_ranges=((m_15 + 0x160, 0x40),))
    h.compare("func_8007051C", m_15, mem_ranges=((m_15 + 0x140, 0x50), (m_15 + 0x180, 0x10)))
    h.compare("func_80070670", m_15)

    # 16. func_80009234 (0x80009234): quick-exit DVD status paths.
    p_16 = 0x81748000
    h.write_both(p_16, bytes(0x100))
    span = PLAYER_FUNCTION_SPANS["func_80009234"]
    h.original.cpu.mem_write(span["address"], h.dol.read(span["address"], span["size"]))
    h.original.cpu.ctl_flush_tb()
    original_wait_helper = h.dol.read(0x80008BA0, 128)
    h.write_both(0x80008BA0, bytes.fromhex("4e800020"))
    h.write_both(0x800FC1F0, struct.pack(">I", 0x81748100))
    original_drive_service = h.dol.read(0x800954B4, 128)
    for status, previous_status in ((0, 0x3E8), (1, 0x3E8), (2, 0x3E8),
                                    (3, 0x3E8), (7, 0x3E8), (8, 0x3E8)):
        # Stub the external DVD status routine, leaving the tested function
        # body pristine in the original machine and intact in the candidate.
        service_stub = struct.pack(">II", 0x38600000 | (status & 0xFFFF), 0x4E800020)
        h.write_both(0x800954B4, service_stub)
        h.original.cpu.ctl_flush_tb()
        h.candidate.cpu.ctl_flush_tb()
        h.write_both(0x800FC220, struct.pack(">i", previous_status))
        h.write_both(0x800FC21C, struct.pack(">i", -99))
        h.compare("func_80009234", p_16, mem_ranges=((0x800FC21C, 8),))
    h.write_both(0x800954B4, original_drive_service)
    h.write_both(0x80008BA0, original_wait_helper)
    h.write_both(0x800FC1F0, bytes(4))
    h.write_both(0x80009234, bytes.fromhex("4e800020"))
    h.original.cpu.ctl_flush_tb()
    h.candidate.cpu.ctl_flush_tb()


def test_environment_batch_6(h):
    print("Testing Environment Batch 6 functions...")
    glob = 0x81380000

    # Batch 6 stubs
    for stub in (0x800B8B68, 0x8007B9F8, 0x8002D64C, 0x8002B37C, 0x80030E64, 0x8002E338):
        h.write_both(stub, bytes.fromhex("4e800020"))

    # 1. func_8006E170 (0x8006E170)
    k_1 = 0x81750000
    h.write_both(k_1, bytes(0x100))
    h.write_both(k_1 + 0x20, struct.pack(">I", 0x81750500))
    h.compare("func_8006E170", k_1)

    # 2. func_8006E61C (0x8006E61C)
    k_2 = 0x81751000
    h.write_both(k_2, bytes(0x100))
    audio_ptr = 0x81751500
    h.write_both(audio_ptr, bytes(0x100))
    h.write_both(glob + 0x2D894, struct.pack(">I", audio_ptr))
    h.compare("func_8006E61C", k_2)

    # 3. func_8002C174 (0x8002C174)
    pos_3 = 0x81752000
    h.write_both(0x801A5C20, struct.pack(">f", 2.0))
    h.write_both(pos_3, struct.pack(">fff", 1.0, 10.0, 3.0))
    h.compare("func_8002C174", 0, pos_3, mem_ranges=((pos_3, 12),))
    h.write_both(pos_3, struct.pack(">fff", 1.0, -100.0, 3.0))
    h.compare("func_8002C174", 0, pos_3, mem_ranges=((pos_3, 12),))

    # 4. func_8006FA64 (0x8006FA64)
    r3_4 = 0x81753000
    flag_4 = 0x81753100
    h.write_both(r3_4, bytes([0]*16))
    h.write_both(flag_4, bytes([0]))
    h.write_both(r3_4 + 8, bytes([1]))
    h.compare("func_8006FA64", r3_4, 0, flag_4, mem_ranges=((flag_4, 1),))
    h.write_both(flag_4, bytes([0]))
    h.write_both(r3_4 + 8, bytes([5]))
    h.compare("func_8006FA64", r3_4, 0, flag_4, mem_ranges=((flag_4, 1),))

    # 5. func_80031690 (0x80031690)
    env_5 = 0x81754000
    h.write_both(env_5, bytes(0x5000))
    h.compare("func_80031690", env_5, 3, 0, mem_ranges=((env_5 + 0x22AC + 0x1BA4, 4),))
    h.compare("func_80031690", env_5, 7, 1, mem_ranges=((env_5 + 0x22AC + 0x1BB0 + 0x1BA4, 4),))

    # 6. func_800316AC (0x800316AC)
    dir_6 = 0x81759000
    h.write_both(dir_6, struct.pack(">fff", 2.0, 3.0, 4.0))
    prop0 = env_5 + 0x22AC
    h.write_both(prop0 + 0x1BA7, bytes([0]))
    h.compare("func_800316AC", env_5, 9, 0, dir_6, mem_ranges=((prop0 + 0x1B60, 0x50),))
    h.write_both(prop0 + 0x1BA7, bytes([1]))
    h.compare("func_800316AC", env_5, 9, 0, dir_6, mem_ranges=((prop0 + 0x1B60, 0x50),))

    # 7. func_80031708 (0x80031708)
    mtx_7 = 0x81759100
    h.write_both(mtx_7, struct.pack(">16f", *[float(i) for i in range(16)]))
    h.compare("func_80031708", env_5, 0, mtx_7, mem_ranges=((prop0 + 0xFD0, 0x50), (prop0 + 0x1B6C, 16)))

    # 8. stub_80031790 (0x80031790)
    h.compare("stub_80031790")

    # 9. func_80031ECC (0x80031ECC)
    env_9 = 0x81760000
    h.write_both(env_9, bytes(0x60000))
    for i in range(5):
        p = env_9 + 0x22AC + i * 0x1BB0
        h.write_both(p + 0x1BA7, bytes([2]))
        h.write_both(p + 0x1BA4, bytes([1]))
    h.compare("func_80031ECC", env_9, 2)
    h.compare("func_80031ECC", env_9, 5)

    # 10. func_80030E00 (0x80030E00)
    cam_ptr = 0x817C1000
    h.write_both(cam_ptr, bytes(0x100))
    h.write_both(glob + 0x2D878, struct.pack(">I", cam_ptr))
    env_10 = 0x817C2000
    h.write_both(env_10, bytes(0x4000))
    h.write_both(env_10 + 0x3E5A, bytes([5]))
    h.compare("func_80030E00", env_10, 0, mem_ranges=((env_10 + 0x3E50, 0x10),))

    # 11. stub_8006FA88 (0x8006FA88)
    h.compare("stub_8006FA88")

    # 12. func_80031560 (0x80031560)
    env_12 = 0x817C3000
    h.write_both(env_12, bytes(0x5000))
    p12 = env_12 + 0x22AC
    sub_12 = 0x817C4000
    h.write_both(sub_12, bytes(0x100))
    h.write_both(p12 + 0x1B94, struct.pack(">I", sub_12))
    h.write_both(p12 + 0x1BA4, bytes([0]))
    h.write_both(p12 + 0x1BAE, bytes([0xC7]))
    h.compare("func_80031560", env_12, 1, 0, mem_ranges=((p12 + 0x1BA0, 0x10),))

    # 13. func_8002C1A0 (0x8002C1A0)
    env_13 = 0x817C7000
    h.write_both(env_13, bytes(0x60000))
    r11_ptr = 0x81830000
    h.write_both(r11_ptr, struct.pack(">II", 0x12345678, 0x9ABCDEF0))
    h.write_both(env_13 + 0x2224, struct.pack(">I", r11_ptr))
    p13_0 = env_13 + 0x22AC
    sub_13 = 0x81831000
    h.write_both(sub_13, bytes(0x100))
    h.write_both(sub_13 + 0x7E, bytes([1]))
    h.write_both(p13_0 + 0x1BA4, bytes([3]))
    h.write_both(p13_0 + 0x1B94, struct.pack(">I", sub_13))
    h.write_both(p13_0 + 0x1B9C, struct.pack(">I", 0xCAFEBABE))
    h.compare("func_8002C1A0", env_13, mem_ranges=((env_13 + 0x2228, 0x20),))

    # 14. func_8002C234 (0x8002C234)
    bbox_14 = 0x81832000
    match_14 = 0x81833000
    h.write_both(match_14, bytes(0x600))
    h.write_both(glob + 0x518, struct.pack(">I", match_14))
    h.write_both(match_14 + 0x5BD, bytes([2])) # stage == 2
    h.write_both(bbox_14, struct.pack(">6f", 0.0, 1.0, 10.0, 20.0, 100.0, 0.0))
    h.compare("func_8002C234", 0, bbox_14)
    h.write_both(match_14 + 0x5BD, bytes([1])) # stage != 2
    h.compare("func_8002C234", 0, bbox_14)

    # 15. func_80031F18 (0x80031F18)
    prop_15 = 0x81834000
    sub_15 = 0x81835000
    h.write_both(prop_15, bytes(0x2000))
    h.write_both(sub_15, bytes(0x100))
    h.write_both(prop_15 + 0x1B94, struct.pack(">I", sub_15))
    h.write_both(match_14 + 0x5BD, bytes([3]))
    h.write_both(sub_15 + 0x85, bytes([1]))
    h.compare("func_80031F18", 0, prop_15)
    h.write_both(match_14 + 0x5BD, bytes([9]))
    h.write_both(sub_15 + 0x85, bytes([3]))
    h.compare("func_80031F18", 0, prop_15)
    h.write_both(match_14 + 0x5BD, bytes([7]))
    h.write_both(sub_15 + 0x85, bytes([6]))
    h.compare("func_80031F18", 0, prop_15)
    h.write_both(match_14 + 0x5BD, bytes([0xC]))
    h.write_both(sub_15 + 0x85, bytes([2]))
    h.compare("func_80031F18", 0, prop_15)
    h.write_both(sub_15 + 0x85, bytes([0]))
    h.compare("func_80031F18", 0, prop_15)

    # 16. func_80031B60 (0x80031B60)
    env_16 = 0x81836000
    dir_16 = 0x8183B000
    h.write_both(env_16, bytes(0x5000))
    h.write_both(dir_16, struct.pack(">fff", 1.0, 2.0, 3.0))
    p16 = env_16 + 0x22AC
    sub_16 = 0x8183C000
    h.write_both(sub_16, bytes(0x100))
    h.write_both(sub_16 + 0x7F, bytes([2]))
    h.write_both(p16 + 0x1B94, struct.pack(">I", sub_16))
    h.write_both(p16 + 0x1BA6, bytes([0]))
    # Test call 1: prop[0x1BA6] goes from 0 -> 1 (< sub[0x7F]=2), returns 0
    h.compare("func_80031B60", env_16, 0, 0, dir_16, mem_ranges=((p16 + 0x1BA6, 2),))
    # Test call 2: prop[0x1BA6] goes from 1 -> 2 (== sub[0x7F]=2), returns 1
    h.compare("func_80031B60", env_16, 0, 0, dir_16, mem_ranges=((p16 + 0x1BA6, 2),))


def test_environment_batch_7(h):
    print("Testing Environment Batch 7 functions...")
    glob = 0x81380000

    # Batch 7 stubs
    for stub in (0x8007B9F8, 0x800B1B00, 0x8000C440, 0x8004DFCC, 0x8007B9D4, 0x8007B7F4,
                 0x8007C274, 0x8007C2F0, 0x80030E64, 0x8000C314, 0x8002B37C, 0x8002AB4C,
                 0x80043814, 0x8002AB00, 0x80046768, 0x8003BEC4):
        h.write_both(stub, bytes.fromhex("4e800020"))
    h.write_both(0x800B1EC4, bytes.fromhex("386000004e800020")) # li r3, 0; blr
    h.write_both(0x800B6CC8, bytes.fromhex("386000014e800020")) # li r3, 1; blr
    # SetRotation stub: sets 3x3 matrix row 1 (0x34..0x3C) to 1.0f, 2.0f, 3.0f
    # lis r9, 0x3f80; stw r9, 0xc(r3); lis r9, 0x4000; stw r9, 0x10(r3); lis r9, 0x4040; stw r9, 0x14(r3); blr
    set_rot_code = bytes.fromhex("3d203f809123000c3d204000912300103d204040912300144e800020")
    h.write_both(0x800045B8, set_rot_code)

    # 1. func_800795E8 (0x800795E8)
    self_1 = 0x81840000
    out_1 = 0x81840100
    h.write_both(self_1, bytes(0xD00))
    h.write_both(out_1, bytes(0x20))
    h.write_both(self_1 + 0xC4, bytes([0])) # != 2 -> returns 0
    h.compare("func_800795E8", self_1, out_1)
    h.write_both(self_1 + 0xC4, bytes([2])) # == 2 -> returns 1
    h.write_both(self_1 + 0xC08, struct.pack(">fff", 10.0, 20.0, 30.0))
    h.compare("func_800795E8", self_1, out_1, mem_ranges=((out_1, 0x14),))

    # 2. func_8006C540 (0x8006C540)
    base_2 = 0x801A5E18
    h.write_both(base_2 + 0x2C4E, bytes([2, 2])) # b1=2, b2=2
    h.compare("func_8006C540", 0, 3, mem_ranges=((base_2 + 0xB98, 0x10), (base_2 + 0x2C40, 0x18)))

    # 3. func_800779E0 (0x800779E0)
    self_3 = 0x81841000
    h.write_both(self_3, bytes(0x100))
    audio_ptr = 0x81841500
    h.write_both(audio_ptr, bytes(0x100))
    h.write_both(glob + 0x2D894, struct.pack(">I", audio_ptr))
    h.compare("func_800779E0", self_3)

    # 4. func_80068E7C (0x80068E7C)
    self_4 = 0x81842000
    h.write_both(self_4, bytes(0x4000))
    h.write_both(self_4 + 0x3F21, bytes([0]))
    obj_4 = 0x81842800
    h.write_both(obj_4, bytes(0x200))
    h.write_both(glob + 0x1E8, struct.pack(">I", obj_4))
    h.compare("func_80068E7C", self_4)

    # 5. LoadAndInitialiseData__10CHauntedSE (0x8006CBC4)
    self_5 = 0x81843000
    h.write_both(self_5, bytes(0x100))
    h.compare("LoadAndInitialiseData__10CHauntedSE", self_5, mem_ranges=((self_5 + 0xD0, 8),))

    # 6. func_8006CC64 (0x8006CC64)
    self_6 = 0x81844000
    h.write_both(self_6, bytes(0x100))
    names_array = 0x801832E8
    h.write_both(names_array, struct.pack(">7I", 0x800F600C, 0x800F6014, 0x800F601C, 0x800F6024, 0x800F602C, 0x800F600C, 0x800F6014))
    h.compare("func_8006CC64", self_6, mem_ranges=((self_6 + 0x30, 0x80),))

    # 7. func_80076950 (0x80076950)
    self_7 = 0x81845000
    h.write_both(self_7, bytes(0x1500))
    h.write_both(glob + 0x2D888, struct.pack(">I", 0x81845800))
    h.write_both(self_7 + 0xC58, struct.pack(">I", 1))
    h.write_both(self_7 + 0xC7C, struct.pack(">H", 0x1234))
    h.compare("func_80076950", self_7, mem_ranges=((self_7 + 0xC58, 0x10),))

    # 8. func_80076880 (0x80076880)
    self_8 = 0x81847000
    h.write_both(self_8, bytes(0x2000))
    h.write_both(0x8010C960, struct.pack(">I", 30))
    h.write_both(self_8 + 0xC58, struct.pack(">I", 1))
    h.write_both(self_8 + 0xC5C, struct.pack(">I", 0))
    h.write_both(self_8 + 0xC60, bytes([5]))
    h.compare("func_80076880", self_8, mem_ranges=((self_8 + 0xC58, 0x10),))

    # 9. func_80074E1C (0x80074E1C)
    box_9 = 0x81849000
    pt_9 = 0x81849100
    h.write_both(box_9, struct.pack(">9f", 0.0, 0.0, 0.0, 10.0, 0.0, 10.0, 0.0, 0.0, 0.0))
    h.write_both(pt_9, struct.pack(">fff", 5.0, 0.0, 5.0))
    h.compare("func_80074E1C", 0, box_9, pt_9)
    h.write_both(pt_9, struct.pack(">fff", 15.0, 0.0, 5.0))
    h.compare("func_80074E1C", 0, box_9, pt_9)

    # 10. func_8006AF90 (0x8006AF90)
    h.original.cpu.mem_write(0x8006AF90, h.original.dol.read(0x8006AF90, 4))
    h.original.cpu.ctl_flush_tb()
    self_10 = 0x8184A000
    h.write_both(self_10, bytes(0x2000))
    h.write_both(0x800FC963, bytes([60]))
    h.write_both(glob + 0xB820, struct.pack(">fff", 1.0, 2.0, 3.0))
    h.compare("func_8006AF90", self_10, 0, mem_ranges=((self_10 + 0xC10, 0x200),))
    h.original.cpu.mem_write(0x8006AF90, bytes.fromhex("4e800020"))
    h.original.cpu.ctl_flush_tb()

    # 11. func_8007672C (0x8007672C)
    self_11 = 0x8184D000
    v1_11 = 0x8184E000
    v2_11 = 0x8184E100
    h.write_both(self_11, bytes(0x2000))
    h.write_both(v1_11, struct.pack(">fff", 1.0, 2.0, 3.0))
    h.write_both(v2_11, struct.pack(">fff", 4.0, 5.0, 6.0))
    h.write_both(self_11 + 0x1E7C, bytes([0]))
    h.write_both(self_11 + 0x1E80, struct.pack(">I", 0))
    # This spawn starts level sound 7. Use a valid CAudio object with the
    # no-bank sentinel so StartLevelSound deterministically clears its handle.
    audio_11 = 0x815FC000
    h.write_both(glob + 0x2D894, struct.pack(">I", audio_11))
    h.write_both(audio_11 + 0x1F, bytes([0xC7]))
    h.compare("func_8007672C", self_11, v1_11, v2_11, mem_ranges=((self_11 + 0xC50, 0x50), (self_11 + 0x1E7C, 8)))

    # 12. func_80068CF4 (0x80068CF4)
    self_12 = 0x81850000
    env_12 = 0x81851000
    h.write_both(self_12, bytes(0x5000))
    h.write_both(env_12, bytes(0x5000))
    h.write_both(glob + 0x2D87C, struct.pack(">I", env_12))
    h.write_both(self_12 + 0x4668, bytes([0]))
    h.compare("func_80068CF4", self_12)
    h.write_both(self_12 + 0x4668, bytes([2]))
    h.write_both(self_12 + 0x3F28, struct.pack(">I", 0x10))
    h.compare("func_80068CF4", self_12)

    # 13. LoadAndInitialiseData__11CWildWestSE (0x800775B4)
    self_13 = 0x81857000
    h.write_both(self_13, bytes(0x1000))
    h.write_both(glob + 0x1E0, struct.pack(">I", 0x81857500))
    h.compare("LoadAndInitialiseData__11CWildWestSE", self_13, mem_ranges=((self_13 + 0x40, 0x14), (self_13 + 0xC50, 0x80)))

    # 14. func_80077D08 (0x80077D08)
    self_14 = 0x81859000
    h.write_both(self_14, bytes(0x200))
    h.write_both(self_14 + 0xA0, bytes([0xC7, 0xC7]))
    h.write_both(self_14 + 0xA4, struct.pack(">I", 0))
    h.write_both(glob + 0x2D874, bytes([0]))
    h.write_both(glob + 0x2D878, struct.pack(">I", 0x81859500))
    h.compare("func_80077D08", self_14, mem_ranges=((self_14 + 0xA0, 0x30),))

    # 15. func_800773C8 (0x800773C8)
    out_15 = 0x8185A000
    axis_15 = 0x8185A100
    h.write_both(out_15, bytes(0x20))
    h.write_both(axis_15, struct.pack(">fff", 0.0, 1.0, 0.0))
    h.compare("func_800773C8", out_15, 0, axis_15, fargs=(2.0,), mem_ranges=((out_15, 12),))

    # 16. SCRAP_CarCubeDestroyed__FP5Vec3F (0x8007283C)
    pos_16 = 0x8185B000
    h.write_both(pos_16, struct.pack(">fff", 10.0, 20.0, 30.0))
    h.write_both(glob + 0x2D888, struct.pack(">I", 0x8185B500))
    h.write_both(glob + 0x2D878, struct.pack(">I", 0x8185B600))
    h.write_both(glob + 0x2D894, struct.pack(">I", 0x8185B700))
    h.write_both(0x8185B700 + 0x1F, bytes([0xC7]))
    h.write_both(glob + 0x2D874, bytes([0]))
    h.compare("SCRAP_CarCubeDestroyed__FP5Vec3F", pos_16)


def test_batch_34(h: PlayerHarness):
    print("Testing Batch 34 (OSD Combat HUD & Attack Controllers)...")

    # Reset player active flags from Batch 33 and setup view matrix
    h.write_both(PLAYER_BASE + 0xB388, struct.pack(">I", 0))
    h.write_both(OTHER_PLAYER_BASE + 0xB388, struct.pack(">I", 0))
    mtx_ident = 0x815A6000
    h.write_both(mtx_ident, bytes(64))
    h.write_both(mtx_ident + 0, struct.pack(">f", 1.0))
    h.write_both(mtx_ident + 20, struct.pack(">f", 1.0))
    h.write_both(mtx_ident + 40, struct.pack(">f", 1.0))
    h.write_both(GLOB_BASE + 0x270, struct.pack(">I", mtx_ident))

    # Stub func_8000BC6C (font width measurement) to return float in f1
    h.write_both(0x8000BC6C, bytes.fromhex("3c0041209001fffcc021fffc4e800020"))

    # 1. ResetPowerup__12CPlayerStats (0x80047E10)
    stats_1 = 0x816A0000
    h.write_both(stats_1, bytes(0x100))
    h.write_both(stats_1 + 0x14, bytes([5]))
    h.write_both(stats_1 + 0x10, struct.pack(">f", 10.0))
    h.write_both(stats_1 + 0x0C, struct.pack(">f", 20.0))
    h.compare("ResetPowerup__12CPlayerStats", stats_1, mem_ranges=((stats_1, 0x20),))

    # 2. func_80044A54 (0x80044A54)
    obj_2 = 0x816A1000
    h.write_both(obj_2, bytes(0x100))
    h.compare("func_80044A54", obj_2, 0, mem_ranges=((obj_2, 0x50),))

    # 3. func_800621A4 (0x800621A4)
    osd_3 = 0x816A2000
    h.write_both(osd_3, bytes(0x1000))
    h.write_both(osd_3 + 0x92C, struct.pack(">I", 0)) # r11 == 0 early out test
    h.compare("func_800621A4", osd_3, 0, mem_ranges=((osd_3 + 0x920, 0x40),))

    # 4. Render__4COSD (0x80065950)
    osd_4 = 0x816A3000
    h.write_both(osd_4, bytes(0x1000))
    h.write_both(osd_4 + 0xA18, bytes([0])) # state 0 early out
    h.compare("Render__4COSD", osd_4, mem_ranges=((osd_4 + 0xA00, 0x30),))

    # 5. func_80061ACC (0x80061ACC)
    osd_5 = 0x816A4000
    h.write_both(osd_5, bytes(0x1000))
    # player stats at PLAYER_BASE + 0x87BC, timer at + 0x28 -> 0x815087BC + 0x28
    h.write_both(PLAYER_BASE + 0x87BC + 0x28, struct.pack(">H", 0)) # timerVal 0
    h.compare("func_80061ACC", osd_5, 0, mem_ranges=((osd_5 + 0x5FC, 0x10),))

    # 6. func_8006093C (0x8006093C)
    osd_6 = 0x816A5000
    h.write_both(osd_6, bytes(0x1000))
    # Dead state: stats + 0x1C != 0
    h.write_both(PLAYER_BASE + 0x87BC + 0x1C, struct.pack(">I", 1))
    h.compare("func_8006093C", osd_6, 0, mem_ranges=((osd_6 + 0x650, 0x30),))

    # 7. func_800612E4 (0x800612E4)
    osd_7 = 0x816A6000
    h.write_both(osd_7, bytes(0x1000))
    h.compare("func_800612E4", osd_7, 0)

    # 8. OSD_EventHandler__FUiUiUi (0x8005F00C)
    h.write_both(GLOB_BASE + 0x30000 - 0x2774, struct.pack(">I", osd_7))
    # Event 0x103
    h.compare("OSD_EventHandler__FUiUiUi", 0x103, 0, 0)
    # Event 0x105
    h.compare("OSD_EventHandler__FUiUiUi", 0x105, 1, 2)
    # Event 0x107
    h.compare("OSD_EventHandler__FUiUiUi", 0x107, 10, 20)

    # 9. RenderHead2__4COSDUc (0x80064C18)
    # If match + 0x5CC == 0, returns early
    gameGlob = GLOB_BASE
    match = 0x815A5000
    h.write_both(gameGlob + 0x518, struct.pack(">I", match))
    h.write_both(match + 0x5CC, struct.pack(">I", 0))
    h.compare("RenderHead2__4COSDUc", osd_7, 0)

    # 10. func_800488A4 (0x800488A4)
    # If this[0] == 0 returns early
    ai_10 = 0x816A7000
    h.write_both(ai_10, bytes(0x40))
    # Retain an early-return case, then exercise the Lab-only raise-height
    # branch with the one-time lift/audio side effect disabled by its latch.
    h.compare("func_800488A4", ai_10)
    # This entry is stubbed in PlayerMachine like several other batch targets.
    # Restore the exact pristine instruction span only on the original side;
    # candidate execution uses the separately linked C body.
    h.original.cpu.mem_write(0x800488A4, h.dol.read(0x800488A4, PLAYER_FUNCTION_SPANS["func_800488A4"]["size"]))
    game_glob = GLOB_BASE
    match_10 = 0x816A7400
    other_10 = OTHER_PLAYER_BASE
    player_10 = PLAYER_BASE
    player_slot_10 = game_glob + 0x30000 - 10956
    snapshot_addresses_10 = (ai_10, game_glob + 0x518, player_slot_10,
                             player_10 + 0x8740, other_10 + 0x8740,
                             player_10 + 0xB356, player_10 + 0xB2F8, 0x800FC960)
    snapshot_10 = {address: (bytes(h.read_orig(address, 0x40 if address == ai_10 else 4)),
                             bytes(h.read_cand(address, 0x40 if address == ai_10 else 4)))
                   for address in snapshot_addresses_10}
    def setup_lab_lift(map_id, player_state, other_state, health, player_y, latch=1):
        h.write_both(ai_10, bytes(0x40))
        h.write_both(ai_10, bytes([1]))
        h.write_both(ai_10 + 0x14, struct.pack(">I", player_10))
        h.write_both(ai_10 + 0x30, struct.pack(">I", latch))
        h.write_both(game_glob + 0x518, struct.pack(">I", match_10))
        h.write_both(match_10 + 0x5BF, bytes([map_id]))
        h.write_both(player_slot_10, struct.pack(">I", other_10))
        h.write_both(player_10 + 0x8740, bytes([player_state]))
        h.write_both(other_10 + 0x8740, bytes([other_state]))
        h.write_both(player_10 + 0xB356, struct.pack(">h", health))
        h.write_both(player_10 + 0xB2F8, struct.pack(">f", player_y))
        h.write_both(0x800FC960, struct.pack(">I", 60))
    setup_lab_lift(1, 6, 5, 100, 30.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(1, 6, 5, 100, 36.5)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(1, 6, 5, 100, 100.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(0, 6, 5, 100, 50.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(1, 5, 5, 100, 50.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(1, 6, 5, 0, 50.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))
    setup_lab_lift(1, 6, 6, 100, 50.0)
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB2F8, 4), (player_10 + 0xB356, 2)))

    # Exercise calls made by this event without depending on their large
    # environment/audio/camera side effects. The target routine still executes
    # both its original and candidate control flow; helpers return deterministic
    # values on both sides, then their exact bytes are restored for later tests.
    helper_specs = (
        ("ResetLabLift__12CWeakTerrainff", 0x80034184,
         bytes.fromhex("d0230000d04300044e800020")),
        ("StartLevelSound__6CAudioi", 0x8007B7F4, bytes.fromhex("4e800020")),
        ("FreezePlayer__11CPlayerAnimbN31", 0x8003B8C8, bytes.fromhex("4e800020")),
        ("UnFreezePlayer__11CPlayerAnim", 0x8003BBE0, bytes.fromhex("4e800020")),
        ("func_8002C028", 0x8002C028, bytes.fromhex("4e800020")),
        ("RemoveControlPoint__7CCameraUc", 0x8002B37C, bytes.fromhex("4e800020")),
        ("AddControlPoint__7CCameraP5Vec3FT1b", 0x8002B2E8, bytes.fromhex("386000c74e800020")),
    )
    saved_helpers = []
    for name, address, stub in helper_specs:
        candidate_address = h.candidate.symbols.get(name, address)
        saved_helpers.append((address, bytes(h.original.cpu.mem_read(address, len(stub))),
                              candidate_address, bytes(h.candidate.cpu.mem_read(candidate_address, len(stub)))))
        h.original.cpu.mem_write(address, stub)
        h.candidate.cpu.mem_write(candidate_address, stub)

    # The first Lab frame resets the lift and starts sound 0xD. Capture the
    # reset's floating-point arguments through a controlled helper boundary.
    lift_record_10 = 0x816A8000
    audio_10 = 0x816A9000
    h.write_both(game_glob + 0x2D87C, struct.pack(">I", lift_record_10 - 0x16C4))
    h.write_both(game_glob + 0x2D894, struct.pack(">I", audio_10))
    for fps in (30, 50, 60, 120):
        setup_lab_lift(1, 6, 5, 10, 50.0, latch=0)
        h.write_both(0x800FC960, struct.pack(">I", fps))
        h.write_both(lift_record_10, bytes(8))
        h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB356, 2),
                                                      (lift_record_10, 8)))
        expected_reset = struct.pack(">ff", -25.0, float(fps * 3))
        if bytes(h.read_orig(lift_record_10, 8)) != expected_reset:
            raise AssertionError(f"Lab lift reset arguments differ from original at {fps} FPS")

    # Lab path: animation freeze is requested while the timer remains active.
    setup_lab_lift(1, 6, 5, 100, 50.0)
    h.write_both(player_10 + 0x257c, struct.pack(">H", 1))
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x30, 4), (player_10 + 0xB356, 2)))

    # Lab path countdown expiry unfreezes the player and clears both ownership
    # records and the event's timer fields.
    setup_lab_lift(1, 6, 5, 1, 50.0)
    h.write_both(ai_10 + 0x28, struct.pack(">I", 0x12345678))
    h.write_both(game_glob + 0x2D548, struct.pack(">I", 0x815ABCDE))
    h.write_both(player_10 + 0x873C, struct.pack(">H", 0x1234))
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x28, 0x0C),
                                                  (game_glob + 0x2D548, 4),
                                                  (player_10 + 0x873C, 2)))

    camera_10 = 0x816A7800
    object_10 = 0x816A7C00
    h.write_both(game_glob + 0x2D878, struct.pack(">I", camera_10))
    h.write_both(camera_10, bytes(0x400))
    h.write_both(object_10, bytes(0x4D20))
    h.write_both(ai_10 + 0x20, struct.pack(">I", object_10))

    # Map 2 timer milestones: five seconds sets the global lift flag; two
    # seconds activates the camera point and marks the player's map flag.
    setup_lab_lift(2, 5, 4, 301, 50.0)
    h.write_both(0x8017F108, struct.pack(">I", 0))
    h.compare("func_800488A4", ai_10, mem_ranges=((player_10 + 0xB356, 2), (0x8017F108, 4)))
    setup_lab_lift(2, 5, 4, 121, 50.0)
    h.write_both(ai_10 + 0x20, struct.pack(">I", object_10))
    h.write_both(object_10 + 0xB3F1, bytes([0]))
    h.write_both(player_10 + 0x8730, struct.pack(">I", 0))
    h.compare("func_800488A4", ai_10, mem_ranges=((player_10 + 0xB356, 2), (player_10 + 0x8730, 4),
                                                  (object_10 + 0xB3F1, 1)))

    # Map 2 expiry clears its linked ownership and timer fields.
    setup_lab_lift(2, 5, 4, 1, 50.0)
    h.write_both(ai_10 + 0x28, struct.pack(">I", 0x12345678))
    h.write_both(game_glob + 0x2D548, struct.pack(">I", 0x815ABCDE))
    h.write_both(player_10 + 0x873C, struct.pack(">H", 0x1234))
    h.compare("func_800488A4", ai_10, mem_ranges=((ai_10 + 0x28, 0x0C),
                                                  (game_glob + 0x2D548, 4),
                                                  (player_10 + 0x873C, 2)))

    for address, original_bytes, candidate_address, candidate_bytes in saved_helpers:
        h.original.cpu.mem_write(address, original_bytes)
        h.candidate.cpu.mem_write(candidate_address, candidate_bytes)
    for address, (original_bytes, candidate_bytes) in snapshot_10.items():
        h.original.cpu.mem_write(address, original_bytes)
        h.candidate.cpu.mem_write(address, candidate_bytes)
    h.original.cpu.mem_write(0x800488A4, bytes.fromhex("4e800020"))

    # 11. ProcessBouncingText__4COSD (0x8005FCBC)
    # If this[0x7EC] == 0 returns early
    h.write_both(osd_7 + 0x7EC, struct.pack(">I", 0))
    h.compare("ProcessBouncingText__4COSD", osd_7)

    # 12. ProcessInputToGetNewAnim__11CPlayerAnimUlUc (0x800394BC)
    # Anim base
    anim_12 = 0x81520000
    h.write_both(anim_12 + 0x7E04, bytes([0]))
    # If func_800871F4 returns 0, loops through count and finishes
    h.compare("ProcessInputToGetNewAnim__11CPlayerAnimUlUc", anim_12, 0, 0)

    # 13. ComputeFadeLevels__4COSDUc (0x80060344)
    h.compare("ComputeFadeLevels__4COSDUc", osd_7, 0)

    # 14. InitialisePauseMenu__4COSDUc (0x80063178)
    h.compare("InitialisePauseMenu__4COSDUc", osd_7, 0, mem_ranges=((osd_7 + 0x770, 0x80),))

    # 15. RenderHead1__4COSDUc (0x80064840)
    h.write_both(osd_7 + 0x9EC, struct.pack(">I", PLAYER_BASE))
    h.write_both(osd_7 + 0x9D8, struct.pack(">I", 0))
    h.compare("RenderHead1__4COSDUc", osd_7, 0)

    # 16. RenderWeaponPowerUp__4COSDUc (0x8006512C)
    # player stats + 8 == 0 returns early
    h.write_both(PLAYER_BASE + 0x87C8 + 8, bytes([0]))
    h.compare("RenderWeaponPowerUp__4COSDUc", osd_7, 0, mem_ranges=((osd_7 + 0x600, 0x30),))



def test_batch_35(h: PlayerHarness):
    print("Testing Batch 35 (Combat, Player & Animation Subsystem)...")

    # Widget-state initializer: verify all written fields and untouched padding
    # against the original instead of checking only its expected constants.
    widget_0 = 0x816A8000
    h.write_both(widget_0, bytes([0xA5]) * 0x40)
    h.compare("func_800D0144", widget_0, mem_ranges=((widget_0, 0x2C),))

    # Setup view matrix at 0x815A6000
    mtx_ident = 0x815A6000
    h.write_both(mtx_ident, bytes(64))
    h.write_both(mtx_ident + 0, struct.pack(">f", 1.0))
    h.write_both(mtx_ident + 20, struct.pack(">f", 1.0))
    h.write_both(mtx_ident + 40, struct.pack(">f", 1.0))
    h.write_both(GLOB_BASE + 0x270, struct.pack(">I", mtx_ident))

    # Stub low-level GX lighting function 0x800B0B90
    h.write_both(0x800B0B90, bytes.fromhex("4e800020"))

    # 1. ProcessWeaponGenerators__12CEnvironment (0x8002D91C)
    env_1 = 0x816B0000
    h.write_both(env_1, bytes(0x2800))
    h.write_both(env_1 + 0x1FF0, struct.pack(">I", 0)) # early out
    h.compare("ProcessWeaponGenerators__12CEnvironment", env_1, mem_ranges=((env_1 + 0x1FF0, 0x10),))

    # 2. func_80061DA4 (0x80061DA4)
    osd_2 = 0x816B3000
    h.write_both(osd_2, bytes(0x1000))
    # weaponStats + 8 == 0 early out (player + 0x10000 - 0x7838 + 8 = 0)
    h.write_both(PLAYER_BASE + 0x10000 - 0x7838 + 8, bytes([0]))
    h.compare("func_80061DA4", osd_2, 0, mem_ranges=((osd_2 + 0x600, 0x30),))

    # 3. DetermineFinalSkeletonMatrices__11CPlayerAnim (0x80037E1C)
    anim_3 = 0x816B4000
    vec_8a0 = 0x816B4500
    joints_data = 0x816B4600
    h.write_both(anim_3, bytes(0x8000))
    h.write_both(vec_8a0, struct.pack(">fff", 0.0, 0.0, 1.0))
    h.write_both(joints_data, bytes(0x800))
    h.write_both(anim_3 + 0x1CC8, struct.pack(">I", joints_data))
    h.write_both(anim_3 + 0x8A0, struct.pack(">I", vec_8a0))
    h.write_both(anim_3 + 0x84C, struct.pack(">I", BASIC_INFO_BASE))
    h.write_both(anim_3 + 0x834, struct.pack(">I", PLAYER_BASE))
    # carried == 0x63 early out
    h.write_both(PLAYER_BASE + 0x10000 - 0x7852, bytes([0x63]))
    # model matrix pointer at 0x960
    h.write_both(anim_3 + 0x960, struct.pack(">I", mtx_ident))
    h.compare("DetermineFinalSkeletonMatrices__11CPlayerAnim", anim_3, mem_ranges=((anim_3 + 0x7D60, 0x80),))

    # 4. SetPlayerLighting__12CPlayerLight (0x8003E448)
    light_4 = 0x816B5000
    light_player = GLOB_BASE + 0x520
    light_match = 0x815E4000
    light_data = 0x816B8000
    light_trace = 0x81878000
    ambient_trace = 0x81878100

    def ppc_d(op, rt, ra, imm):
        return ((op << 26) | (rt << 21) | (ra << 16) | (imm & 0xFFFF))

    direction_stub_words = [
        ppc_d(15, 12, 0, 0x8188),       # lis r12, 0x8188
        ppc_d(14, 12, 12, 0x8000),      # addi r12, r12, -0x8000
        ppc_d(32, 0, 12, 0),            # lwz r0, 0(r12)
        ppc_d(7, 11, 0, 0x20),          # mulli r11, r0, 0x20
        ppc_d(14, 11, 11, 4),           # addi r11, r11, 4
        (31 << 26) | (11 << 21) | (11 << 16) | (12 << 11) | (266 << 1),
        ppc_d(36, 3, 11, 0),            # stw r3, 0(r11)
    ]
    direction_stub_words.extend(
        ppc_d(52, reg, 11, 4 + 4 * (reg - 1)) for reg in range(1, 7))
    direction_stub_words.extend((ppc_d(14, 0, 0, 1),
                                 ppc_d(36, 0, 12, 0), 0x4E800020))
    direction_stub = struct.pack(">" + "I" * len(direction_stub_words),
                                 *direction_stub_words)
    ambient_stub_words = [ppc_d(15, 12, 0, 0x8188),
                          ppc_d(14, 12, 12, 0x8100)]
    ambient_stub_words.extend(ppc_d(52, reg, 12, 4 * (reg - 1))
                              for reg in range(1, 5))
    ambient_stub_words.append(0x4E800020)
    ambient_stub = struct.pack(">" + "I" * len(ambient_stub_words),
                                *ambient_stub_words)

    service_replacements = ((0x800B0B90, direction_stub),
                            (0x800B0B48, ambient_stub))
    saved_services = []
    for address, replacement in service_replacements:
        for machine in (h.original, h.candidate):
            old = bytes(machine.cpu.mem_read(address, len(replacement)))
            saved_services.append((machine, address, old))
            machine.cpu.mem_write(address, replacement)
            machine.cpu.ctl_flush_tb()

    light_span = PLAYER_FUNCTION_SPANS["SetPlayerLighting__12CPlayerLight"]
    saved_light_body = bytes(h.original.cpu.mem_read(light_span["address"],
                                                     light_span["size"]))
    try:
        h.original.cpu.mem_write(light_span["address"],
                                 h.dol.read(light_span["address"],
                                            light_span["size"]))
        h.original.cpu.ctl_flush_tb()
        h.write_both(0x801A5B44, struct.pack(">I", GLOB_BASE))
        h.write_both(GLOB_BASE + 0x518, struct.pack(">I", light_match))
        h.write_both(light_match + 0x5BD, bytes([0]))
        h.write_both(GLOB_BASE + 0x4F0, struct.pack(">I", light_data))
        h.write_both(light_player + 0xB300, struct.pack(">3f", 5.0, 5.0, 5.0))
        h.write_both(light_4, bytes(0x100))
        h.write_both(light_4, bytes([0]))

        # No dynamic light selects the default secondary direction.
        h.write_both(light_data, bytes(0x100))
        h.write_both(light_trace, bytes(0x60))
        h.write_both(ambient_trace, bytes(0x20))
        h.compare("SetPlayerLighting__12CPlayerLight", light_4,
                  mem_ranges=((light_trace, 0x60), (ambient_trace, 0x10)))

        # With no dynamic match, the active effect direction/color is used.
        h.write_both(light_4 + 0x04, struct.pack(">3f", 0.25, 0.5, 0.75))
        h.write_both(light_4 + 0x10, struct.pack(">3f", -1.0, 0.0, 0.5))
        h.write_both(light_4 + 0x28, struct.pack(">I", 1))
        h.write_both(light_trace, bytes(0x60))
        h.write_both(ambient_trace, bytes(0x20))
        h.compare("SetPlayerLighting__12CPlayerLight", light_4,
                  mem_ranges=((light_trace, 0x60), (ambient_trace, 0x10)))

        # An enclosing dynamic-light volume overrides the effect light and
        # sends attenuated color plus the normalized light-to-player vector.
        h.write_both(light_4 + 0x28, struct.pack(">I", 1))
        h.write_both(light_data, bytes([1]) + bytes(3))
        h.write_both(light_data + 4, struct.pack(">3f", 0.0, 0.0, 0.0))
        h.write_both(light_data + 16, struct.pack(">3f", 0.25, 0.5, 0.75))
        h.write_both(light_data + 28, struct.pack(">3f", 10.0, 10.0, 10.0))
        h.write_both(light_data + 52, bytes([0]))
        h.write_both(GLOB_BASE + 0x2D8AC, struct.pack(">I", 1))
        h.write_both(light_trace, bytes(0x60))
        h.write_both(ambient_trace, bytes(0x20))
        h.compare("SetPlayerLighting__12CPlayerLight", light_4,
                  mem_ranges=((light_trace, 0x60), (ambient_trace, 0x10)))
    finally:
        h.original.cpu.mem_write(light_span["address"], saved_light_body)
        h.original.cpu.ctl_flush_tb()
        for machine, address, old in reversed(saved_services):
            machine.cpu.mem_write(address, old)
            machine.cpu.ctl_flush_tb()

    # 5. func_80048318 (0x80048318)
    h.original.cpu.mem_write(0x80048318, bytes.fromhex("9421ffc8"))
    cand_8318 = h.candidate.symbols.get("func_80048318")
    if cand_8318 and hasattr(h.candidate, "saved_cand_8318"):
        h.candidate.cpu.mem_write(cand_8318, h.candidate.saved_cand_8318)
    ai_5 = 0x816B6000
    h.write_both(ai_5, bytes(0x100))
    h.write_both(ai_5 + 8, struct.pack(">I", PLAYER_BASE))
    h.write_both(ai_5 + 12, struct.pack(">I", OTHER_PLAYER_BASE))
    h.write_both(ai_5 + 0x24, bytes([0]))
    h.write_both(ai_5 + 0x28, struct.pack(">I", 1)) # skip camera update
    h.write_both(PLAYER_BASE + 0xB37C, struct.pack(">I", 0x816B6400))
    h.write_both(OTHER_PLAYER_BASE + 0xB37C, struct.pack(">I", 0x816B6600))
    h.write_both(0x816B6400, bytes(0x100))
    h.write_both(0x816B6600, bytes(0x100))
    h.compare("func_80048318", ai_5, mem_ranges=((ai_5, 0x30), (OTHER_PLAYER_BASE + 0x10000 - 0x4D10, 0x30)))

    # 6. PlayerHasFinishedIntro__11CPlayerAnim (0x80037744)
    anim_6 = 0x816B7000
    h.write_both(anim_6, bytes(0x8000))
    h.write_both(anim_6 + 0x84C, struct.pack(">I", BASIC_INFO_BASE))
    # aiSlot1 + 0x25 != 0 -> early out
    ai_slot1 = GLOB_BASE + 0x30000 - 0x2AE0
    h.write_both(ai_slot1 + 0x25, bytes([1]))
    h.compare("PlayerHasFinishedIntro__11CPlayerAnim", anim_6)

    # 7. func_8006160C (0x8006160C)
    osd_7 = 0x816B8000
    h.write_both(osd_7, bytes(0x1000))
    h.compare("func_8006160C", osd_7, 0, 0, 0)

    # 8. ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb (0x8003C490)
    col_8 = 0x816B9000
    out_pos_8 = 0x816B9500
    h.write_both(col_8, bytes(0x100))
    h.write_both(col_8 + 4, struct.pack(">I", PLAYER_BASE))
    h.original.cpu.mem_write(0x8003C490, h.original.dol.read(0x8003C490, 4))
    h.compare("ProcessAndResolveCollisionChecking__14CPlyrCollisionP5Vec3Fb", col_8, out_pos_8, 0, mem_ranges=((col_8, 0x40), (out_pos_8, 12)))
    h.original.cpu.mem_write(0x8003C490, bytes.fromhex("4e800020"))

    # 9. Reset__4COSD (0x8005F4D8)
    osd_9 = 0x816BA000
    h.write_both(osd_9, bytes(0x1000))
    h.write_both(GLOB_BASE + 0x30000 - 0x2758, struct.pack(">I", 0))
    h.compare("Reset__4COSD", osd_9, mem_ranges=((osd_9 + 0x20, 0x60), (osd_9 + 0xA10, 0x10)))

    # 10. RenderHealthBar1__4COSDUc (0x80063D4C)
    osd_10 = 0x816BB000
    h.write_both(osd_10, bytes(0x1000))
    h.write_both(osd_10 + 0x9EC, struct.pack(">I", PLAYER_BASE))
    h.write_both(osd_10 + 0x9D8, struct.pack(">I", 0))
    h.original.cpu.mem_write(0x80063D4C, h.original.dol.read(0x80063D4C, 4))
    h.compare("RenderHealthBar1__4COSDUc", osd_10, 0)
    h.original.cpu.mem_write(0x80063D4C, bytes.fromhex("4e800020"))

    # 11. RenderHealthBar2__4COSDUc (0x800642BC)
    osd_11 = 0x816BC000
    h.write_both(osd_11, bytes(0x1000))
    h.write_both(osd_11 + 0x9EC, struct.pack(">I", PLAYER_BASE))
    h.write_both(osd_11 + 0x9D8, struct.pack(">I", 0))
    h.original.cpu.mem_write(0x800642BC, h.original.dol.read(0x800642BC, 4))
    h.compare("RenderHealthBar2__4COSDUc", osd_11, 0)
    h.original.cpu.mem_write(0x800642BC, bytes.fromhex("4e800020"))

    # 12. RenderStaticOSDParts__4COSDUc (0x80063784)
    osd_12 = 0x816BD000
    h.write_both(osd_12, bytes(0x1000))
    h.write_both(osd_12 + 0x9EC, struct.pack(">I", PLAYER_BASE))
    h.write_both(osd_12 + 0x9D8, struct.pack(">I", 0))
    h.original.cpu.mem_write(0x80063784, h.original.dol.read(0x80063784, 4))
    h.compare("RenderStaticOSDParts__4COSDUc", osd_12, 0)
    h.original.cpu.mem_write(0x80063784, bytes.fromhex("4e800020"))

    # 13. UpdateCarried__13CPlayerObjectP10PSR_MATRIX (0x80045180)
    obj_13 = 0x816BE000
    h.write_both(obj_13, bytes(0x100))
    h.write_both(obj_13 + 0, struct.pack(">I", PLAYER_BASE))
    h.write_both(obj_13 + 0x3E, bytes([0x63])) # no object carried
    h.write_both(PLAYER_BASE + 0x10000 - 0x4C7D, bytes([0])) # state != 9 early out
    h.compare("UpdateCarried__13CPlayerObjectP10PSR_MATRIX", obj_13, 0, mem_ranges=((obj_13 + 0x30, 0x18),))

    # 14. ProcessExternalInteractions__11CPlayerAnimUc (0x80038EBC)
    anim_14 = 0x816BF000
    h.write_both(anim_14, bytes(0x8000))
    h.write_both(anim_14 + 0x7DF4, struct.pack(">I", 0)) # flags == 0 early out
    h.compare("ProcessExternalInteractions__11CPlayerAnimUc", anim_14, 0, mem_ranges=((anim_14 + 0x7DF0, 0x10),))

    # 15. func_80060C4C (0x80060C4C)
    osd_15 = 0x816C0000
    h.write_both(osd_15, bytes(0x1000))
    h.compare("func_80060C4C", osd_15, 0)

    # 16. DamagePlayer__12CPlayerStatsfb (0x80047590)
    stats_16 = 0x816C1000
    h.write_both(stats_16, bytes(0x100))
    h.write_both(stats_16 + 0, bytes([0])) # pIdx = 0
    h.write_both(0x801A5B44, struct.pack(">I", GLOB_BASE))
    # Match pause check: gameGlob + 0x30000 - 0x2730 != 0 early out
    h.write_both(GLOB_BASE + 0x30000 - 0x2730, struct.pack(">I", 1))
    h.compare("DamagePlayer__12CPlayerStatsfb", stats_16, 0, fargs=(10.0,))

    # Exercise the live damage path with an active player and enough shield to
    # absorb the hit. Compare the authoritative health/shield/death fields;
    # unrelated animation, audio, and HUD services remain outside this check.
    player_16 = GLOB_BASE + 0x520
    h.write_both(stats_16, bytes(0x100))
    h.write_both(stats_16, bytes([0]))  # player index
    h.write_both(stats_16 + 0x18, struct.pack(">f", 100.0))
    h.write_both(stats_16 + 0x24, struct.pack(">f", 100.0))
    h.write_both(GLOB_BASE + 0x30000 - 0x2730, bytes(4))
    h.write_both(GLOB_BASE + 0x30000 - 0x272C, bytes(4))
    h.write_both(player_16 + 0xB38C, struct.pack(">I", 1))
    h.write_both(player_16 + 0xB3EA, struct.pack(">h", -1))
    h.write_both(player_16 + 0xAE6C, bytes([0]))
    h.write_both(player_16 + 0xB383, bytes([0]))
    h.write_both(GLOB_BASE + 0x518, struct.pack(">I", 0x8186D800))
    # PlayerMachine normally stubs DamagePlayer so unrelated combat fixtures
    # stay isolated; restore the pristine target only for this direct check.
    h.original.cpu.mem_write(0x80047590, h.dol.read(0x80047590, 1804))

    try:
        h.compare("DamagePlayer__12CPlayerStatsfb", stats_16, 1, fargs=(4.0,),
                  mem_ranges=((stats_16 + 0x18, 0x10),))
        assert struct.unpack(">f", h.read_orig(stats_16 + 0x18, 4))[0] == 100.0
        assert struct.unpack(">f", h.read_orig(stats_16 + 0x24, 4))[0] == 96.0
        assert struct.unpack(">I", h.read_orig(stats_16 + 0x1C, 4))[0] == 0
    finally:
        h.original.cpu.mem_write(0x80047590, bytes.fromhex("4e800020"))

def test_environment_batch_8(h):
    print("Testing Batch 36 (Combat, Player & Environment Subsystem)...")
    glob = GLOB_BASE

    # Cabin prop initializer: compare its complete output footprint while
    # controlling file, animation, RNG and renderer service results.
    cabin_span = PLAYER_FUNCTION_SPANS["func_8006C2DC"]
    h.original.cpu.mem_write(cabin_span["address"],
                             h.dol.read(cabin_span["address"], cabin_span["size"]))
    cabin_services = [
        ("PLYR_Loading_ReadCharacterSetFromFile__FPcP24CHARACTERSET_INFORMATION",
         0x8003EAFC, bytes.fromhex("4e800020")),
        ("CHR_ReturnAnimWithID", 0x800AF42C,
         bytes.fromhex("3c6081894e800020")),
        ("CHR_ReturnNumberOfFrames", 0x800AF400,
         bytes.fromhex("386000184e800020")),
        ("func_800b6db4", 0x800B6DB4, bytes.fromhex("4e800020")),
        ("func_800b6db8", 0x800B6DB8, bytes.fromhex("386010004e800020")),
        ("func_800b6dc0", 0x800B6DC0, bytes.fromhex("4e800020")),
        ("func_800b6dc4", 0x800B6DC4, bytes.fromhex("4e800020")),
        ("func_800b879c", 0x800B879C, bytes.fromhex("4e800020")),
    ]
    saved_cabin_services = []
    seen_cabin_addresses = set()
    for symbol, dol_address, replacement in cabin_services:
        candidate_address = h.candidate.symbols.get(symbol, dol_address)
        for machine, address in ((h.original, dol_address),
                                 (h.candidate, candidate_address)):
            address_key = (id(machine), address)
            if address_key in seen_cabin_addresses:
                continue
            seen_cabin_addresses.add(address_key)
            original_bytes = bytes(machine.cpu.mem_read(address, len(replacement)))
            saved_cabin_services.append((machine, address, original_bytes))
            machine.cpu.mem_write(address, replacement)
            machine.cpu.ctl_flush_tb()

    cabin_globals = 0x801A5E00
    cabin_globals_size = 0x6000
    cabin_misc = 0x80183344
    try:
        h.write_both(0x801A5B44, struct.pack(">I", glob))
        h.write_both(glob + 0x518, struct.pack(">I", 0x815E4000))
        h.write_both(0x815E4000 + 0x5BD, bytes([2]))
        h.write_both(cabin_globals, bytes([0xA5]) * cabin_globals_size)
        h.write_both(cabin_misc, bytes([0x5A]) * 0x50)
        h.compare("func_8006C2DC", 0,
                  mem_ranges=((cabin_globals, cabin_globals_size),
                              (cabin_misc, 0x50)))
    finally:
        for machine, address, original_bytes in reversed(saved_cabin_services):
            machine.cpu.mem_write(address, original_bytes)
            machine.cpu.ctl_flush_tb()

    # Wild West debris updater: exercise both update modes and all four
    # threshold-triggered resets with a deterministic empty model iterator.
    debris = 0x8187A000
    debris_models = 0x8187C000
    h.write_both(0x801A5B44, struct.pack(">I", glob))
    h.write_both(glob + 0x1E8, struct.pack(">I", debris_models))
    debris_services = [
        (0x800B1B00, bytes.fromhex("4e800020")),
        (0x800B1EC4, bytes.fromhex("386000004e800020")),
    ]
    saved_debris_services = []
    for service_address, replacement in debris_services:
        for machine in (h.original, h.candidate):
            original_bytes = bytes(machine.cpu.mem_read(service_address,
                                                        len(replacement)))
            saved_debris_services.append((machine, service_address, original_bytes))
            machine.cpu.mem_write(service_address, replacement)
            machine.cpu.ctl_flush_tb()
    debris_span = PLAYER_FUNCTION_SPANS["func_80077A48"]
    h.original.cpu.mem_write(debris_span["address"],
                             h.dol.read(debris_span["address"], debris_span["size"]))
    try:
        # flag zero resets all three particle slots and the special fourth slot.
        h.write_both(debris, bytes([0xA5]) * 0xD00)
        h.compare("func_80077A48", debris, 0,
                  mem_ranges=((debris, 0xD00),))

        # flag nonzero resets only matching E000/F000/3000 threshold slots.
        h.write_both(debris, bytes([0xA5]) * 0xD00)
        h.write_both(debris + 0xC54, struct.pack(">3H", 0xE000, 0xF000, 0x1234))
        h.write_both(debris + 0x4E, struct.pack(">H", 0x3000))
        h.compare("func_80077A48", debris, 1,
                  mem_ranges=((debris, 0xD00),))

        # Nonmatching values must remain untouched in the conditional mode.
        h.write_both(debris, bytes([0xA5]) * 0xD00)
        h.write_both(debris + 0xC54, struct.pack(">3H", 0xE000, 0xF000, 0xF000))
        h.write_both(debris + 0x4E, struct.pack(">H", 0x2FFF))
        h.compare("func_80077A48", debris, 1,
                  mem_ranges=((debris, 0xD00),))
    finally:
        for machine, address, original_bytes in reversed(saved_debris_services):
            machine.cpu.mem_write(address, original_bytes)
            machine.cpu.ctl_flush_tb()

    # Restore functions stubbed in PlayerMachine.__init__
    h.original.cpu.mem_write(0x80030E64, h.dol.read(0x80030E64, 1020))
    h.original.cpu.mem_write(0x80030768, h.dol.read(0x80030768, 1688))
    h.original.cpu.mem_write(0x8002AEBC, h.dol.read(0x8002AEBC, 1068))
    h.original.cpu.mem_write(0x8002B768, h.dol.read(0x8002B768, 1580))
    span = PLAYER_FUNCTION_SPANS["func_80007634"]
    h.original.cpu.mem_write(span["address"], h.original.dol.read(span["address"], span["size"]))
    h.original.cpu.ctl_flush_tb()

    # Wild West initializer: compare the complete initialized event object,
    # including deterministic RNG output. The nested debris/model setup is
    # isolated as a service dependency on both machines.
    wildwest = 0x81874000
    wildwest_globals = 0x81876000
    wildwest_model = 0x81877000
    h.write_both(0x801A5B44, struct.pack(">I", glob))
    h.write_both(glob + 0x4F8, struct.pack(">I", wildwest_model))
    h.write_both(wildwest_model, struct.pack(">6f", 10.0, 20.0, 30.0,
                                                40.0, 50.0, 60.0))
    h.write_both(glob + 0x1E8, struct.pack(">I", wildwest_globals))
    h.write_both(wildwest_globals, bytes(0x200))
    h.write_both(wildwest, bytes([0xA5]) * 0xD00)
    h.write_both(wildwest + 4, struct.pack(">I", 0))
    helper_addr = 0x80077A48
    helper_original = bytes(h.original.cpu.mem_read(helper_addr, 4))
    helper_candidate_addr = h.candidate.symbols.get("func_80077A48")
    helper_candidate = (bytes(h.candidate.cpu.mem_read(helper_candidate_addr, 4))
                        if helper_candidate_addr else None)
    if helper_candidate_addr is None:
        raise RuntimeError("func_80077A48 candidate symbol is missing")
    try:
        h.original.cpu.mem_write(helper_addr, bytes.fromhex("4e800020"))
        h.candidate.cpu.mem_write(helper_candidate_addr, bytes.fromhex("4e800020"))
        h.original.cpu.ctl_flush_tb()
        h.candidate.cpu.ctl_flush_tb()
        h.compare("func_8007776C", wildwest,
                  mem_ranges=((wildwest, 0xD00),))
    finally:
        h.original.cpu.mem_write(helper_addr, helper_original)
        h.candidate.cpu.mem_write(helper_candidate_addr, helper_candidate)
        h.original.cpu.ctl_flush_tb()
        h.candidate.cpu.ctl_flush_tb()

    # Market SE debris-spawner guards exit before randomness, audio or camera
    # services. Compare both guard paths against the unmodified DOL body.
    debris = 0x81790000
    debris_pos = 0x81792000
    debris_span = PLAYER_FUNCTION_SPANS["func_80072570"]
    h.original.cpu.mem_write(debris_span["address"],
                             h.dol.read(debris_span["address"], debris_span["size"]))
    h.original.cpu.ctl_flush_tb()
    for guard_byte, guard_word in ((1, 0), (0, 1)):
        h.write_both(debris, bytes(0x1000))
        h.write_both(debris_pos, struct.pack(">3f", 4.0, 8.0, -3.0))
        h.write_both(debris + 0xF54, bytes([guard_byte]))
        h.write_both(debris + 0x10, struct.pack(">I", guard_word))
        h.compare("func_80072570", debris, debris_pos,
                  mem_ranges=((debris, 0x1000),))
    h.original.cpu.mem_write(0x80072570, bytes.fromhex("4e800020"))
    h.original.cpu.ctl_flush_tb()

    # The special-event factory is allocation-driven. Replace only its allocator
    # and per-object initializer with deterministic leaf stubs, then exercise
    # every supported arena type and the unsupported fallback.
    h.write_both(0x800C6F38, bytes.fromhex("3c608189606300004e800020"))
    h.write_both(0x80079E40, bytes.fromhex("4e800020"))
    event_obj = 0x81890000
    event_sizes = {
        0: 0xE0, 1: 0x17BC, 2: 0xC38, 3: 0x93B0, 4: 0x1C18,
        5: 0x3454, 6: 0x466C, 7: 0x1EAC, 8: 0x74, 9: 0xCC0,
        10: 0x38, 11: 0xF58, 12: 0x84,
    }
    for event_type, obj_size in event_sizes.items():
        h.write_both(event_obj, bytes([0xA5]) * obj_size)
        h.compare("SE_CreateSpecialEventClass__FUc", event_type,
                  mem_ranges=((event_obj, obj_size),))
    h.compare("SE_CreateSpecialEventClass__FUc", 13)
    h.compare("SE_CreateSpecialEventClass__FUc", 0xFF)

    # Common pointers
    h.write_both(0x801A5B44, struct.pack(">I", glob))

    # 1. func_8001F0C4 (0x8001F0C4)
    src_buf = 0x8186D000
    match_buf = 0x8186D800
    h.write_both(glob + 0x518, struct.pack(">I", match_buf))
    h.write_both(src_buf, bytes(range(256)) * 120)
    h.write_both(match_buf, bytes(0x1000))
    h.compare("func_8001F0C4", src_buf, mem_ranges=((match_buf + 0x500, 0x100),))

    # 2. Reset__12CEnvironment (0x8002FA08)
    env_2 = 0x8186E000
    h.write_both(env_2, bytes(0x2800))
    h.write_both(0x8002F658, bytes.fromhex("4e800020")) # DectivateAllObjects__12CEnvironment
    h.write_both(0x80034758, bytes.fromhex("4e800020")) # ResetWeakTerrain__12CWeakTerrain
    h.write_both(0x8002E4B8, bytes.fromhex("4e800020")) # ResetFlamers__8CHazardsUc
    h.write_both(0x800340AC, bytes.fromhex("4e800020")) # ENV_ResetSurfaces__Fv

    cand_deact = h.candidate.symbols.get("DectivateAllObjects__12CEnvironment")
    saved_cand_deact = None
    if cand_deact:
        saved_cand_deact = bytes(h.candidate.cpu.mem_read(cand_deact, 4))
        h.candidate.cpu.mem_write(cand_deact, bytes.fromhex("4e800020"))

    cand_flam = h.candidate.symbols.get("ResetFlamers__8CHazardsUc")
    saved_cand_flam = None
    if cand_flam:
        saved_cand_flam = bytes(h.candidate.cpu.mem_read(cand_flam, 4))
        h.candidate.cpu.mem_write(cand_flam, bytes.fromhex("4e800020"))

    h.compare("Reset__12CEnvironment", env_2, mem_ranges=((env_2 + 0x1FE0, 0x30),))

    if cand_deact and saved_cand_deact:
        h.candidate.cpu.mem_write(cand_deact, saved_cand_deact)
    if cand_flam and saved_cand_flam:
        h.candidate.cpu.mem_write(cand_flam, saved_cand_flam)

    # 3. func_8002B3BC (0x8002B3BC)
    cam_3 = 0x8186F000
    h.write_both(cam_3, bytes(0x350))
    r9_data = 0x8186F100
    r11_data = 0x8186F200
    h.write_both(r9_data, struct.pack(">f", 100.0))
    h.write_both(r11_data + 8, struct.pack(">f", 100.0))
    h.write_both(cam_3 + 0x1E0, struct.pack(">I", r9_data))
    h.write_both(cam_3 + 0x1E4, struct.pack(">I", r11_data))
    h.write_both(cam_3 + 0x25, bytes([2]))
    h.write_both(cam_3 + 0x24, bytes([0]))
    h.write_both(cam_3 + 8, struct.pack(">3f", 100.0, 0.0, 50.0))
    h.write_both(cam_3 + 0x28 + 0x25, bytes([2]))
    h.write_both(cam_3 + 0x28 + 0x24, bytes([0]))
    h.write_both(cam_3 + 0x28 + 8, struct.pack(">3f", -10.0, 0.0, 20.0))
    h.compare("func_8002B3BC", cam_3, mem_ranges=((cam_3 + 0x200, 0x30),))

    # 4. Render__12CEnvironment (0x8002FFF8)
    env_4 = 0x8186E400
    h.write_both(env_4, bytes(0x2800))
    h.write_both(glob + 0x2D874, bytes([2]))
    p1 = glob + 0x520
    p2 = glob + 0x520 + 0xB400
    h.write_both(p1 + 0x610, struct.pack(">I", 1))
    h.write_both(p1 + 0x614, struct.pack(">3f", -50.0, -10.0, -50.0))
    h.write_both(p1 + 0x620, struct.pack(">3f", 50.0, 100.0, 50.0))
    h.write_both(p2 + 0x610, struct.pack(">I", 0))

    item_buf = 0x8186E800
    model_buf = 0x8186E900
    h.write_both(item_buf, bytes(0x9C))
    h.write_both(item_buf, struct.pack(">I", model_buf))
    h.write_both(item_buf + 0x40, struct.pack(">3f", 0.0, 0.0, 0.0))

    h.write_both(model_buf, bytes(0x40))
    h.write_both(model_buf + 0x2C, struct.pack(">f", 1.0))
    h.write_both(model_buf + 0x00, struct.pack(">3f", -10.0, -10.0, -10.0))
    h.write_both(model_buf + 0x10, struct.pack(">3f", 10.0, 10.0, 10.0))

    h.write_both(env_4 + 0x201C, struct.pack(">I", 1))
    h.write_both(env_4 + 0x2024, struct.pack(">I", item_buf))
    h.write_both(glob + 0x2D8CC, struct.pack(">I", 1))

    h.write_both(0x800B8B68, bytes.fromhex("386000014e800020"))
    h.write_both(0x800B6D8C, bytes.fromhex("4e800020"))
    h.write_both(0x80034F1C, bytes.fromhex("4e800020"))
    h.write_both(0x8002F334, bytes.fromhex("4e800020"))
    h.write_both(0x80033568, bytes.fromhex("4e800020"))
    h.write_both(0x800340A8, bytes.fromhex("4e800020"))

    h.compare("Render__12CEnvironment", env_4)

    # 5. func_8002A3B0 (0x8002A3B0)
    cam_5 = 0x8186F300
    h.write_both(cam_5, bytes(0x350))
    h.write_both(cam_5 + 8, struct.pack(">3f", 100.0, 50.0, 20.0))
    h.write_both(cam_5 + 0x25, bytes([4]))
    h.write_both(cam_5 + 0x2F8, struct.pack(">3f", 150.0, 50.0, 20.0))
    h.write_both(cam_5 + 0x20C, struct.pack(">h", 0))
    h.write_both(cam_5 + 0x210, struct.pack(">f", 0.0))
    h.write_both(cam_5 + 0x214, struct.pack(">f", 0.0))

    mat_ident = [1.0, 0.0, 0.0, 0.0,
                 0.0, 1.0, 0.0, 0.0,
                 0.0, 0.0, 1.0, 0.0,
                 0.0, 0.0, 0.0, 1.0]
    h.write_both(glob + 0x270, struct.pack(">16f", *mat_ident))
    h.compare("func_8002A3B0", cam_5, 0)

    # 6. func_8002A7C8 (0x8002A7C8)
    cam_6 = 0x8186F400
    h.write_both(cam_6, bytes(0x350))
    h.write_both(0x800FC960, struct.pack(">I", 30))
    h.write_both(cam_6 + 0x240, bytes([1]))
    h.write_both(cam_6 + 0x234, struct.pack(">h", 30))
    h.write_both(cam_6 + 0x236, struct.pack(">h", 5))
    h.write_both(cam_6 + 0x238, bytes([10]))
    h.write_both(cam_6 + 0x23C, struct.pack(">f", 1.0))
    h.write_both(cam_6 + 0x228, struct.pack(">f", 0.5))
    h.write_both(cam_6 + 0x230, struct.pack(">f", 1.0))
    h.write_both(cam_6 + 0x22C, struct.pack(">f", 0.1))
    h.compare("func_8002A7C8", cam_6, mem_ranges=((cam_6 + 0x1E0, 0x60),))

    # 7. func_8002AB78 (0x8002AB78)
    cam_7 = 0x8186F500
    h.write_both(cam_7, bytes(0x350))
    h.write_both(0x800FC960, struct.pack(">I", 60))
    h.write_both(cam_7 + 0x2A8, bytes([1]))
    h.write_both(cam_7 + 0x264, struct.pack(">f", 10.0))
    h.write_both(cam_7 + 0x25C, struct.pack(">f", 45.0))
    h.write_both(cam_7 + 0x258, struct.pack(">f", 15.0))
    h.compare("func_8002AB78", cam_7, mem_ranges=((cam_7 + 0x258, 0x58),))

    # 8. LoadAndInitialise__12CEnvironmentUc (0x8002F694)
    env_8 = 0x81860000
    arena_desc = 0x8185C000
    h.write_both(arena_desc, bytes(0x60))
    h.write_both(0x801752D4 + 2 * 4, struct.pack(">I", arena_desc))
    h.write_both(0x8018ACD8 + 2 * 4, struct.pack(">I", 0x12345678))

    h.write_both(0x8000C440, bytes.fromhex("4e800020"))
    h.write_both(0x80030380, bytes.fromhex("4e800020"))
    h.write_both(0x8003445C, bytes.fromhex("4e800020"))
    h.write_both(0x8002F460, bytes.fromhex("4e800020"))
    h.write_both(0x800BA0B0, bytes.fromhex("4e800020"))
    h.write_both(0x800B9FF8, bytes.fromhex("4e800020"))
    h.write_both(0x800BA020, bytes.fromhex("4e800020"))
    h.compare("LoadAndInitialise__12CEnvironmentUc", env_8, 2, mem_ranges=((env_8 + 0x1FF0, 0x30),))

    # 9. func_8002FC74 (0x8002FC74)
    env_9 = 0x8186E000
    h.write_both(env_9 + 0x204C, struct.pack(">8I", 0, 0, 0, 0, 0, 0, 0, 0))
    h.write_both(0x8002C1A0, bytes.fromhex("4e800020"))
    h.write_both(0x80034D3C, bytes.fromhex("4e800020"))
    h.write_both(0x8002EDA8, bytes.fromhex("4e800020"))

    cand_eda8_addr = h.candidate.symbols.get("func_8002EDA8")
    saved_cand_eda8 = None
    if cand_eda8_addr:
        saved_cand_eda8 = bytes(h.candidate.cpu.mem_read(cand_eda8_addr, 4))
        h.candidate.cpu.mem_write(cand_eda8_addr, bytes.fromhex("4e800020"))

    h.write_both(0x80031FBC, bytes.fromhex("4e800020"))
    h.write_both(0x8002D6EC, bytes.fromhex("4e800020"))
    h.write_both(0x8002D91C, bytes.fromhex("4e800020"))
    h.write_both(0x8002DD08, bytes.fromhex("4e800020"))

    # func_8002FC74 reaches the in-module mesh-cache helper in the candidate
    # ELF, while the original DOL call above is stubbed at its original address.
    # Keep that service boundary identical on both sides of the comparison.
    cand_cache_addr = h.candidate.symbols.get("func_8002C1A0")
    saved_cand_cache = None
    if cand_cache_addr:
        saved_cand_cache = bytes(h.candidate.cpu.mem_read(cand_cache_addr, 4))
        h.candidate.cpu.mem_write(cand_cache_addr, bytes.fromhex("4e800020"))

    h.compare("func_8002FC74", env_9)

    if cand_cache_addr and saved_cand_cache:
        h.candidate.cpu.mem_write(cand_cache_addr, saved_cand_cache)

    if cand_eda8_addr and saved_cand_eda8:
        h.candidate.cpu.mem_write(cand_eda8_addr, saved_cand_eda8)
    h.original.cpu.mem_write(0x8002EDA8, h.dol.read(0x8002EDA8, 1420))

    # 10. DestroyObject__12CEnvironmentUcUcb (0x80030E64)
    env_10 = 0x8186A000
    obj_0 = env_10 + 0x22AC
    model_info = 0x8186B000
    h.write_both(model_info, bytes(0x100))
    h.write_both(model_info + 0x80, bytes([2]))
    h.write_both(model_info + 0x85, bytes([0]))
    h.write_both(model_info + 0x74, struct.pack(">h", 42))

    h.write_both(obj_0 + 0x1B94, struct.pack(">I", model_info))
    h.write_both(obj_0 + 0x1B6C, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(obj_0 + 0x1BA7, bytes([0]))

    match_buf_10 = 0x8186D800
    h.write_both(match_buf_10 + 0x5BD, bytes([4]))

    h.write_both(0x8007B7F4, bytes.fromhex("4e800020"))
    h.write_both(0x8007C2F0, bytes.fromhex("4e800020"))

    h.compare("DestroyObject__12CEnvironmentUcUcb", env_10, 0, 8, True, mem_ranges=((obj_0 + 0x1920, 0x80),))

    # 11. ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc (0x80030768)
    env_11 = 0x81861000
    h.write_both(env_11, bytes(0x58B20))
    pos_11 = 0x81903000
    rot_11 = 0x81903010
    h.write_both(pos_11, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(rot_11, struct.pack(">3f", 0.0, 0.0, 0.0))

    pInfo = env_11 + 0x58B10
    h.write_both(pInfo, bytes(0x6C))
    h.write_both(pInfo + 0x68, bytes([0]))
    h.write_both(pInfo + 4, struct.pack(">i", -1))

    modelInfo_11 = 0x81901000
    h.write_both(modelInfo_11, bytes(0x90))
    h.write_both(modelInfo_11 + 0x7B, bytes([9]))
    h.write_both(modelInfo_11 + 0x7C, bytes([10]))
    h.write_both(env_11 + 0x58B0C, struct.pack(">I", modelInfo_11))

    gds_11 = 0x81902000
    h.write_both(gds_11, bytes(0x9C))
    h.write_both(env_11 + 0x20F0, struct.pack(">I", gds_11))

    h.write_both(0x800045B8, bytes.fromhex("4e800020"))
    h.write_both(0x80003E88, bytes.fromhex("4e800020"))
    h.write_both(0x80030578, bytes.fromhex("4e800020"))
    h.write_both(0x80079674, bytes.fromhex("4e800020"))
    h.write_both(0x8004DFCC, bytes.fromhex("4e800020"))
    h.write_both(0x8002B2E8, bytes.fromhex("386000004e800020"))
    h.write_both(0x8007B844, bytes.fromhex("4e800020"))

    h.compare("ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc", env_11, 0, 0, pos_11, rot_11, 0, 1)

    # 12. func_8002DEB0 (0x8002DEB0)
    h.write_both(env_11 + 0x2017, bytes([1]))
    plyr_12 = 0x81904000
    h.write_both(glob + 0x4F8, struct.pack(">I", plyr_12))
    h.write_both(plyr_12 + 0, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(plyr_12 + 0xC, struct.pack(">3f", 10.0, 0.0, 10.0))
    pos_12 = 0x81904100
    h.write_both(pos_12, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.compare("func_8002DEB0", env_11, pos_12, 2)

    # 13. SetLookatPoint__7CCamera (0x8002AEBC)
    cam_13 = 0x8186F600
    h.write_both(cam_13, bytes(0x350))
    h.write_both(cam_13 + 0x245, bytes([1]))
    h.write_both(cam_13 + 0x25, bytes([2]))
    h.write_both(cam_13 + 0x24, bytes([0]))
    h.write_both(cam_13 + 8, struct.pack(">3f", 100.0, 50.0, 20.0))
    h.compare("SetLookatPoint__7CCamera", cam_13, mem_ranges=((cam_13 + 0x218, 0x10),))

    # 14. ResetFlamers__8CHazardsUc (0x8002E4B8)
    hz_14 = 0x81863000
    h.write_both(hz_14, bytes(0x1800))
    h.original.cpu.mem_write(0x8002E4B8, h.dol.read(0x8002E4B8, 1076))
    h.candidate.cpu.mem_write(0x8002E4B8, h.dol.read(0x8002E4B8, 1076))
    h.write_both(glob + 0x2D888, struct.pack(">I", 0x81500000))
    h.write_both(glob + 0x2D894, struct.pack(">I", 0x81501000))
    h.write_both(0x800037F8, bytes.fromhex("4e800020"))
    h.write_both(0x8007B9F8, bytes.fromhex("4e800020"))
    h.write_both(0x8004DFCC, bytes.fromhex("4e800020"))
    h.compare("ResetFlamers__8CHazardsUc", hz_14, 4, mem_ranges=((hz_14, 0x1800),))

    # 15. func_8002EDA8 (0x8002EDA8)
    hz_15 = 0x81863000
    h.write_both(hz_15 + 0x16C0, bytes([1]))
    flamer_15 = hz_15 + 0x168
    h.write_both(flamer_15 + 0x34, bytes([0]))
    delay_15 = 0x81865400
    h.write_both(delay_15, struct.pack(">H", 100))
    h.write_both(hz_15 + 0x194, struct.pack(">I", delay_15))
    h.compare("func_8002EDA8", hz_15, mem_ranges=((flamer_15 + 0x30, 8),))

    # 16. func_8002B768 (0x8002B768)
    cam_16 = 0x8186F700
    h.write_both(cam_16, bytes(0x350))
    h.write_both(glob + 0x2D545, bytes([2]))
    match_buf_16 = 0x8186D800
    h.write_both(match_buf_16 + 0x5BD, bytes([2]))
    h.write_both(cam_16 + 0x2EC, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(cam_16 + 0x2F4, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(cam_16 + 0x1FC, struct.pack(">f", 50.0))

    h.write_both(0x8002B654, bytes.fromhex("4e800020"))
    h.write_both(0x8002A6A8, bytes.fromhex("386000004e800020"))
    h.write_both(0x8002BDA0, bytes.fromhex("4e800020"))
    h.write_both(0x8002A090, bytes.fromhex("4e800020"))
    h.write_both(0x80003918, bytes.fromhex("4e800020")) # MATHS_VectorTransform
    h.write_both(0x80003F00, bytes.fromhex("4e800020"))

    h.compare("func_8002B768", cam_16, mem_ranges=((cam_16 + 0x2EC, 0x20),))

    # 17. TestLevelSpecificCollision__10CKitchenSEP10COL_SPHEREP5Vec3F
    # Exercise the kitchen event's room/floor collisions and its two freeze
    # triggers. FreezePlayer is replaced by the same tiny counter stub on both
    # machines so the comparison stays focused on this routine's decisions.
    collision_self = 0x81950000
    collision_sphere = 0x81950100
    collision_dir = 0x81950200
    collision_objects = 0x81950300
    freeze_counter = 0x81870000
    freeze_addr = 0x8003B8C8
    freeze_stub = bytes.fromhex(
        "3d808187800c000038000001900c00004e800020")
    candidate_freeze_addr = h.candidate.symbols.get("func_8003b8c8", freeze_addr)
    saved_freeze = (
        bytes(h.original.cpu.mem_read(freeze_addr, len(freeze_stub))),
        bytes(h.candidate.cpu.mem_read(candidate_freeze_addr, len(freeze_stub))))
    h.original.cpu.mem_write(freeze_addr, freeze_stub)
    h.candidate.cpu.mem_write(candidate_freeze_addr, freeze_stub)

    def collision_case(state, level_state, center, radius=1.0, direction=(0.0, 0.0, 0.0),
                       blocked=False, limits=(100.0, 110.0)):
        self_data = bytearray(0x20)
        self_data[8] = state
        self_data[9] = level_state
        sphere_data = bytearray(0x20)
        sphere_data[0] = 1  # object/player slot 0
        struct.pack_into(">f", sphere_data, 4, radius)
        struct.pack_into(">3f", sphere_data, 8, *center)
        h.write_both(collision_self, bytes(self_data))
        h.write_both(collision_sphere, bytes(sphere_data))
        h.write_both(collision_dir, struct.pack(">3f", *direction))
        h.write_both(collision_objects, bytes(0xC0))
        h.write_both(collision_objects + 0x88, struct.pack(">I", int(blocked)))
        h.write_both(collision_objects + 0x98, struct.pack(">2f", *limits))
        h.write_both(glob + 0x2D888, struct.pack(">I", collision_objects))
        h.write_both(freeze_counter, struct.pack(">I", 0))
        h.compare(
            "TestLevelSpecificCollision__10CKitchenSEP10COL_SPHEREP5Vec3F",
            collision_self, collision_sphere, collision_dir,
            mem_ranges=((collision_dir, 12),))
        return ((struct.unpack(">I", h.read_orig(freeze_counter, 4))[0],
                 struct.unpack(">I", h.read_cand(freeze_counter, 4))[0]),
                struct.unpack(">3f", h.read_orig(collision_dir, 12)))

    try:
        calls, _ = collision_case(4, 0, (90.0, 20.0, 20.0))
        assert calls == (0, 0), "room collision does not call FreezePlayer"
        calls, corrected = collision_case(4, 0, (120.0, 0.5, 40.0))
        assert calls == (0, 0) and abs(corrected[1] - 1.49) < 1e-5, "floor collision pushes the sphere upward"
        calls, _ = collision_case(4, 0, (90.0, 20.0, 20.0), blocked=True)
        assert calls == (0, 0), "occupied object slot suppresses kitchen collision"
        calls, _ = collision_case(2, 14, (90.0, 10.0, 20.0))
        assert calls == (1, 1), f"active player freezes inside the kitchen hazard area (stub calls={calls})"
        calls, _ = collision_case(2, 13, (90.0, 10.0, 20.0))
        assert calls == (0, 0), "hazard requires player level state above 13"
        calls, _ = collision_case(2, 14, (90.0, 10.0, 20.0), blocked=True)
        assert calls == (0, 0), "occupied object slot suppresses the kitchen hazard"
        calls, _ = collision_case(2, 0, (115.0, 6.0, 40.0), direction=(-10.0, 0.0, 0.0))
        assert calls == (1, 1), f"crossing the kitchen boundary freezes the player (stub calls={calls})"
        calls, _ = collision_case(2, 0, (120.0, 6.0, 40.0), direction=(5.0, 0.0, 0.0))
        assert calls == (0, 0), "movement outside both boundaries does not freeze the player"
    finally:
        h.original.cpu.mem_write(freeze_addr, saved_freeze[0])
        h.candidate.cpu.mem_write(candidate_freeze_addr, saved_freeze[1])

    # 18. LoadAndInitialiseData__10CKitchenSE (0x8006E1BC)
    # Return distinct sequential geometry IDs from the shared renderer service
    # so this checks the name lookup order, mesh table, copied tables and bounds.
    kitchen_data = 0x81957000
    kitchen_env = 0x81952000
    kitchen_meshes = 0x81955000
    geometry_calls = 0x81871000
    geometry_lookup = 0x800B6CC8
    geometry_stub = bytes.fromhex(
        "3d808187806c100038630001906c10004e800020")
    candidate_geometry_lookup = h.candidate.symbols.get(
        "PSR_ReturnGeometryFromID", geometry_lookup)
    saved_geometry_lookup = (
        bytes(h.original.cpu.mem_read(geometry_lookup, len(geometry_stub))),
        bytes(h.candidate.cpu.mem_read(candidate_geometry_lookup, len(geometry_stub))))
    h.original.cpu.mem_write(geometry_lookup, geometry_stub)
    h.candidate.cpu.mem_write(candidate_geometry_lookup, geometry_stub)
    try:
        mesh_data = bytearray(12 * 0x9C)
        expected_position = (101.25, -2.5, 31.75)
        struct.pack_into(">3f", mesh_data, 10 * 0x9C + 0x40, *expected_position)
        h.write_both(kitchen_meshes, bytes(mesh_data))
        h.write_both(kitchen_env, bytes(0x2100))
        h.write_both(kitchen_env + 0x2068, struct.pack(">I", kitchen_meshes))
        h.write_both(glob + 0x1E0, bytes(0x20))
        h.write_both(glob + 0x1E8, struct.pack(">I", kitchen_meshes))
        h.write_both(glob + 0x2D87C, struct.pack(">I", kitchen_env))
        h.write_both(kitchen_data, bytes([0xA5]) * 0xE0)
        h.write_both(geometry_calls, struct.pack(">I", 0))
        h.compare("LoadAndInitialiseData__10CKitchenSE", kitchen_data,
                  mem_ranges=((kitchen_data, 0xE0), (geometry_calls, 4)))
        ids = bytes(h.read_orig(kitchen_data + 0x10, 9))
        pointers = struct.unpack(">3I", h.read_orig(kitchen_data + 0x1C, 12))
        zero_anim_states = h.read_orig(kitchen_data + 0xD2, 10)
        copied_tables = (h.read_orig(kitchen_data + 0x28, 64),
                         h.read_orig(kitchen_data + 0x68, 64))
        position = struct.unpack(">3f", h.read_orig(kitchen_data + 0xA8, 12))
        lookup_counts = (struct.unpack(">I", h.read_orig(geometry_calls, 4))[0],
                         struct.unpack(">I", h.read_cand(geometry_calls, 4))[0])
        expected_ids = bytes((1, 2, 3, 4, 5, 6, 8, 9, 7))
        expected_pointers = tuple(kitchen_meshes + i * 0x9C for i in (4, 5, 6))
        expected_tables = (h.dol.read(0x800F610C, 64), h.dol.read(0x800F614C, 64))
        assert lookup_counts == (10, 10), f"ten geometry lookups execute in order: {lookup_counts}"
        assert ids == expected_ids, f"geometry IDs are assigned to their fields: {ids.hex()}"
        assert pointers == expected_pointers, "three prop mesh pointers use their resolved IDs"
        assert zero_anim_states == bytes(10), "five animation state counters initialize to zero"
        assert copied_tables == expected_tables, "both 64-byte kitchen animation tables copy from DOL data"
        assert position == expected_position, (
            f"kitchen origin comes from the tenth resolved mesh: pos={position}, "
            f"ids={ids.hex()}, count={lookup_counts}, env="
            f"{struct.unpack('>I', h.read_orig(glob + 0x2D87C, 4))[0]:#x}, "
            f"meshes={struct.unpack('>I', h.read_orig(kitchen_env + 0x2068, 4))[0]:#x}, "
            f"source-record={struct.unpack('>3f', h.read_orig(kitchen_meshes + 10 * 0x9C + 0x40, 12))}"
        )
        assert h.read_orig(kitchen_data + 0xB4, 4) == struct.pack(">I", 1)
        assert h.read_orig(kitchen_data + 0xBC, 4) == bytes(4)
    finally:
        h.original.cpu.mem_write(geometry_lookup, saved_geometry_lookup[0])
        h.candidate.cpu.mem_write(candidate_geometry_lookup, saved_geometry_lookup[1])

    # 19. func_80068190 (0x80068190) — Beach mesh rotation/update.
    beach_data = 0x81960000
    beach_meshes = 0x81965000
    mesh_helper = 0x8007A82C
    rotation_helper = 0x8007A8AC
    helper_stub = bytes.fromhex("4e800020")
    h.write_both(beach_meshes, bytes(4 * 0x9C))
    h.write_both(glob + 0x1E8, struct.pack(">I", beach_meshes))
    saved_beach_helpers = []
    for address in (mesh_helper, rotation_helper):
        saved_beach_helpers.append((
            address,
            bytes(h.original.cpu.mem_read(address, len(helper_stub))),
            bytes(h.candidate.cpu.mem_read(address, len(helper_stub))),
        ))
        h.original.cpu.mem_write(address, helper_stub)
        h.candidate.cpu.mem_write(address, helper_stub)

    beach_service_calls = {"original": [], "candidate": []}
    for label, machine in (("original", h.original), ("candidate", h.candidate)):
        calls = beach_service_calls[label]

        def record_service_call(uc, address, size, user_data, calls=calls):
            if address in (mesh_helper, rotation_helper):
                calls.append(address)

        machine.cpu.hook_add(UC_HOOK_CODE, record_service_call)

    def beach_motion_case(state, timer):
        state_data = bytearray(0x4670)
        state_data[0x4660:0x4663] = bytes((1, 2, 3))
        state_data[0x4668] = state
        struct.pack_into(">I", state_data, 0x3F28, timer)
        struct.pack_into(">H", state_data, 0x3F2C, 0xFF00)
        struct.pack_into(">H", state_data, 0x3F2E, 0xFFF0)
        struct.pack_into(">H", state_data, 0x3F30, 0x1234)
        state_data[0x3F20] = 0
        state_data[0x3F21] = 1
        struct.pack_into(">f", state_data, 0x3F38, 0.0)
        struct.pack_into(">f", state_data, 0x3F3C, 0.0)
        h.write_both(beach_data, bytes(state_data))
        beach_service_calls["original"].clear()
        beach_service_calls["candidate"].clear()
        h.compare("func_80068190", beach_data,
                  mem_ranges=((beach_data, 0x4670),))
        original_calls = beach_service_calls["original"]
        candidate_calls = beach_service_calls["candidate"]
        counts = (original_calls.count(mesh_helper), original_calls.count(rotation_helper))
        candidate_counts = (candidate_calls.count(mesh_helper), candidate_calls.count(rotation_helper))
        assert counts == candidate_counts, (
            f"Beach service calls differ from original: {counts} vs {candidate_counts}")
        if state == 1 and timer == 0:
            expected_mesh_calls = [mesh_helper, mesh_helper, mesh_helper]
            assert original_calls[:3] == candidate_calls[:3] == expected_mesh_calls
        return counts, bytes(h.read_orig(beach_data, 0x4670))

    try:
        for state, timer, expected_calls in (
                (1, 0, (3, 0)), (2, 0, (3, 0)), (2, 1, (3, 2)),
                (3, 180, (3, 1)), (0, 0, (5, 0)), (0, 1, (3, 0)), (4, 0, (3, 0))):
            counts, output = beach_motion_case(state, timer)
            assert counts == expected_calls, (
                f"Beach state {state} timer {timer} selects the expected transform services: {counts}")
            if state == 0 and timer == 0:
                assert output[0x3F2C:0x3F30] == bytes(4)
                assert struct.unpack(">H", output[0x3F30:0x3F32])[0] == (0x1234 + 0x376) & 0xFFFF
                assert struct.unpack(">2f", output[0x3F38:0x3F40]) == (0.0, 0.0)
    finally:
        for address, original_bytes, candidate_bytes in saved_beach_helpers:
            h.original.cpu.mem_write(address, original_bytes)
            h.candidate.cpu.mem_write(address, candidate_bytes)

    # 20. Beach effects and player interaction. Observe the CreateEffect call
    # protocol while the external effect service itself remains a neutral stub.
    beach_effect_data = 0x81970000
    beach_sfx = 0x81976000
    h.write_both(beach_sfx, bytes(0x100))
    h.write_both(glob + 0x2D874, bytes((2,)))
    h.write_both(glob + 0x2D888, struct.pack(">I", beach_sfx))
    beach_effect_calls = {"original": [], "candidate": []}
    for label, machine in (("original", h.original), ("candidate", h.candidate)):
        calls = beach_effect_calls[label]

        def record_beach_effect(uc, address, size, user_data, calls=calls):
            if address == 0x8004DFCC:
                calls.append(uc.reg_read(UC_PPC_REG_0 + 4))

        machine.cpu.hook_add(UC_HOOK_CODE, record_beach_effect)

    def beach_effect_case(state, timer, player_states=(0, 0)):
        data = bytearray(0x4670)
        data[0x4668] = state
        struct.pack_into(">I", data, 0x3F28, timer)
        struct.pack_into(">f", data, 0x4664, 12.5)
        for i in range(8):
            struct.pack_into(">3f", data, 0x4600 + i * 0xC, float(i), 2.0, float(-i))
        h.write_both(beach_effect_data, bytes(data))
        for index, anim_state in enumerate(player_states):
            player = glob + index * 0xB400
            h.write_both(player + 0x8BF8, struct.pack(">3f", 1.0 + index, 3.0, 5.0 + index))
            h.write_both(player + 0x8C60, bytes((anim_state,)))
        beach_effect_calls["original"].clear()
        beach_effect_calls["candidate"].clear()
        h.compare("func_80068674", beach_effect_data,
                  mem_ranges=((beach_effect_data, 0x4670),))
        original = beach_effect_calls["original"]
        candidate = beach_effect_calls["candidate"]
        assert original == candidate, f"Beach effect calls differ: {original} vs {candidate}"
        return original

    for state, timer, player_states, expected_types in (
            (1, 60, (0, 0), []),
            (2, 46, (0, 0), [0x13, 0x23]),
            (2, 60, (0x38, 0x39), [0x13, 0x23, 0x13, 0x13, 0x23, 0x1C, 0x1C]),
            (2, 62, (0, 0), [0x13, 0x23, 0x13]),
            (2, 74, (0, 0), [0x13, 0x23]),
    ):
        actual_types = beach_effect_case(state, timer, player_states)
        assert actual_types == expected_types, (
            f"Beach state {state}, timer {timer} selects the expected effects: {actual_types}")

    # 21. Beach crab event and water-surface animation state machine.
    beach_crab_data = 0x81980000
    crab_update = 0x8007A3D8
    crab_stub = bytes.fromhex("4e800020")
    saved_crab_helper = (
        bytes(h.original.cpu.mem_read(crab_update, len(crab_stub))),
        bytes(h.candidate.cpu.mem_read(crab_update, len(crab_stub))),
    )
    h.original.cpu.mem_write(crab_update, crab_stub)
    h.candidate.cpu.mem_write(crab_update, crab_stub)
    crab_calls = {"original": 0, "candidate": 0}
    for label, machine in (("original", h.original), ("candidate", h.candidate)):
        def record_crab_update(uc, address, size, user_data, label=label):
            if address == crab_update:
                crab_calls[label] += 1
        machine.cpu.hook_add(UC_HOOK_CODE, record_crab_update)

    def beach_crab_case(states, progress, threshold=8, current=3.0, step=60, fps=60):
        data = bytearray(0x7600)
        struct.pack_into(">h", data, 0x2722, step)
        struct.pack_into(">f", data, 0x2724, progress)
        for i, state in enumerate(states):
            crab = i * 0xBFC
            data[crab + 0x3280] = state
            struct.pack_into(">f", data, crab + 0x3270, 1.25 + i)
            struct.pack_into(">f", data, crab + 0x3274, -2.5 - i)
            struct.pack_into(">f", data, crab + 0x3278, 3.75 + i)
            struct.pack_into(">f", data, crab + 0x327C, current)
            struct.pack_into(">f", data, crab + 0x3284, current)
            if state == 1:
                sub = 0x7000 + i * 0x100
                struct.pack_into(">I", data, crab + 0x2728, beach_crab_data + sub)
                data[sub + 0x2D0] = threshold
        h.write_both(beach_crab_data, bytes(data))
        h.write_both(0x800FC960, struct.pack(">I", fps))
        crab_calls["original"] = crab_calls["candidate"] = 0
        h.compare("func_80068A18", beach_crab_data,
                  mem_ranges=((beach_crab_data, 0x7600),))
        assert crab_calls["original"] == crab_calls["candidate"], (
            f"Beach crab helper calls differ: {crab_calls}")
        return bytes(h.read_orig(beach_crab_data, 0x7600)), crab_calls["original"]

    try:
        out, calls = beach_crab_case((0, 0), 0.0)
        assert calls == 0 and out[0x3280] == 0
        out, calls = beach_crab_case((1, 0), 0.0, threshold=8, current=3.0)
        assert calls == 1 and out[0x3280] == 1
        assert struct.unpack(">3f", out[0x3270:0x327C]) == (-1.25, 2.5, -3.75)
        out, calls = beach_crab_case((1, 0), 0.0, threshold=8, current=6.0)
        assert calls == 1 and out[0x3280] == 3
        out, calls = beach_crab_case((2, 0), 0.5, step=60)
        assert calls == 0 and struct.unpack(">f", out[0x2724:0x2728])[0] > 0.5
        out, calls = beach_crab_case((2, 0), 0.5, step=60, fps=30)
        assert calls == 0 and struct.unpack(">f", out[0x2724:0x2728])[0] == 1.5
        out, calls = beach_crab_case((2, 0), 1.5, step=3)
        assert calls == 0 and out[0x3280] == 0
        assert struct.unpack(">f", out[0x2724:0x2728])[0] == 0.0
        out, calls = beach_crab_case((3, 0), 0.0, current=20.0)
        assert calls == 1 and out[0x3280] == 3
        assert abs(struct.unpack(">f", out[0x3284:0x3288])[0] - 19.75) < 1e-6
        out, calls = beach_crab_case((3, 0), 0.0, current=16.5)
        assert calls == 0 and out[0x3280] == 0
    finally:
        h.original.cpu.mem_write(crab_update, saved_crab_helper[0])
        h.candidate.cpu.mem_write(crab_update, saved_crab_helper[1])


def test_batch_36_footfall_effect(h: PlayerHarness):
    name = "MakeFootFallEffect__4CsfxUcUcb"
    player_idx, foot_idx = 1, 1
    player_data = GLOB_BASE + 0x520 + player_idx * 0xB400
    match_state = 0x815E4000
    position = player_data + 0x869C + foot_idx * 12
    effect_calls = {"original": [], "candidate": []}
    hooks = []

    for label, machine in (("original", h.original), ("candidate", h.candidate)):
        def capture(cpu, address, size, user_data, side=label):
            if address == 0x8004DFCC:
                regs = tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(3, 10))
                f1 = cpu.reg_read(UC_PPC_REG_FPR1)
                position_ptr = regs[2]
                effect_position = bytes(cpu.mem_read(position_ptr, 12))
                if STACK - 0x10000 <= position_ptr < STOP:
                    regs = regs[:2] + (0,) + regs[3:]
                effect_calls[side].append((regs, f1, effect_position))
        hooks.append((machine.cpu, machine.cpu.hook_add(UC_HOOK_CODE, capture)))

    def run_case(arena, surface, blocked, use_shadow, foot_xyz,
                 target_xyz=(0.0, 0.0, 0.0), self_flag=0):
        h.write_both(0x801A5B44, struct.pack(">I", GLOB_BASE))
        h.write_both(GLOB_BASE + 0x518, struct.pack(">I", match_state))
        h.write_both(match_state + 0x5BD, bytes((arena,)))
        h.write_both(player_data + 0xB383, bytes((blocked,)))
        h.write_both(0x801A5C28 + player_idx, bytes((surface,)))
        h.write_both(0x81500000 + 0x84, struct.pack(">I", self_flag))
        h.write_both(position, struct.pack(">3f", *foot_xyz))
        target = player_data + 0xAFCC
        h.write_both(target + 8, struct.pack(">f", target_xyz[0]))
        h.write_both(target + 0x10, struct.pack(">f", target_xyz[1]))
        h.write_both(target + 4, struct.pack(">f", 0.0))
        h.write_both(target + 0x0C, struct.pack(">f", 1.0))
        effect_calls["original"].clear()
        effect_calls["candidate"].clear()
        h.compare(name, 0x81500000, player_idx, foot_idx, use_shadow,
                  mem_ranges=((GLOB_BASE, 0x2D520), (0x801A5C28, 8),
                              (0x81500000, 0x100)))
        if effect_calls["original"] != effect_calls["candidate"]:
            raise AssertionError(
                f"footfall effect calls differ: {effect_calls['original']} != "
                f"{effect_calls['candidate']}")
        return list(effect_calls["original"])

    try:
        calls = run_case(4, 4, 0, 0, (4.0, 12.0, 8.0))
        assert len(calls) == 1 and calls[0][0][1] == 0x1A
        assert struct.unpack(">f", h.read_orig(position + 4, 4))[0] == 17.0

        calls = run_case(4, 3, 0, 0, (4.0, 12.0, 8.0))
        assert calls == []
        calls = run_case(4, 4, 9, 0, (4.0, 12.0, 8.0))
        assert calls == []

        calls = run_case(0x0B, 0, 0, 0, (4.0, 12.0, 8.0),
                         target_xyz=(110.0, 102.5))
        assert len(calls) == 1 and calls[0][0][1] == 6

        calls = run_case(0, 0, 0, 0, (4.0, 12.0, 8.0), self_flag=0)
        assert len(calls) == 1 and calls[0][0][1] == 6

        calls = run_case(2, 0, 0, 0, (4.0, 12.0, 8.0))
        assert calls == []

        # Exercise the real shadow projection dependency with one flat original
        # collision triangle and keep the resulting shadow position on the
        # arena-specific surface-effect path.
        env = 0x815C0000
        triangles = GLOB_BASE + 0x5000
        tri = struct.pack(">16f4B", 0.0, 1.0, 0.0, 0.0,
                          -50.0, 0.0, -50.0, -50.0, 0.0, 50.0,
                          50.0, 0.0, 0.0, 0.0, 1.0, 0.0,
                          0, 1, 0, 0)
        h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", env))
        h.write_both(triangles, tri)
        h.write_both(env + 0x2228, struct.pack(">BBBBII", 1, 0, 0, 0, 1, triangles))
        h.write_both(player_data + 0xAFD4, struct.pack(">3f", 0.0, 10.0, 0.0))
        h.write_both(player_data + 0xB824, struct.pack(">f", 10.0))
        h.write_both(player_data + 0xB4F0, struct.pack(">f", 10.0))
        calls = run_case(4, 4, 0, 1, (4.0, 12.0, 8.0))
        assert len(calls) == 1 and calls[0][0][1] == 0x1A
        assert struct.unpack(">f", calls[0][2][4:8])[0] == 5.5

        calls = run_case(0x0B, 0, 0, 1, (4.0, 12.0, 8.0),
                         target_xyz=(130.0, 130.0))
        assert len(calls) == 1 and calls[0][0][1] == 0x33
        assert struct.unpack(">f", calls[0][2][4:8])[0] == 2.5

        calls = run_case(2, 0, 0, 1, (4.0, 12.0, 8.0))
        assert len(calls) == 1 and calls[0][0][1] == 0x33
    finally:
        for cpu, hook in hooks:
            cpu.hook_del(hook)



def main():
    dol_path = ROOT / "baserom.dol"
    elf_path = ROOT / "build/research/player_candidates.elf"
    report_path = ROOT / "build/research/player-verification.json"
    source_hashes = {path: sha256(ROOT / path) for path in VERIFICATION_INPUTS}
    elf_hash = sha256(elf_path)
    dol_sha1 = Dol(dol_path).sha1

    # Mark as in progress
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n", encoding="utf-8")

    dol = Dol(dol_path)

    harness = PlayerHarness(dol, elf_path)
    setup_fixtures(harness)

    test_player_rotation_and_grab(harness)
    test_player_attack_and_anim(harness)
    test_audio_and_collision(harness)
    test_player_hat_and_light(harness)
    test_extended_player_and_facial(harness)
    test_combat_and_stats(harness)
    test_batch_6(harness)
    test_batch_7(harness)
    test_batch_8(harness)
    test_batch_9(harness)
    test_batch_10(harness)
    test_batch_11(harness)
    test_batch_12(harness)
    test_batch_13(harness)
    test_batch_14(harness)
    test_batch_15(harness)
    test_batch_16(harness)
    test_batch_17(harness)
    test_batch_18(harness)
    test_batch_19(harness)
    test_batch_20(harness)
    test_batch_21(harness)
    test_batch_22(harness)
    test_batch_23(harness)
    test_batch_24(harness)
    test_batch_25(harness)
    test_batch_26(harness)
    test_batch_27(harness)
    test_batch_28(harness)
    test_batch_29(harness)
    test_batch_30(harness)
    test_batch_31(harness)
    test_batch_32(harness)
    test_batch_33(harness)
    test_batch_34(harness)
    test_batch_35(harness)
    test_batch_36_footfall_effect(harness)
    test_environment_batch_1(harness)
    test_environment_batch_2(harness)
    test_environment_batch_3(harness)
    test_environment_batch_4(harness)
    test_environment_batch_5(harness)
    test_environment_batch_6(harness)
    test_environment_batch_7(harness)
    test_environment_batch_8(harness)


    clean_calls = {name: count - harness.patched_original_calls[name]
                   for name, count in harness.compared_calls.items()
                   if count > harness.patched_original_calls[name]}
    total_calls = sum(clean_calls.values())
    passed = all(count > 0 for count in harness.compared_calls.values())
    if source_hashes != {path: sha256(ROOT / path) for path in VERIFICATION_INPUTS}:
        raise RuntimeError("A player/environment verification input changed during the run; rerun")
    if sha256(elf_path) != elf_hash or Dol(dol_path).sha1 != dol_sha1:
        raise RuntimeError("The compiled ELF or original DOL changed during verification; rerun")

    report_data = {
        "status": "passed" if passed else "failed",
        "function_count": len(clean_calls),
        "total_calls": total_calls,
        "per_function": clean_calls,
        "all_comparison_calls": harness.compared_calls,
        "patched_original_calls": {name: count for name, count in harness.patched_original_calls.items() if count},
        "functions_with_only_patched_original_calls": sorted(
            name for name, count in harness.compared_calls.items()
            if count and count == harness.patched_original_calls[name]),
        "per_function_addresses": {name: address for name, (address, _) in FUNCTIONS.items()},
        "source_sha256": source_hashes,
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": elf_hash,
        "dol_sha1": dol_sha1,
        "limitations": "Differential fixtures cover listed paths and use controlled service stubs for selected external hardware/audio/render dependencies; untested branches and hardware timing are not established.",
        "report": str(report_path),
    }
    report_path.write_text(json.dumps(report_data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report_data, indent=2))


if __name__ == "__main__":
    import sys
    import traceback
    from verify_frontend_decomp import main as verify_frontend
    failures = []
    def run_suite(label, function):
        try:
            function()
        except Exception:
            traceback.print_exc()
            failures.append(label)
    if '--frontend-only' not in sys.argv and '--engine-only' not in sys.argv:
        def verify_gameplay():
            from build_player_verification import build_player_verification
            from ppc_harness import begin_report
            begin_report(ROOT / "build/research/player-verification.json")
            build_player_verification()
            main()
        run_suite("player/environment", verify_gameplay)
    if '--engine-only' not in sys.argv:
        run_suite("frontend", verify_frontend)
    if '--frontend-only' not in sys.argv and (ROOT / "research/engine_candidates.cpp").exists():
        # Engine proof must not use PlayerMachine's renderer return stubs.
        from verify_engine import main as verify_engine_main
        run_suite("engine", verify_engine_main)
    if failures:
        raise SystemExit("Failed verification suites: " + ", ".join(failures))

