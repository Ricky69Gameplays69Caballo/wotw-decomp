"""Differentially verify small source-backed object field accessors."""
import hashlib
import json
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STACK, PowerPCMachine, UC_PPC_REG_0, UC_PPC_REG_FPR1
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.ppc_const import UC_PPC_REG_13, UC_PPC_REG_PC, UC_PPC_REG_LR, UC_PPC_REG_FPR1
from build_player_verification import build_player_verification

REPORT = ROOT / "build/research/field-accessors-verification.json"
OBJECT = 0x81010000
OBJECT_SIZE = 0x5000
PLAYER_ANIM_OBJECT = 0x81100000
PLAYER_INDEX_OBJECT = 0x81110000
GAME_GLOBAL_OBJECT = 0x81120000
OTHER_PLAYER_OBJECT = 0x81130000
OBJECT_POOL_BASE = 0x81150000
STACK_PRIVATE = (STACK - 0x100, STACK + 0x100)
TABLE_BASE = 0x80243580
TABLE_SIZE = 0x60 * 3

# name: (DOL address, return kind, access kind, field offset, width)
FUNCTIONS = {
    "func_800091B8": (0x800091B8, None, "set_const", 0x01, 1),
    "func_8000F508": (0x8000F508, None, "global_set", 0x801A5B18, 4),
    "func_800CA2D4": (0x800CA2D4, None, "global_list_push", 0x80259DC0, 4),
    "func_800CA2E4": (0x800CA2E4, "gpr", "global_list_pop", 0x80259DC0, 4),
    "func_800CA694": (0x800CA694, None, "global_clear_pair", 0x80259DC8, 4),
    "func_800C78A8": (0x800C78A8, "gpr", "set_const_second_arg", 4, 4),
    "StartRotationToFaceAngle__11CPlayerAnimf": (0x80037E0C, None, "set_float_and_const", 0x8C0, 4),
    "func_800D01B4": (0x800D01B4, None, "set_const", 4, 4),
    "func_800D01C8": (0x800D01C8, None, "set_const", 4, 4),
    "func_800D01DC": (0x800D01DC, None, "set_const", 4, 4),
    "func_800D01F0": (0x800D01F0, None, "set_const", 4, 4),
    "func_800D0144": (0x800D0144, None, "set_const", 4, 4),
    "func_800CA6D8": (0x800CA6D8, None, "global_indexed_pointer", 0x80259DE8, 4),
    "func_800CA6F8": (0x800CA6F8, None, "global_indexed_pointer", 0x80259DEC, 4),
    "func_800CA714": (0x800CA714, None, "global_indexed_pointer", 0x80259DEC, 4),
    "func_800CA734": (0x800CA734, None, "global_indexed_pointer", 0x80259DEC, 4),
    "func_800CA754": (0x800CA754, None, "global_indexed_pointer", 0x80259DEC, 4),
    "func_800CA7A8": (0x800CA7A8, None, "global_indexed_pointer", 0x80259DEC, 4),
    "func_800CA7C4": (0x800CA7C4, None, "global_indexed_pointer", 0x80259DF0, 4),
    "func_800CA7E0": (0x800CA7E0, None, "global_indexed_pointer", 0x80259DF4, 4),
    "func_800CA0C0": (0x800CA0C0, "gpr", "global_table_get", 0x80229E90, 4),
    "func_800C9C24": (0x800C9C24, None, "set_node_fields", 0, 4),
    "func_800CA2B4": (0x800CA2B4, None, "global_list_insert_zero12", 0x80229E90, 4),
    "func_800CEC8C": (0x800CEC8C, "gpr", "indexed_table_get", 0x1C, 4),
    "func_800CEAE8": (0x800CEAE8, None, "indexed_table_clear", 0x00, 4),
    "func_800CEB08": (0x800CEB08, None, "indexed_table_set8_flag10000000", 0x08, 4),
    "func_800CEB30": (0x800CEB30, None, "indexed_table_setC_flag40000000", 0x0C, 4),
    "func_800CEC64": (0x800CEC64, None, "indexed_table_set1C_flag40000000", 0x1C, 4),
    "setGDS__9C2DSpriteP7PSR_GDS": (0x800101B8, None, "set", 0x00, 4),
    "func_800101C0": (0x800101C0, "fpr", "get", 0x10, 4),
    "func_800101C8": (0x800101C8, "fpr", "get", 0x14, 4),
    "func_8001083C": (0x8001083C, None, "set", 0x88, 2),
    "func_80010844": (0x80010844, None, "set", 0x8A, 1),
    "func_8001084C": (0x8001084C, None, "set", 0x7C, 2),
    "func_80010854": (0x80010854, None, "set", 0x84, 4),
    "func_80012AC0": (0x80012AC0, None, "set", 0x8ED, 1),
    "func_80012AC8": (0x80012AC8, "gpr", "get", 0x8ED, 1),
    "func_80012B50": (0x80012B50, None, "set", 0x8EC, 1),
    "func_8002C028": (0x8002C028, None, "set", 0x250, 4),
    "func_800AF424": (0x800AF424, "gpr", "get", 0x32, 2),
    "func_8000A468": (0x8000A468, "gpr", "get", 0x01, 1),
    "func_800103C8": (0x800103C8, None, "set_const", 0x28, 4),
    "func_800123A8": (0x800123A8, None, "set_const", 0x73C, 4),
    "func_8002BD94": (0x8002BD94, None, "set_const", 0x254, 1),
    "ActivateAllObjects__12CEnvironment": (0x8002F64C, None, "set_const", 0x1FF0, 4),
    "StopDirectionalEffectLight__12CPlayerLight": (0x8003E8D4, None, "set_const", 0x28, 4),
    "func_80079E40": (0x80079E40, None, "set_const", 0xB38, 4),
    "func_8000FC34": (0x8000FC34, "gpr", "get_const", 0, 4),
    "func_80085E08": (0x80085E08, "gpr", "get_const", 0, 4),
    "func_800CB980": (0x800CB980, "gpr", "get_const", 0, 4),
    "func_800CC814": (0x800CC814, "gpr", "get_const", 0, 4),
    "func_80009F98": (0x80009F98, "gpr", "get_const", 0, 4),
    "func_80009FA0": (0x80009FA0, "gpr", "get_const", 0, 4),
    "func_8000F518": (0x8000F518, "gpr", "get_const", 0, 4),
    "func_80079634": (0x80079634, "gpr", "get_const", 0, 4),
    "func_8007963C": (0x8007963C, "gpr", "get_const", 0, 4),
    "func_8008005C": (0x8008005C, "gpr", "get_const", 0, 4),
    "func_800B6DAC": (0x800B6DAC, "gpr", "get_const", 0, 4),
    "func_800B6DB8": (0x800B6DB8, "gpr", "get_const", 0, 4),
    "sceSifLoadModule": (0x800C71DC, "gpr", "get_const", 0, 4),
    "func_800C71E8": (0x800C71E8, "gpr", "get_const", 0, 4),
    "func_800087C8": (0x800087C8, None, "global_set", 0x800FC1E0, 4),
    "func_800C7274": (0x800C7274, None, "global_set", 0x80189DF0, 4),
    "func_800C7280": (0x800C7280, None, "global_set", 0x80189DF4, 4),
    "func_800C728C": (0x800C728C, None, "global_set", 0x80189DF8, 4),
    "func_800CAA38": (0x800CAA38, None, "global_set_pair", 0x80259DC8, 4),
    "func_8009E36C": (0x8009E36C, "gpr", "global_get", 0x80259CD8, 2),
    "func_800CAA44": (0x800CAA44, "gpr", "global_get", 0x80259E08, 4),
    "func_800CBE48": (0x800CBE48, "gpr", "global_get", 0x80259E80, 4),
    "func_800CCFF0": (0x800CCFF0, "gpr", "global_get", 0x80259E78, 4),
    "func_800CCFF8": (0x800CCFF8, "gpr", "global_get", 0x80259E7C, 4),
    "func_800CDC5C": (0x800CDC5C, None, "global_set", 0x80259EA0, 4),
    "func_800CDC64": (0x800CDC64, "gpr", "global_get", 0x80259EA0, 4),
    "func_800D0A90": (0x800D0A90, "gpr", "global_get", 0x80259EB8, 4),
    "UseHeldWeapon__12CEnvironmentUc": (0x80031790, "gpr", "get_const_args", 0, 4),
    "TestIncidentalAICollision__10CKitchenSEP10COL_SPHEREP5Vec3F": (0x8006FA88, "gpr", "get_const_args", 0, 4),
    "func_8007BC70": (0x8007BC70, None, "set", 0, 4),
    "func_800D0764": (0x800D0764, None, "global_fset", 0x80259EB0, 4),
    "func_800D076C": (0x800D076C, None, "global_fset", 0x80259EB4, 4),
    "func_800C7CB4": (0x800C7CB4, "gpr", "byte_flag_lookup", 0x800F6CA1, 1),
    "func_800C4C70": (0x800C4C70, "gpr", "global_increment", 0x80259794, 4),
    "func_800C5A78": (0x800C5A78, None, "nullable_shift_set", 0x50, 4),
    "func_800CB160": (0x800CB160, None, "global_compare_set", 0x80259E10, 4),
    "func_800077D4": (0x800077D4, "gpr", "grid_flag_get", 0, 1),
    "func_8000781C": (0x8000781C, "gpr", "grid_flag_get", 1, 1),
    "func_80007838": (0x80007838, "gpr", "grid_flag_get", 7, 1),
    "func_80007854": (0x80007854, "gpr", "grid_flag_get", 2, 1),
    "func_80007870": (0x80007870, "gpr", "grid_flag_get", 3, 1),
    "func_8000788C": (0x8000788C, "gpr", "grid_flag_get", 5, 1),
    "func_800078A8": (0x800078A8, "gpr", "grid_flag_get", 6, 1),
    "func_800078C4": (0x800078C4, "gpr", "grid_flag_get", 4, 1),
    "ResetPowerup__12CPlayerStats": (0x80047E10, None, "reset_powerup", 0x0C, 4),
    "IsCurrentAttackKicking__11CPlayerAnim": (0x80036A04, "gpr", "attack_state_get", 0x7E04, 1),
    "func_80009F80": (0x80009F80, None, "zero_four_words", 0, 4),
    "func_8000916C": (0x8000916C, None, "zero_struct_fields", 0, 4),
    "func_8000A470": (0x8000A470, "gpr", "byte_ge", 0, 1),
    "func_800091CC": (0x800091CC, None, "global_object_init", 0x800FC218, 4),
    "APP_AreWeInGameMode__Fv": (0x8000C6E4, "gpr", "global_mode_test", 0x80194BB9, 1),
    "func_8007C9BC": (0x8007C9BC, None, "nested_counter_inc", 4, 4),
    "func_8007C9D0": (0x8007C9D0, None, "nested_counter_dec", 4, 4),
    "func_80010E74": (0x80010E74, None, "set_float_and_const", 0x74, 4),
    "func_800C2A4C": (0x800C2A4C, None, "global_init_three", 0x8025977C, 4),
    "func_80060864": (0x80060864, None, "positive_countdown", 0x778, 4),
    "func_8004DB2C": (0x8004DB2C, None, "positive_s16_countdown", 0x132, 2),
    "SetCarriedTranslation__13CPlayerObjectP5Vec3F": (0x80045164, None, "copy_vec3", 0x08, 4),
    "func_8004DFB0": (0x8004DFB0, None, "player_slot_clear", 0x78, 4),
    "func_80060324": (0x80060324, None, "indexed_effect_set", 0x92C, 4),
    "func_8005EFF0": (0x8005EFF0, "fpr", "float_table_get", 0x80182D64, 4),
    "HeadswapObject__12CEnvironmentUcUc": (0x80031690, None, "head_swap", 0, 1),
    "func_80010E5C": (0x80010E5C, None, "global_nested_pointer_set", 0x801A5B44, 4),
    "func_800C0D88": (0x800C0D88, "gpr", "global_next_wrap", 0x80259744, 4),
    "func_800C01AC": (0x800C01AC, None, "global_vec3_store", 0x80204504, 4),
    "func_800087B0": (0x800087B0, "gpr", "get_const", 0, 4),
    "SwitchDeadFlamerOn__8CHazardsUc": (0x8002EB00, None, "flamer_switch_dead", 0x19C, 1),
    "func_800814C8": (0x800814C8, "fpr", "float_abs_bits", 0, 4),
    "APP_ResetTempMemHeap__Fv": (0x8000F4B4, None, "global_heap_reset", 0x800FCCA8, 4),
    "func_8007FAB4": (0x8007FAB4, "gpr", "mmio_mask5_or_d0", 0xCC006828, 4),
    "func_8007FACC": (0x8007FACC, "gpr", "mmio_mask5", 0xCC006828, 4),
    "func_80009190": (0x80009190, None, "mask_and_clear", 0x00, 4),
    "func_8000A074": (0x8000A074, None, "object_init_pointer", 0x08, 4),
    "func_8004577C": (0x8004577C, "gpr", "carried_object_test", 0x3E, 1),
    "func_800077F0": (0x800077F0, "gpr", "grid_word_bool_get", 0x50, 4),
    "func_80010660": (0x80010660, None, "copy_four_words", 0x58, 4),
    "GetSpecialAIInfo__10CKitchenSEP21AI_AVOIDANCE_INSTANCEPUc": (0x8006FA64, "gpr", "kitchen_ai_flags", 0x08, 1),
    "IsCarriedObjWeapon__13CPlayerObject": (0x800457A4, "gpr", "carried_weapon_test", 0x3E, 1),
    "IsCarriedObjOtherPlayer__13CPlayerObject": (0x800457D0, "gpr", "carried_other_player_test", 0x3E, 2),
    "func_8002EBCC": (0x8002EBCC, None, "flamer_deactivate", 0x19C, 1),
    "KillAllLevelFlamers__8CHazards": (0x8002E96C, None, "flamer_kill_all", 0x19C, 1),
    "InformGeneratorsOfObjDestruction__12CEnvironmentUc": (0x8002D64C, None, "generator_notify", 0x3E53, 1),
    "func_8002F3EC": (0x8002F3EC, None, "global_fps_timer", 0x800FC960, 4),
    "func_8002F434": (0x8002F434, None, "global_fps_timer_wrapper", 0x800FC960, 4),
    "func_8002E490": (0x8002E490, None, "global_fps_timer_init", 0x800FC960, 4),
    "func_8002D1F4": (0x8002D1F4, None, "generator_order_shuffle", 0x2001, 1),
    "func_8002D2AC": (0x8002D2AC, None, "generator_secondary_shuffle", 0x2016, 1),
    "HowManyAvailableObjects__12CEnvironmentUc": (0x80031ECC, "gpr", "object_pool_count", 0, 1),
    "DeactivateObject__12CEnvironmentUc": (0x80030E00, None, "object_deactivate", 0x3E50, 1),
    "RemoveControlPoint__7CCameraUc": (0x8002B37C, None, "camera_control_point_remove", 0, 1),
    "GetBankForCharacter__6CAudioUc": (0x8007AA0C, "gpr", "audio_bank_lookup", 0x18, 1),
    "StartMusic__6CAudio": (0x8007B054, None, "audio_start_music_probe", 0, 4),
    "StopMusic__6CAudio": (0x8007B080, None, "audio_stop_music_probe", 0x34, 4),
    "Pause__6CAudio": (0x8007ABD0, None, "audio_pause_probe", 0, 4),
    "Unpause__6CAudio": (0x8007AC10, None, "audio_unpause_probe", 0, 4),
    "func_8007B9F8": (0x8007B9F8, None, "audio_event_stop_probe", 0, 4),
    "IsEventActive__6CAudioPv": (0x8007B98C, "gpr", "audio_event_query_probe", 0, 4),
    "func_8007B9B0": (0x8007B9B0, "gpr", "audio_event_query_probe", 0, 4),
    "StopEvent__6CAudioPv": (0x8007B9D4, None, "audio_event_stop_single_probe", 0, 4),
    "func_8007BCC4": (0x8007BCC4, None, "audio_global_stop_probe", 0, 4),
    "func_8007BB74": (0x8007BB74, "gpr", "audio_handle_index_probe", 0, 4),
    "func_8007BC78": (0x8007BC78, None, "audio_stop_handle_probe", 4, 4),
    "StopFeLevelSound__6CAudio": (0x8007ABA0, None, "audio_fe_level_stop_probe", 0x14, 4),
    "func_8007AE9C": (0x8007AE9C, None, "audio_effect_params_probe", 0, 4),
    "func_8007BB14": (0x8007BB14, None, "audio_clear_event_slots_probe", 0, 4),
    "func_8007BAA4": (0x8007BAA4, None, "audio_update_event_slots_probe", 0, 4),
    "func_8007BA30": (0x8007BA30, None, "audio_generate_handle_probe", 4, 4),
    "AUD_GenerateEventFromList": (0x8007B794, "gpr", "audio_generate_event_probe", 0, 4),
    "StartSoundFromBank__6CAudioiUc": (0x8007B8AC, "gpr", "audio_start_sound_bank_probe", 0, 4),
    "StartLevelSound__6CAudioi": (0x8007B7F4, "gpr", "audio_start_level_sound_probe", 0x1F, 1),
    "StartSting__6CAudioUc": (0x8007ADA8, None, "audio_sting_probe", 0, 1),
}
CONSTANT_STORES = {
    "func_800103C8": 0,
    "func_800123A8": 1,
    "func_8002BD94": 4,
    "ActivateAllObjects__12CEnvironment": 1,
    "StopDirectionalEffectLight__12CPlayerLight": 0,
    "func_80079E40": 0,
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_machine(dol, elf, name, use_original_symbols=False):
    address, return_kind, *_ = FUNCTIONS[name]
    machine = PowerPCMachine(dol, {name: (address, return_kind)}, elf=elf,
                             use_original_symbols=use_original_symbols)
    if FUNCTIONS[name][2].startswith("mmio_"):
        machine.cpu.mem_map(0xCC006000, 0x1000)
    writes = []

    def on_write(uc, access, addr, size, value, user_data):
        if OBJECT <= addr < OBJECT + OBJECT_SIZE:
            return
        if TABLE_BASE <= addr < TABLE_BASE + TABLE_SIZE:
            return
        if STACK_PRIVATE[0] <= addr < STACK_PRIVATE[1]:
            return
        writes.append((addr, size, value & ((1 << (size * 8)) - 1)))

    machine.cpu.hook_add(UC_HOOK_MEM_WRITE, on_write)
    if FUNCTIONS[name][2] in ("audio_start_music_probe", "audio_stop_music_probe",
                              "audio_pause_probe", "audio_unpause_probe",
                              "audio_event_stop_probe", "audio_event_query_probe",
                              "audio_event_stop_single_probe", "audio_global_stop_probe",
                              "audio_stop_handle_probe", "audio_fe_level_stop_probe",
                              "audio_effect_params_probe", "audio_clear_event_slots_probe",
                              "audio_update_event_slots_probe", "audio_generate_handle_probe",
                              "audio_generate_event_probe", "audio_start_sound_bank_probe",
                              "audio_start_level_sound_probe", "audio_sting_probe"):
        machine.audio_calls = []
        access = FUNCTIONS[name][2]
        targets = ({0x8007BBB8: "start_music"} if access == "audio_start_music_probe" else
                   {0x800BFACC: "stop_music"} if access == "audio_stop_music_probe" else
                   {0x8007BCE4: "audio_fade", 0x8007CACC: "audio_pause"}
                   if access in ("audio_pause_probe", "audio_unpause_probe") else
                   {0x8007C34C: "audio_event_query"}
                   if access == "audio_event_query_probe" else
                   {0x8007C314: "audio_event_stop"}
                   if access == "audio_event_stop_single_probe" else
                   {0x8007CBB0: "audio_global_stop"}
                   if access == "audio_global_stop_probe" else
                   {0x8007BCE4: "audio_fade", 0x800BFA78: "audio_float_a",
                    0x800BF40C: "audio_float_b"}
                   if access == "audio_effect_params_probe" else
                   {0x800BFB0C: "audio_clear_slot"}
                   if access == "audio_clear_event_slots_probe" else
                   {0x800BF854: "audio_slot_update"}
                   if access == "audio_update_event_slots_probe" else
                   {0x800BF520: "audio_generate_handle"}
                   if access == "audio_generate_handle_probe" else
                   {0x8007BF28: "audio_event_init"}
                   if access == "audio_generate_event_probe" else
                   {0x8007BF28: "audio_event_init"}
                   if access == "audio_start_sound_bank_probe" else
                   {0x8007BF28: "audio_event_init"}
                   if access == "audio_start_level_sound_probe" else
                   {0x8007BBB8: "start_music"}
                   if access == "audio_sting_probe" else
                   {0x800BFACC: "stop_music"}
                   if access == "audio_stop_handle_probe" else
                   {0x8007C314: "audio_event_stop", 0x8007C2F0: "audio_event_free"}
                   if access == "audio_fe_level_stop_probe" else
                   {0x8007C314: "audio_event_stop", 0x8007C2F0: "audio_event_free"})

        def intercept_start(muc, address, size, user_data):
            if address in targets:
                if targets[address] == "start_music":
                    values = tuple(muc.reg_read(UC_PPC_REG_0 + i) for i in (3, 4, 5))
                elif targets[address] == "stop_music":
                    values = (muc.reg_read(UC_PPC_REG_0 + 3),)
                elif targets[address] in ("audio_event_stop", "audio_event_free"):
                    values = (muc.reg_read(UC_PPC_REG_0 + 3),)
                elif targets[address] == "audio_event_query":
                    values = (muc.reg_read(UC_PPC_REG_0 + 3),)
                    muc.reg_write(UC_PPC_REG_0 + 3, machine.audio_probe_return)
                elif targets[address] == "audio_clear_slot":
                    values = (muc.reg_read(UC_PPC_REG_0 + 3), muc.reg_read(UC_PPC_REG_0 + 4))
                elif targets[address] == "audio_slot_update":
                    handle = muc.reg_read(UC_PPC_REG_0 + 3)
                    flag = muc.reg_read(UC_PPC_REG_0 + 4)
                    values = (handle, flag)
                    muc.reg_write(UC_PPC_REG_0 + 3, (handle ^ (flag * 0x01010101)) & 0xFFFFFFFF)
                elif targets[address] == "audio_generate_handle":
                    values = tuple(muc.reg_read(UC_PPC_REG_0 + i) for i in range(3, 8))
                    muc.reg_write(UC_PPC_REG_0 + 3, (values[0] ^ values[1] ^ 0xC0DEC0DE) & 0xFFFFFFFF)
                elif targets[address] == "audio_event_init":
                    handle = muc.reg_read(UC_PPC_REG_0 + 3)
                    event_data = muc.reg_read(UC_PPC_REG_0 + 4)
                    sound_id = muc.reg_read(UC_PPC_REG_0 + 5)
                    event_id, bank = struct.unpack(">II", bytes(muc.mem_read(event_data, 8)))
                    values = (handle, sound_id, event_id, bank)
                elif targets[address] == "audio_generate_event":
                    handle = muc.reg_read(UC_PPC_REG_0 + 3)
                    self_ptr = muc.reg_read(UC_PPC_REG_0 + 4)
                    sound_id = muc.reg_read(UC_PPC_REG_0 + 5)
                    bank = muc.reg_read(UC_PPC_REG_0 + 6)
                    pos = muc.reg_read(UC_PPC_REG_0 + 7)
                    values = (handle, self_ptr, sound_id, bank,
                              bytes(muc.mem_read(pos, 12)))
                elif targets[address] == "audio_global_stop":
                    values = ()
                elif targets[address] in ("audio_fade", "audio_float_a", "audio_float_b"):
                    values = (muc.reg_read(UC_PPC_REG_FPR1),)
                else:
                    values = (muc.reg_read(UC_PPC_REG_0 + 3),)
                trace_address = (0x8007B794 if targets[address] == "audio_generate_event" else address)
                machine.audio_calls.append((trace_address, *values))
                muc.reg_write(UC_PPC_REG_PC, muc.reg_read(UC_PPC_REG_LR))

        machine.cpu.hook_add(UC_HOOK_CODE, intercept_start)
    if (FUNCTIONS[name][2].startswith("global_")
            or FUNCTIONS[name][2] == "set_float_and_const"
            or FUNCTIONS[name][2] == "float_abs_bits"
            or name == "func_800D0144"):
        entry = machine.symbols[name]
        access = FUNCTIONS[name][2]
        machine.initial_fpr1 = None

        def set_small_data_base(uc, address, size, user_data):
            if address == entry:
                if access.startswith("global_") or name == "func_800D0144":
                    uc.reg_write(UC_PPC_REG_13, 0x802613A0)
                if access in ("global_fset", "set_float_and_const", "float_abs_bits") and machine.initial_fpr1 is not None:
                    uc.reg_write(UC_PPC_REG_FPR1, machine.initial_fpr1)

        machine.cpu.hook_add(UC_HOOK_CODE, set_small_data_base)
    return machine, writes


def object_seed(name, trial):
    return bytes(((i * 73 + trial * 29 + len(name)) & 0xFF)
                 for i in range(OBJECT_SIZE))


def run_case(dol_machine, candidate_machine, name, trial, value):
    address, _, kind, offset, width = FUNCTIONS[name]
    seed = bytearray(object_seed(name, trial))
    if kind == "get" and width == 4 and name in ("func_800101C0", "func_800101C8"):
        seed[offset:offset + 4] = struct.pack(">f", value)
        args = (OBJECT,)
    elif kind == "get":
        args = (OBJECT,)
    elif kind == "get_const":
        args = ()
    elif kind == "get_const_args" and name == "UseHeldWeapon__12CEnvironmentUc":
        args = (OBJECT, value)
    elif kind == "get_const_args":
        args = (OBJECT, OBJECT + 0x100, OBJECT + 0x200)
    elif kind == "grid_flag_get":
        args = (OBJECT, trial % 2, trial)
    elif kind == "attack_state_get":
        args = (PLAYER_ANIM_OBJECT,)
    elif kind in ("zero_four_words", "zero_struct_fields", "byte_ge", "positive_countdown", "positive_s16_countdown"):
        args = (OBJECT,)
    elif kind == "copy_vec3":
        args = (OBJECT, OBJECT + 0x100)
    elif kind == "copy_four_words":
        args = (OBJECT, OBJECT + 0x100)
    elif kind == "kitchen_ai_flags":
        args = (OBJECT, OBJECT + 0x100, OBJECT + 0x200)
    elif kind == "player_slot_clear":
        args = (OBJECT, PLAYER_INDEX_OBJECT)
    elif kind == "indexed_effect_set":
        args = (OBJECT, trial, value)
    elif kind == "float_table_get":
        args = (trial, 2 - trial)
    elif kind == "head_swap":
        args = (PLAYER_ANIM_OBJECT, 0x40 + trial, trial)
    elif kind == "global_nested_pointer_set":
        args = (OBJECT,)
    elif kind == "global_next_wrap":
        args = ()
    elif kind == "global_vec3_store":
        args = (OBJECT,)
    elif kind == "float_abs_bits":
        args = ()
    elif kind == "mask_and_clear":
        args = (OBJECT, value & 0xFF)
    elif kind == "object_init_pointer":
        args = (OBJECT,)
    elif kind == "carried_object_test":
        args = (OBJECT,)
    elif kind == "carried_weapon_test":
        args = (OBJECT,)
    elif kind == "carried_other_player_test":
        args = (OBJECT, 0 if trial == 2 else OBJECT + 0x200)
    elif kind == "grid_word_bool_get":
        args = (OBJECT, trial % 2, trial)
    elif kind in ("global_heap_reset", "mmio_mask5_or_d0", "mmio_mask5"):
        args = ()
    elif kind == "flamer_switch_dead":
        args = (OBJECT, trial)
    elif kind == "flamer_deactivate":
        args = (OBJECT, trial)
    elif kind == "flamer_kill_all":
        args = (OBJECT,)
    elif kind == "generator_notify":
        args = (OBJECT, 0)
    elif kind == "generator_order_shuffle":
        args = (OBJECT,)
    elif kind == "generator_secondary_shuffle":
        args = (OBJECT,)
    elif kind == "object_pool_count":
        args = (OBJECT_POOL_BASE, value)
    elif kind == "object_deactivate":
        args = (OBJECT, 0)
    elif kind == "camera_control_point_remove":
        args = (OTHER_PLAYER_OBJECT, value)
    elif kind == "audio_bank_lookup":
        args = (OBJECT, value)
    elif kind == "audio_start_music_probe":
        args = (OBJECT,)
    elif kind == "audio_stop_music_probe":
        args = (OBJECT,)
    elif kind in ("audio_pause_probe", "audio_unpause_probe"):
        args = (OBJECT,)
    elif kind == "audio_event_stop_probe":
        args = (OBJECT, OBJECT + 0x200 + trial * 0x40)
    elif kind in ("audio_event_query_probe", "audio_event_stop_single_probe"):
        args = (OBJECT, OBJECT + 0x200 + trial * 0x40)
    elif kind == "audio_global_stop_probe":
        args = ()
    elif kind == "audio_handle_index_probe":
        args = (OBJECT,)
    elif kind == "audio_stop_handle_probe":
        args = (OBJECT,)
    elif kind == "audio_fe_level_stop_probe":
        args = (OBJECT,)
    elif kind == "audio_effect_params_probe":
        args = (OBJECT,)
    elif kind == "audio_clear_event_slots_probe":
        args = (OBJECT,)
    elif kind == "audio_update_event_slots_probe":
        args = (OBJECT,)
    elif kind == "audio_generate_handle_probe":
        args = (OBJECT, 0x12345678, 0xA5C33C5A)
    elif kind == "audio_generate_event_probe":
        args = (OBJECT + 0x100, OBJECT, value, 0x4A, OBJECT + 0x200)
    elif kind == "audio_start_sound_bank_probe":
        sound_id, bank = value
        args = (OBJECT + 0x100, OBJECT, sound_id, bank)
    elif kind == "audio_start_level_sound_probe":
        sound_id, bank = value
        args = (OBJECT + 0x100, OBJECT, sound_id)
    elif kind == "audio_sting_probe":
        args = (OBJECT, value)
    elif kind == "global_fps_timer":
        args = ((0, 0xFFFF), (1, 0xFFFE), (0, 0xFFFE), (1, 0xFFFF))[trial]
    elif kind == "global_fps_timer_wrapper":
        args = ()
    elif kind == "global_fps_timer_init":
        args = ()
    elif kind in ("nested_counter_inc", "nested_counter_dec"):
        args = (OBJECT,)
    elif kind == "byte_flag_lookup":
        args = (value,)
    elif kind == "nullable_shift_set":
        args = (value, 0x12345678 + trial)
    elif kind == "set_const":
        args = (OBJECT,)
    elif kind == "reset_powerup":
        args = (OBJECT,)
    elif kind == "set_const_second_arg":
        args = (0x13579BDF, OBJECT)
    elif kind == "set_float_and_const":
        args = (OBJECT,)
    elif kind == "global_get":
        args = ()
    elif kind == "global_increment":
        args = ()
    elif kind == "global_compare_set":
        args = (value,)
    elif kind == "global_object_init":
        args = (OBJECT,)
    elif kind == "global_mode_test":
        args = ()
    elif kind == "global_init_three":
        args = ()
    elif kind == "global_set":
        args = (value,)
    elif kind == "global_set_pair":
        args = (value, value ^ 0xA55AA55A)
    elif kind == "global_list_push":
        args = (OBJECT,)
    elif kind == "global_list_insert_zero12":
        args = (OBJECT,)
    elif kind == "global_indexed_pointer":
        args = (OBJECT,)
    elif kind == "global_table_get":
        args = (trial,)
    elif kind.startswith("indexed_table_"):
        args = (OBJECT,) if kind in ("indexed_table_get", "indexed_table_clear") else (OBJECT, value)
    elif kind == "global_list_pop":
        args = ()
    elif kind == "global_clear_pair":
        args = ()
    elif kind == "set_node_fields":
        args = (OBJECT, value, value ^ 0x0F0F0F0F)
    elif kind == "global_fset":
        args = ()
    elif name == "setGDS__9C2DSpriteP7PSR_GDS":
        args = (OBJECT, value)
    else:
        args = (OBJECT, value)

    for machine, _writes in (dol_machine, candidate_machine):
        machine.cpu.mem_write(OBJECT, bytes(seed))
        if kind == "attack_state_get":
            player_seed = bytearray(0x8000)
            player_seed[offset:offset + 1] = bytes((value,))
            machine.cpu.mem_write(PLAYER_ANIM_OBJECT, bytes(player_seed))
        if kind == "byte_ge":
            machine.cpu.mem_write(OBJECT, bytes((value >> 8, value & 0xFF)))
        if kind in ("carried_object_test", "carried_weapon_test"):
            machine.cpu.mem_write(OBJECT + 0x3E, bytes((value >> 8, value & 0xFF)))
        if kind == "carried_other_player_test":
            machine.cpu.mem_write(OBJECT + 0x3E, bytes((value >> 8, value & 0xFF)))
            machine.cpu.mem_write(OBJECT + 0x48, OTHER_PLAYER_OBJECT.to_bytes(4, "big"))
            machine.cpu.mem_write(OBJECT + 0x200, b"\xA5")
            machine.cpu.mem_write(OTHER_PLAYER_OBJECT + 0xB382, bytes((0x31 + trial,)))
        if kind == "grid_word_bool_get":
            word_offset = OBJECT + (trial % 2) * 0x30 + trial * 0x18 + offset
            word_value = (0, 1, 0x80000000)[trial]
            machine.cpu.mem_write(word_offset, word_value.to_bytes(4, "big"))
        if kind in ("flamer_switch_dead", "flamer_deactivate"):
            machine.cpu.mem_write(OBJECT + trial * 0x1A0 + offset, bytes((value & 0xFF,)))
        if kind == "flamer_kill_all":
            machine.cpu.mem_write(OBJECT + 0x16C0, bytes((value & 0xFF,)))
            for i, state in enumerate((2, 3, 4)):
                machine.cpu.mem_write(OBJECT + i * 0x1A0 + offset, bytes((state,)))
                machine.cpu.mem_write(OBJECT + 0x194 + i * 0x1A0,
                                      (0xA5000000 | (i + 1)).to_bytes(4, "big"))
        if kind == "generator_notify":
            object_type = (0, 1, 2, 0, 3, 0)[trial]
            machine.cpu.mem_write(OBJECT + offset, bytes((object_type,)))
            generator_base = 0x1B3C if object_type == 0 else 0x1C54
            count_offset = 0x2000 if object_type == 0 else 0x2001
            count = (3, 3, 1, 0, 3, 3)[trial]
            machine.cpu.mem_write(OBJECT + count_offset, bytes((count,)))
            tracked_entries = ((1, -1, 0), (0, -1, -1), (-1, -1, -1),
                               (-1, -1, -1), (-1, -1, -1), (1, 2, 3))[trial]
            for i in range(count):
                entry = OBJECT + generator_base + i * 0x1C
                machine.cpu.mem_write(entry + 0x1A, bytes((0x70 + i,)))
                machine.cpu.mem_write(entry + 0x1B, bytes((tracked_entries[i] & 0xFF,)))
        if kind == "generator_order_shuffle":
            machine.cpu.mem_write(OBJECT + offset, bytes((value & 0xFF,)))
            for i in range(min(value, 32)):
                machine.cpu.mem_write(OBJECT + 0x2004 + i, bytes((0xE0,)))
        if kind == "generator_secondary_shuffle":
            machine.cpu.mem_write(OBJECT + offset, bytes((value & 0xFF,)))
            for i in range(min(value, 32)):
                machine.cpu.mem_write(OBJECT + 0x2009 + i, bytes((0xD0,)))
        if kind == "object_pool_count":
            for i in range(50):
                obj = OBJECT_POOL_BASE + 0x22AC + i * 0x1BB0
                if trial == 4:
                    obj_type, state = value, 1
                elif trial == 5:
                    obj_type, state = value, 0
                else:
                    obj_type = ((i * 3 + trial) % 4) if trial != 3 else 1
                    state = 0 if (i + trial) % 3 == 0 else ((i % 6) + 1)
                machine.cpu.mem_write(obj + 0x1BA4, bytes((state,)))
                machine.cpu.mem_write(obj + 0x1BA7, bytes((obj_type,)))
        if kind == "object_deactivate":
            machine.cpu.mem_write(OBJECT + offset, b"\x7F")
            machine.cpu.mem_write(OBJECT + 0x3E53, b"\x03")
            machine.cpu.mem_write(OBJECT + 0x3E5A, bytes((value & 0xFF,)))
            machine.cpu.mem_write(0x801A5B44, GAME_GLOBAL_OBJECT.to_bytes(4, "big"))
            machine.cpu.mem_write(GAME_GLOBAL_OBJECT + 0x2D878,
                                  OTHER_PLAYER_OBJECT.to_bytes(4, "big"))
            camera_seed = bytearray(0x400)
            camera_seed[0x244] = 3
            camera_seed[0x245] = 2
            if value != 0xC7:
                camera_seed[value * 0x28 + 0x25] = 2
            machine.cpu.mem_write(OTHER_PLAYER_OBJECT, bytes(camera_seed))
        if kind == "audio_stop_music_probe":
            machine.cpu.mem_write(OBJECT + offset, (value & 0xFFFFFFFF).to_bytes(4, "big"))
        if kind == "audio_stop_handle_probe":
            machine.cpu.mem_write(OBJECT + offset, (value & 0xFFFFFFFF).to_bytes(4, "big"))
        if kind == "audio_fe_level_stop_probe":
            machine.cpu.mem_write(OBJECT + offset, (value & 0xFFFFFFFF).to_bytes(4, "big"))
        if kind == "audio_effect_params_probe":
            first, second = value
            machine.cpu.mem_write(OBJECT, struct.pack(">f", first) + struct.pack(">f", second))
        if kind == "audio_clear_event_slots_probe":
            for i in range(4):
                handle = (0x11000000 + i) if value & (1 << i) else 0
                flags = 0xA0 + i
                machine.cpu.mem_write(OBJECT + 4 + i * 8, handle.to_bytes(4, "big"))
                machine.cpu.mem_write(OBJECT + 8 + i * 8, flags.to_bytes(4, "big"))
        if kind == "audio_update_event_slots_probe":
            for i in range(4):
                handle = (0x22000000 + i) if value & (1 << i) else 0
                state = 0xB0 + i
                machine.cpu.mem_write(OBJECT + 4 + i * 8, handle.to_bytes(4, "big"))
                machine.cpu.mem_write(OBJECT + 8 + i * 8, state.to_bytes(4, "big"))
        if kind == "audio_generate_handle_probe":
            for i in range(4):
                handle = (0x33000000 + i) if value & (1 << i) else 0
                machine.cpu.mem_write(OBJECT + 4 + i * 8, handle.to_bytes(4, "big"))
                machine.cpu.mem_write(OBJECT + 8 + i * 8, (0xC0 + i).to_bytes(4, "big"))
            machine.cpu.mem_write(OBJECT + 0x2C, (0x10203040 + trial).to_bytes(4, "big"))
        if kind == "audio_start_sound_bank_probe":
            machine.cpu.mem_write(OBJECT + 0x100, bytes.fromhex("a1b2c3d4e5f60718"))
        if kind == "audio_start_level_sound_probe":
            sound_id, bank = value
            machine.cpu.mem_write(OBJECT + 0x100, bytes.fromhex("a1b2c3d4e5f60718"))
            machine.cpu.mem_write(OBJECT + offset, bytes((bank & 0xFF,)))
        if kind == "camera_control_point_remove":
            camera_seed = bytearray(0x400)
            camera_seed[0x244] = 5
            camera_seed[0x245] = 4
            if value != 0xC7:
                camera_seed[value * 0x28 + 0x25] = (2, 0, 3, 1)[trial % 4]
            machine.cpu.mem_write(OTHER_PLAYER_OBJECT, bytes(camera_seed))
        if kind == "audio_bank_lookup":
            counts = (0, 1, 4, 24, 4)
            bases = (10, 10, 0xFE, 32, 4)
            count, base = counts[trial], bases[trial]
            machine.cpu.mem_write(OBJECT + 0x20, bytes((count,)))
            machine.cpu.mem_write(OBJECT + 0x21, bytes((base,)))
            ids = bytearray((0x80 + i) & 0xFF for i in range(24))
            if trial == 1:
                ids[0] = value
            elif trial == 2:
                ids[:4] = bytes((2, value, 4, value))
            elif trial == 3:
                ids[:24] = bytes(range(24))
            machine.cpu.mem_write(OBJECT + offset, bytes(ids))
        if kind == "audio_handle_index_probe":
            for i in range(4):
                handle = 0xA5000000 + i
                if value != 4 and i == value:
                    handle = 0
                machine.cpu.mem_write(OBJECT + 4 + i * 8, handle.to_bytes(4, "big"))
        if kind == "positive_countdown":
            machine.cpu.mem_write(OBJECT + offset, (value & 0xFFFFFFFF).to_bytes(4, "big"))
        if kind == "positive_s16_countdown":
            machine.cpu.mem_write(OBJECT + offset, (value & 0xFFFF).to_bytes(2, "big"))
        if kind == "copy_vec3":
            vec = struct.pack(">fff", trial + 0.25, -trial - 1.5, trial * 2.0 + 0.75)
            machine.cpu.mem_write(OBJECT + 0x100, vec)
        if kind == "copy_four_words":
            words = bytes(((i * 43 + trial * 67 + 11) & 0xFF) for i in range(16))
            machine.cpu.mem_write(OBJECT + 0x100, words)
        if kind == "kitchen_ai_flags":
            machine.cpu.mem_write(OBJECT + offset, bytes((value & 0xFF,)))
            machine.cpu.mem_write(OBJECT + 0x200, bytes((0xA0 + trial,)))
        if kind == "player_slot_clear":
            player_index_seed = bytearray(0xB400)
            player_index_seed[0xB382] = value & 0xFF
            machine.cpu.mem_write(PLAYER_INDEX_OBJECT, bytes(player_index_seed))
        if kind == "float_table_get":
            table = b"".join(struct.pack(">f", (i - 7) * 1.375 + 0.25) for i in range(32))
            machine.cpu.mem_write(offset, table)
        if kind == "head_swap":
            machine.cpu.mem_write(PLAYER_ANIM_OBJECT, bytes(0x8000))
        if kind == "global_nested_pointer_set":
            machine.cpu.mem_write(offset, GAME_GLOBAL_OBJECT.to_bytes(4, "big"))
            machine.cpu.mem_write(GAME_GLOBAL_OBJECT + 0x514,
                                  (GAME_GLOBAL_OBJECT + 0x1000).to_bytes(4, "big"))
        if kind == "global_vec3_store":
            vector = struct.pack(">fff", trial + 0.5, -trial - 0.75, trial * 1.25 + 2.0)
            machine.cpu.mem_write(OBJECT, vector)
        if kind == "mask_and_clear":
            machine.cpu.mem_write(OBJECT, bytes(((i * 31 + trial * 17) & 0xFF) for i in range(16)))
        if kind.startswith("mmio_"):
            machine.cpu.mem_write(offset, value.to_bytes(4, "big"))
        if kind in ("nested_counter_inc", "nested_counter_dec"):
            machine.cpu.mem_write(OBJECT + 4, (OBJECT + 0x100).to_bytes(4, "big"))
            machine.cpu.mem_write(OBJECT + 0x104, value.to_bytes(4, "big"))
        if kind == "byte_flag_lookup":
            machine.cpu.mem_write(offset, bytes((1, 0, 1)))
        if kind.startswith("indexed_table_"):
            machine.cpu.mem_write(OBJECT + 0x18, trial.to_bytes(4, "big"))
            table_seed = bytes(((i * 37 + trial * 19 + len(name)) & 0xFF)
                               for i in range(TABLE_SIZE))
            machine.cpu.mem_write(TABLE_BASE, table_seed)
        if kind.startswith("global_"):
            span = width * 2 + 4 if kind in ("global_set_pair", "global_clear_pair") else width
            global_seed = object_seed(name + "global", trial)[:span]
            if kind == "global_list_pop":
                head = 0 if trial == 0 else OBJECT
                global_seed = head.to_bytes(4, "big")
                if head:
                    next_node = 0 if trial == 2 else OBJECT + 0x100
                    machine.cpu.mem_write(OBJECT + 8, next_node.to_bytes(4, "big"))
            elif kind == "global_indexed_pointer":
                global_seed = value.to_bytes(4, "big")
            elif kind == "global_table_get":
                global_seed = object_seed(name + "table", trial)[:12]
                machine.cpu.mem_write(offset, global_seed)
            elif kind == "global_list_insert_zero12":
                global_seed = (OBJECT + 0x180).to_bytes(4, "big")
            elif kind == "global_increment":
                global_seed = ((trial * 0x7FFFFFFF + 0xFFFFFFFF) & 0xFFFFFFFF).to_bytes(4, "big")
            elif kind == "global_compare_set":
                global_seed = ([0x13579BDF, 0x11111111, 0][trial]).to_bytes(4, "big")
            elif kind == "global_mode_test":
                global_seed = bytes((value,))
            elif kind == "global_init_three":
                global_seed = b"\x12\x34\x56\x78"
            elif kind == "global_nested_pointer_set":
                global_seed = GAME_GLOBAL_OBJECT.to_bytes(4, "big")
            elif kind == "global_next_wrap":
                global_seed = value.to_bytes(4, "big")
            elif kind == "global_heap_reset":
                global_seed = b"\x12\x34\x56\x78"
            elif kind in ("global_fps_timer", "global_fps_timer_wrapper"):
                global_seed = (60).to_bytes(4, "big")
            elif kind == "global_fps_timer_init":
                global_seed = (value & 0xFFFFFFFF).to_bytes(4, "big")
            machine.cpu.mem_write(offset, global_seed)
            if kind == "global_init_three":
                machine.cpu.mem_write(offset - 0x0C, b"\xAA\xBB\xCC\xDD")
                machine.cpu.mem_write(offset + 4, b"\xEE\xFF\x11\x22")
    if kind in ("global_fset", "set_float_and_const", "float_abs_bits"):
        fpr_bits = struct.unpack(">Q", struct.pack(">d", value))[0]
        dol_machine[0].initial_fpr1 = fpr_bits
        candidate_machine[0].initial_fpr1 = fpr_bits
    if kind in ("audio_start_music_probe", "audio_stop_music_probe", "audio_pause_probe",
                "audio_unpause_probe", "audio_event_stop_probe",
                "audio_event_query_probe", "audio_event_stop_single_probe",
                "audio_global_stop_probe", "audio_stop_handle_probe",
                "audio_fe_level_stop_probe", "audio_effect_params_probe",
                "audio_clear_event_slots_probe", "audio_update_event_slots_probe",
                "audio_generate_handle_probe", "audio_generate_event_probe",
                "audio_start_sound_bank_probe", "audio_start_level_sound_probe",
                "audio_sting_probe"):
        dol_machine[0].audio_calls.clear()
        candidate_machine[0].audio_calls.clear()
    if kind == "audio_event_query_probe":
        dol_machine[0].audio_probe_return = value & 0xFFFFFFFF
        candidate_machine[0].audio_probe_return = value & 0xFFFFFFFF
    dol_result = dol_machine[0].call(name, *args)
    candidate_result = candidate_machine[0].call(name, *args)
    dol_object = bytes(dol_machine[0].cpu.mem_read(OBJECT, OBJECT_SIZE))
    candidate_object = bytes(candidate_machine[0].cpu.mem_read(OBJECT, OBJECT_SIZE))
    if kind.startswith("indexed_table_"):
        dol_table = bytes(dol_machine[0].cpu.mem_read(TABLE_BASE, TABLE_SIZE))
        candidate_table = bytes(candidate_machine[0].cpu.mem_read(TABLE_BASE, TABLE_SIZE))
        if dol_table != candidate_table:
            first = next(i for i, pair in enumerate(zip(dol_table, candidate_table)) if pair[0] != pair[1])
            raise AssertionError(f"{name} trial {trial}: table differs at +{first:#x}")
    if kind.startswith("global_"):
        span = (12 if kind == "global_table_get" else
                width * 2 + 4 if kind in ("global_set_pair", "global_clear_pair") else width)
        dol_global = bytes(dol_machine[0].cpu.mem_read(offset, span))
        candidate_global = bytes(candidate_machine[0].cpu.mem_read(offset, span))
        if dol_global != candidate_global:
            raise AssertionError(f"{name} trial {trial}: global bytes differ")
        if kind == "global_init_three":
            for global_address in (offset - 0x0C, offset, offset + 4):
                dol_value = bytes(dol_machine[0].cpu.mem_read(global_address, 4))
                candidate_value = bytes(candidate_machine[0].cpu.mem_read(global_address, 4))
                if dol_value != candidate_value:
                    raise AssertionError(f"{name} trial {trial}: global at {global_address:#x} differs")
        if kind == "global_vec3_store":
            dol_value = bytes(dol_machine[0].cpu.mem_read(offset, 12))
            candidate_value = bytes(candidate_machine[0].cpu.mem_read(offset, 12))
            if dol_value != candidate_value:
                raise AssertionError(f"{name} trial {trial}: stored global vector differs")
    if kind == "head_swap":
        target = PLAYER_ANIM_OBJECT + 0x3E50 + trial * 0x1BB0
        dol_target = bytes(dol_machine[0].cpu.mem_read(target, 2))
        candidate_target = bytes(candidate_machine[0].cpu.mem_read(target, 2))
        if dol_target != candidate_target:
            raise AssertionError(f"{name} trial {trial}: selected head-swap record differs")
    if kind == "global_nested_pointer_set":
        dol_target = bytes(dol_machine[0].cpu.mem_read(OBJECT + 0x80, 4))
        candidate_target = bytes(candidate_machine[0].cpu.mem_read(OBJECT + 0x80, 4))
        if dol_target != candidate_target:
            raise AssertionError(f"{name} trial {trial}: nested pointer differs")
    if kind in ("global_fps_timer", "global_fps_timer_wrapper", "global_fps_timer_init"):
        target = 0x801A5C18
        dol_timer = bytes(dol_machine[0].cpu.mem_read(target, 6))
        candidate_timer = bytes(candidate_machine[0].cpu.mem_read(target, 6))
        if dol_timer != candidate_timer:
            raise AssertionError(f"{name} trial {trial}: timer globals differ")
    if kind in ("generator_order_shuffle", "generator_secondary_shuffle"):
        for address, size, label in ((0x80192480, 624 * 4, "RNG state"),
                                     (0x800FB5C0, 4, "RNG index")):
            dol_rng = bytes(dol_machine[0].cpu.mem_read(address, size))
            candidate_rng = bytes(candidate_machine[0].cpu.mem_read(address, size))
            if dol_rng != candidate_rng:
                raise AssertionError(f"{name} trial {trial}: {label} differs")
    if kind.startswith("mmio_"):
        dol_register = bytes(dol_machine[0].cpu.mem_read(offset, 4))
        candidate_register = bytes(candidate_machine[0].cpu.mem_read(offset, 4))
        if dol_register != candidate_register:
            raise AssertionError(f"{name} trial {trial}: MMIO register differs")
    if kind == "carried_other_player_test":
        dol_index = bytes(dol_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT + 0xB382, 1))
        candidate_index = bytes(candidate_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT + 0xB382, 1))
        if dol_index != candidate_index:
            raise AssertionError(f"{name} trial {trial}: carried player index differs")
    if kind == "object_deactivate":
        dol_camera = bytes(dol_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT, 0x400))
        candidate_camera = bytes(candidate_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT, 0x400))
        if dol_camera != candidate_camera:
            first = next(i for i, pair in enumerate(zip(dol_camera, candidate_camera)) if pair[0] != pair[1])
            raise AssertionError(f"{name} trial {trial}: camera differs at +{first:#x}")
    if kind == "camera_control_point_remove":
        dol_camera = bytes(dol_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT, 0x400))
        candidate_camera = bytes(candidate_machine[0].cpu.mem_read(OTHER_PLAYER_OBJECT, 0x400))
        if dol_camera != candidate_camera:
            first = next(i for i, pair in enumerate(zip(dol_camera, candidate_camera)) if pair[0] != pair[1])
            raise AssertionError(f"{name} trial {trial}: camera differs at +{first:#x}")
    if kind == "audio_start_music_probe":
        expected_call = [(0x8007BBB8, OBJECT + 0x30, 1, 0)]
        if dol_machine[0].audio_calls != expected_call:
            raise AssertionError(f"{name} trial {trial}: original target/arguments {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_call:
            raise AssertionError(f"{name} trial {trial}: candidate target/arguments {candidate_machine[0].audio_calls!r}")
    if kind == "audio_stop_music_probe":
        expected_calls = [(0x800BFACC, value & 0xFFFFFFFF)] * (4 if value != 0 else 0)
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original target/arguments {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate target/arguments {candidate_machine[0].audio_calls!r}")
    if kind in ("audio_pause_probe", "audio_unpause_probe"):
        dol_calls = dol_machine[0].audio_calls
        candidate_calls = candidate_machine[0].audio_calls
        expected_addresses = [0x8007BCE4, 0x8007CACC, 0x8007BCE4]
        if [entry[0] for entry in dol_calls] != expected_addresses:
            raise AssertionError(f"{name} trial {trial}: original call order {dol_calls!r}")
        if [entry[0] for entry in candidate_calls] != expected_addresses:
            raise AssertionError(f"{name} trial {trial}: candidate call order {candidate_calls!r}")
        if dol_calls != candidate_calls:
            raise AssertionError(f"{name} trial {trial}: audio service arguments differ")
        expected_pause = 1 if kind == "audio_pause_probe" else 0
        if dol_calls[1][1] != expected_pause:
            raise AssertionError(f"{name} trial {trial}: pause state {dol_calls[1][1]} != {expected_pause}")
        if dol_calls[0][1] != dol_calls[2][1]:
            raise AssertionError(f"{name} trial {trial}: fade service values differ around state change")
    if kind == "audio_event_stop_probe":
        expected_calls = [(0x8007C314, OBJECT + 0x200 + trial * 0x40),
                          (0x8007C2F0, OBJECT + 0x200 + trial * 0x40)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_event_query_probe":
        expected_calls = [(0x8007C34C, OBJECT + 0x200 + trial * 0x40)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
        if dol_result != (value & 0xFFFFFFFF):
            raise AssertionError(f"{name} trial {trial}: helper return {dol_result!r}")
    if kind == "audio_event_stop_single_probe":
        expected_calls = [(0x8007C314, OBJECT + 0x200 + trial * 0x40)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_global_stop_probe":
        expected_calls = [(0x8007CBB0,)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_handle_index_probe":
        expected = 0xFFFFFFFF if value == 4 else value
        if dol_result != expected or candidate_result != expected:
            raise AssertionError(f"{name} trial {trial}: expected slot {expected:#x}, got {dol_result!r}/{candidate_result!r}")
    if kind == "audio_stop_handle_probe":
        expected_calls = [(0x800BFACC, value & 0xFFFFFFFF)] * (4 if value != 0 else 0)
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_fe_level_stop_probe":
        expected_calls = ([(0x8007C314, OBJECT + 0x60),
                           (0x8007C2F0, OBJECT + 0x60)]
                          if value != 0 else [])
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_effect_params_probe":
        expected_addresses = [0x8007BCE4, 0x800BFA78, 0x800BF40C]
        dol_calls = dol_machine[0].audio_calls
        candidate_calls = candidate_machine[0].audio_calls
        if [call[0] for call in dol_calls] != expected_addresses:
            raise AssertionError(f"{name} trial {trial}: original call order {dol_calls!r}")
        if candidate_calls != dol_calls:
            raise AssertionError(f"{name} trial {trial}: candidate call sequence/arguments {candidate_calls!r} != {dol_calls!r}")
    if kind == "audio_clear_event_slots_probe":
        expected_calls = [(0x800BFB0C, 0x11000000 + i, 0x8000F504)
                          for i in range(4) if value & (1 << i)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_update_event_slots_probe":
        expected_calls = [(0x800BF854, 0x22000000 + i, int(i == 0))
                          for i in range(4) if value & (1 << i)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_generate_handle_probe":
        expected_calls = [(0x800BF520, 0x12345678, 0xA5C33C5A,
                           0x8000C534, 0x8000C498, 0x8000F4C8)]
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if kind == "audio_generate_event_probe":
        expected_calls = ([(0x8007BF28, OBJECT + 0x100, value & 0xFFFFFFFF,
                            value & 0xFFFFFFFF, 0x4A)]
                          if value <= 0x31 else [])
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
        if dol_result != OBJECT + 0x100 or candidate_result != OBJECT + 0x100:
            raise AssertionError(f"{name} trial {trial}: returned handle pointer differs")
    if kind == "audio_start_sound_bank_probe":
        sound_id, bank = value
        expected_calls = ([] if bank == 0xC7 or sound_id > 0x31 else
                          [(0x8007BF28, OBJECT + 0x100, sound_id & 0xFFFFFFFF,
                            sound_id & 0xFFFFFFFF, bank & 0xFFFFFFFF)])
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
        if dol_result != OBJECT + 0x100 or candidate_result != OBJECT + 0x100:
            raise AssertionError(f"{name} trial {trial}: returned handle pointer differs")
    if kind == "audio_start_level_sound_probe":
        sound_id, bank = value
        expected_calls = ([] if sound_id == 0x3E6 or bank == 0xC7 or sound_id > 0x31 else
                          [(0x8007BF28, OBJECT + 0x100, sound_id & 0xFFFFFFFF,
                            sound_id & 0xFFFFFFFF, bank & 0xFF)])
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
        if dol_result != OBJECT + 0x100 or candidate_result != OBJECT + 0x100:
            raise AssertionError(f"{name} trial {trial}: returned handle pointer differs")
    if kind == "audio_sting_probe":
        expected_calls = ([(0x8007BBB8, OBJECT + 0x30, 1, value)]
                          if value in (1, 2) else [])
        if dol_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: original calls {dol_machine[0].audio_calls!r}")
        if candidate_machine[0].audio_calls != expected_calls:
            raise AssertionError(f"{name} trial {trial}: candidate calls {candidate_machine[0].audio_calls!r}")
    if dol_result != candidate_result:
        raise AssertionError(f"{name} trial {trial}: return {dol_result!r} != {candidate_result!r}")
    if dol_object != candidate_object:
        first = next(i for i, pair in enumerate(zip(dol_object, candidate_object)) if pair[0] != pair[1])
        raise AssertionError(f"{name} trial {trial}: object differs at +{first:#x}")
    if dol_machine[1] != candidate_machine[1]:
        raise AssertionError(f"{name} trial {trial}: non-object writes differ")
    for register in range(14, 32):
        reg = UC_PPC_REG_0 + register
        if dol_machine[0].cpu.reg_read(reg) != candidate_machine[0].cpu.reg_read(reg):
            raise AssertionError(f"{name} trial {trial}: preserved r{register} differs")
    if dol_machine[0].cpu.reg_read(UC_PPC_REG_0 + 1) != candidate_machine[0].cpu.reg_read(UC_PPC_REG_0 + 1):
        raise AssertionError(f"{name} trial {trial}: stack pointer differs")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol = Dol(ROOT / "baserom.dol")
    inventory = json.loads((ROOT / "research/FULL_GAME_PROGRESS.json").read_text())
    rows = {row["name"]: row for row in inventory["functions"]}
    per_function = {}
    for name, (address, _kind, access, offset, width) in FUNCTIONS.items():
        row = rows.get(name)
        if not row or row["status"] not in ("RECONSTRUCTED_UNVERIFIED", "RECONSTRUCTED_VERIFIED") \
                or row["address"] != address:
            raise RuntimeError(f"{name} is not a source-backed candidate at {address:#x}")
        if len(dol.read(address, row["size"])) != row["size"]:
            raise RuntimeError(f"{name} has an invalid DOL span")
        left = make_machine(dol, elf, name, use_original_symbols=True)
        right = make_machine(dol, elf, name)
        if access == "get_const":
            test_values = [None]
        elif access in ("global_fset", "set_float_and_const"):
            test_values = [1.5, -2.25, 123.125]
        elif access == "global_indexed_pointer":
            test_values = [0, 1, 7]
        elif access == "global_table_get":
            test_values = [0, 1, 2]
        elif access.startswith("indexed_table_"):
            test_values = [0x12345678, 0xA5C33C5A, 0xFEDCBA98]
        elif access in ("byte_flag_lookup", "global_increment"):
            test_values = [0, 1, 2]
        elif access == "nullable_shift_set":
            test_values = [OBJECT, 0, OBJECT]
        elif access == "global_compare_set":
            test_values = [0x13579BDF, 0xA5C33C5A, 0]
        elif access == "global_mode_test":
            test_values = [6, 7, 8]
        elif access == "global_init_three":
            test_values = [0, 1, 2]
        elif access == "global_next_wrap":
            test_values = [0x1E, 0x1F, 0xFFFFFFFF]
        elif access == "global_vec3_store":
            test_values = [0, 1, 2]
        elif access == "flamer_switch_dead":
            test_values = [5, 4, 0]
        elif access == "flamer_deactivate":
            test_values = [0, 2, 5, 0xFF]
        elif access == "flamer_kill_all":
            test_values = [0, 1, 3]
        elif access == "generator_notify":
            test_values = [0, 1, 2, 3, 4, 5]
        elif access == "generator_order_shuffle":
            test_values = [0, 1, 2, 5]
        elif access == "generator_secondary_shuffle":
            test_values = [0, 2, 5]
        elif access == "object_pool_count":
            test_values = [0, 1, 2, 0xFF, 0x7F, 1]
        elif access == "object_deactivate":
            test_values = [0, 1, 3, 0xC7]
        elif access == "camera_control_point_remove":
            test_values = [0, 1, 2, 0xC7, 3]
        elif access == "audio_bank_lookup":
            test_values = [5, 7, 9, 23, 0xAA]
        elif access == "audio_start_music_probe":
            test_values = [0, 1, 2]
        elif access == "audio_stop_music_probe":
            test_values = [0, 1, 0xA5C33C5A]
        elif access in ("audio_pause_probe", "audio_unpause_probe"):
            test_values = [0, 1, 2]
        elif access == "audio_event_stop_probe":
            test_values = [0, 1, 2]
        elif access == "audio_event_query_probe":
            test_values = [0, 1, 0xA5C33C5A]
        elif access == "audio_event_stop_single_probe":
            test_values = [0, 1, 2]
        elif access == "audio_global_stop_probe":
            test_values = [None]
        elif access == "audio_handle_index_probe":
            test_values = [0, 2, 4]
        elif access == "audio_stop_handle_probe":
            test_values = [0, 1, 0xA5C33C5A]
        elif access == "audio_fe_level_stop_probe":
            test_values = [0, 1, 0xA5C33C5A]
        elif access == "audio_effect_params_probe":
            test_values = [(-1.25, 0.0), (2.5, -3.75), (0.0, 123.25)]
        elif access == "audio_clear_event_slots_probe":
            test_values = [0, 1, 5, 15]
        elif access == "audio_update_event_slots_probe":
            test_values = [0, 1, 5, 15]
        elif access == "audio_generate_handle_probe":
            test_values = [0, 5, 15]
        elif access == "audio_generate_event_probe":
            test_values = [0, 0x31, 0x32, -1]
        elif access == "audio_start_sound_bank_probe":
            test_values = [(0x10, 0xC7), (0x10, 0), (0x31, 7), (-1, 3)]
        elif access == "audio_start_level_sound_probe":
            test_values = [(0x3E6, 7), (0x10, 0xC7), (0x10, 7), (0x32, 4), (-1, 3)]
        elif access == "audio_sting_probe":
            test_values = [0, 1, 2, 3, 0xFF]
        elif access == "global_fps_timer":
            test_values = [0, 1, 2, 3]
        elif access == "global_fps_timer_wrapper":
            test_values = [0, 1, 2]
        elif access == "global_fps_timer_init":
            test_values = [0, 1, 30, 60, 144]
        elif access == "float_abs_bits":
            test_values = [-1.5, -0.0, 3.25]
        elif access == "global_heap_reset":
            test_values = [0, 1, 2]
        elif access.startswith("mmio_"):
            test_values = [0xFFFFFFFF, 0x12345678, 0x00000002]
        elif access == "mask_and_clear":
            test_values = [0, 0x55, 0xFF]
        elif access == "object_init_pointer":
            test_values = [0, 1, 2]
        elif access == "carried_object_test":
            test_values = [0x6201, 0x6300, 0x6202]
        elif access == "carried_weapon_test":
            test_values = [0x6202, 0x6204, 0x6205, 0x6303]
        elif access == "carried_other_player_test":
            test_values = [0xC763, 0x6363, 0xC763, 0xC763]
        elif access == "grid_word_bool_get":
            test_values = [0, 1, 2]
        elif access in ("copy_four_words", "kitchen_ai_flags"):
            test_values = [1, 2, 3]
        elif access == "positive_countdown":
            test_values = [0, 1, 0xFFFFFFFF]
        elif access == "positive_s16_countdown":
            test_values = [0, 1, 0xFFFF]
        elif access == "copy_vec3":
            test_values = [0, 1, 2]
        elif access == "player_slot_clear":
            test_values = [0, 1, 5]
        elif access == "indexed_effect_set":
            test_values = [0x12, 0xA5, 0xFE]
        elif access == "float_table_get":
            test_values = [0, 1, 2]
        elif access in ("head_swap", "global_nested_pointer_set"):
            test_values = [0, 1, 2]
        elif access in ("nested_counter_inc", "nested_counter_dec"):
            test_values = [0, 1, 0xFFFFFFFF]
        elif access == "grid_flag_get":
            test_values = [0, 1, 2]
        elif access == "reset_powerup":
            test_values = [0x12345678, 0xA5C33C5A, 0xFEDCBA98]
        elif access == "attack_state_get":
            test_values = [2, 4, 6]
        elif access in ("zero_four_words", "zero_struct_fields"):
            test_values = [0x12345678, 0xA5C33C5A, 0xFEDCBA98]
        elif access == "byte_ge":
            test_values = [0x0100, 0x0001, 0x0505]
        elif name in ("func_800101C0", "func_800101C8"):
            test_values = [1.5, -2.25, 123.125]
        else:
            test_values = [0x12345678, 0xA5C33C5A, 0xFEDCBA98]
        for trial, value in enumerate(test_values):
            run_case(left, right, name, trial, value)
            # Each emulator accumulates write events; reset before the next case.
            left[1].clear()
            right[1].clear()
        per_function[name] = len(test_values)

    source_paths = ["tools/verify_field_accessors.py", "tools/ppc_harness.py",
                    "tools/build_player_verification.py", "research/player_candidates.cpp",
                    "research/environment_candidates.cpp", "research/environment_batch08_candidates.cpp",
                    "research/player.ld", "baserom.dol"]
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1((ROOT / "baserom.dol").read_bytes()).hexdigest(),
        "source_sha256": {path: sha256(ROOT / path) for path in source_paths},
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": per_function,
        "per_function_addresses": {name: row["address"] for name, row in rows.items()
                                   if name in per_function},
        "maximum_cases_per_function": 3,
        "scope": "up to three differential DOL-versus-candidate cases per field accessor; constant-return helpers run once. Object bytes, return value, non-stack external writes, callee-saved GPRs and restored stack pointer are compared",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "functions": len(per_function),
                      "cases": sum(per_function.values()), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
