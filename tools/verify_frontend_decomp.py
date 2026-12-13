"""Original/candidate PPC differential verification for frontend/audio/OSD recovery.

Original instructions are never patched. Only declared external services are
hooked, on both machines, with matching responses and observable call records.
Compares defined return registers, nonvolatile ABI registers, all non-stack RAM
writes and ordered service calls. Compiler-private stack/volatile registers are
not instruction-matching requirements. This is behavioral, not matching, proof.
"""
import hashlib
import json
import os
import random
import struct
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_FPR0,UC_PPC_REG_PC,UC_PPC_REG_LR,UC_PPC_REG_CR,UC_PPC_REG_MSR,UC_PPC_REG_FPSCR,UC_PPC_REG_CTR,UC_PPC_REG_XER
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,begin_report

FUNCTIONS={
 'func_80010040':(0x80010040,None),'func_80010054':(0x80010054,'gpr'),
 'func_8001006C':(0x8001006c,'gpr'),'func_80010078':(0x80010078,None),
 'StartFeSound__6CAudioi':(0x8007aaac,None),'StartGenericSound__6CAudioi':(0x8007b844,'gpr'),
 'StartCommentarySound__6CAudioi':(0x8007b878,'gpr'),
 'func_80017C70':(0x80017c70,'gpr'),'func_80017CF4':(0x80017cf4,None),
 'func_80018038':(0x80018038,None),'func_8001812C':(0x8001812c,None),'func_8001814C':(0x8001814c,None),
 'func_80017B38':(0x80017b38,None),
 'func_8001780C':(0x8001780c,'gpr'),'func_80017A28':(0x80017a28,None),'func_80017A48':(0x80017a48,None),
 'func_80016FFC':(0x80016ffc,'gpr'),'func_80017674':(0x80017674,None),
 'func_80016BA8':(0x80016ba8,'gpr'),'func_80016C48':(0x80016c48,None),'func_80016DE8':(0x80016de8,None),
 'func_80016968':(0x80016968,None),
 'func_80016454':(0x80016454,None),'func_800165D8':(0x800165d8,None),
 'func_800166B4':(0x800166b4,None),'func_800166F0':(0x800166f0,'gpr'),
 'func_80016804':(0x80016804,None),'func_80016888':(0x80016888,None),
 'func_800168AC':(0x800168ac,'gpr'),
 'func_800295DC':(0x800295dc,'gpr'),'func_80029B8C':(0x80029b8c,None),
 'func_8001609C':(0x8001609c,'gpr'),
 'func_8001598C':(0x8001598c,None),'func_80015994':(0x80015994,'gpr'),
 'func_80015F54':(0x80015f54,'gpr'),
 'SAVE_GetNextLevelInProgression__FUc':(0x8002954c,'gpr'),
 'func_80029518':(0x80029518,'gpr'),
 'SAVE_GetNextOpponentFromLevel__FUcUc':(0x8002957c,'gpr'),
 'SAVE_IsLevelAvailableInProgression__FUcUc':(0x80029764,'gpr'),
 'SAVE_GetUnlockedCharacter__FUc':(0x800297c4,'gpr'),
 'SAVE_UpdateProgression__FUc':(0x800297dc,None),
 'SAVE_UnlockCostume__FUcUc':(0x800299ac,'gpr'),
 'SAVE_IsCostumeUnlocked__FUcUc':(0x80029a24,'gpr'),
 'func_80029AA0':(0x80029aa0,None),'func_80029B14':(0x80029b14,None),
 'SetSky__9FE_CLevelb':(0x800138d0,None),'func_80012D44':(0x80012d44,None),
 'func_80012B9C':(0x80012b9c,None),'func_800627FC':(0x800627fc,None),
 'func_80011644':(0x80011644,None),'func_8001170C':(0x8001170c,None),
 'func_80011D70':(0x80011d70,'gpr'),'func_80011DD4':(0x80011dd4,None),
 'func_8001210C':(0x8001210c,'gpr'),'func_80012210':(0x80012210,None),
 'func_80012240':(0x80012240,None),'func_800122CC':(0x800122cc,None),
 'func_80012358':(0x80012358,None),'func_800123B4':(0x800123b4,'gpr'),
 'func_800127E8':(0x800127e8,None),'func_8001288C':(0x8001288c,None),
 'func_80012988':(0x80012988,None),'func_80012A88':(0x80012a88,None),
 'func_80012AD0':(0x80012ad0,None),'func_80012B58':(0x80012b58,'gpr'),
 'func_80010700':(0x80010700,None),'func_80010740':(0x80010740,None),
 '__9FE_CLabel':(0x80010784,'gpr'),'func_8001080C':(0x8001080c,None),
 'func_80010E88':(0x80010e88,'gpr'),'func_80010EDC':(0x80010edc,None),
 'func_80010F4C':(0x80010f4c,'gpr'),'func_80011094':(0x80011094,None),
 'func_80011194':(0x80011194,None),'func_80011284':(0x80011284,None),
 'func_800112E4':(0x800112e4,'gpr'),'func_800113EC':(0x800113ec,None),
 'func_80011420':(0x80011420,None),'func_80011464':(0x80011464,None),
 'func_800114A8':(0x800114a8,None),'func_8001150C':(0x8001150c,'gpr'),
 'func_8001009C':(0x8001009c,'gpr'),'setCurrentShader__9C2DSpritePc':(0x800100cc,None),
 'func_80010108':(0x80010108,None),'func_800101D0':(0x800101d0,'fpr'),
 'func_80010254':(0x80010254,None),'func_8001034C':(0x8001034c,None),
 'func_800103D4':(0x800103d4,None),'func_80010418':(0x80010418,None),
 'func_8001044C':(0x8001044c,None),'func_800104EC':(0x800104ec,None),
 '__11FE_CControl':(0x800105a0,'gpr'),'func_80010620':(0x80010620,None),
 '__10FE_CBitmap':(0x80010684,'gpr'),'func_800106D0':(0x800106d0,None),
 'ProcessBouncingText__4COSD':(0x8005fcbc,None),
 'func_8007C404':(0x8007c404,'gpr'),
 'func_8007C138':(0x8007c138,None),'func_8007C164':(0x8007c164,None),
 'func_8007C314':(0x8007c314,None),'AUD_EventInstanceActive':(0x8007c34c,'gpr'),
 'func_8007C914':(0x8007c914,None),'func_8007C940':(0x8007c940,'gpr'),
 'func_8007C974':(0x8007c974,None),'func_8007CA70':(0x8007ca70,'gpr'),
 'func_8007CACC':(0x8007cacc,None),'func_8007CB14':(0x8007cb14,'gpr'),
 'func_8007CB48':(0x8007cb48,None),'func_8007CCF8':(0x8007ccf8,None),
 'func_8007CE98':(0x8007ce98,None),'func_8007BE70':(0x8007be70,None),
 'func_8007C684':(0x8007c684,'gpr'),'func_8007C7E0':(0x8007c7e0,None),
 'func_8007C060':(0x8007c060,None),'func_8007C190':(0x8007c190,None),
 'func_8007C3A0':(0x8007c3a0,'gpr'),'func_8007C584':(0x8007c584,None),
 'func_8007C71C':(0x8007c71c,'gpr'),'func_8007C890':(0x8007c890,None),
 'func_8007C274':(0x8007c274,'gpr'),'func_8007C9E4':(0x8007c9e4,'gpr'),
 'func_8007CFF8':(0x8007cff8,None),'func_8007D088':(0x8007d088,None),
 'func_8007BD64':(0x8007bd64,'gpr'),
 'setBackground__9CFrontEnd11BACKGROUNDS':(0x80015944,None),
 'Shutdown__9CFrontEnd':(0x8001599c,None),'FE_Load__FPcUi':(0x80015a04,'gpr'),
 'LoadData__9CFrontEndUc':(0x800156e4,None),
 'LoadLoadingScreenData__9CFrontEnd':(0x80015800,None),
 'func_80013F80':(0x80013f80,'gpr'),'func_8001432C':(0x8001432c,None),
 'func_800143A8':(0x800143a8,'gpr'),'func_800143B4':(0x800143b4,None),
 'func_80014408':(0x80014408,'gpr'),'func_80014460':(0x80014460,None),
 'func_800144BC':(0x800144bc,'gpr'),'func_80014F04':(0x80014f04,None),
 'func_800155BC':(0x800155bc,None),'func_8007BF28':(0x8007bf28,'gpr'),
 'func_8007CBB0':(0x8007cbb0,None),'func_8007CD60':(0x8007cd60,None),
 'func_8007CED8':(0x8007ced8,None),
 'ProcessBerserkBar__4COSDUc':(0x80060024,None),
 'RenderGrabTimer__4COSDUc':(0x80064f5c,None),'RenderBombTimer__4COSDUc':(0x80065528,None),
 'func_8007B0A4':(0x8007b0a4,None),'func_8007B378':(0x8007b378,None),
 'func_800621A4':(0x800621a4,None),'Render__4COSD':(0x80065950,None),
 'ComputeFadeLevels__4COSDUc':(0x80060344,None),
 'OSD_EventHandler__FUiUiUi':(0x8005f00c,None),
 'func_8006093C':(0x8006093c,None),'func_800612E4':(0x800612e4,None),
 'func_80061ACC':(0x80061acc,None),
 'Reset__4COSD':(0x8005f4d8,None),'InitialisePauseMenu__4COSDUc':(0x80063178,None),
 'selectNextLevel__9FE_CLevelfff':(0x80013974,None),'func_80013C78':(0x80013c78,None),
 'func_80013FC4':(0x80013fc4,None),'func_80015A94':(0x80015a94,None),
 'func_80014FC4':(0x80014fc4,'gpr'),
 'func_80014024':(0x80014024,None),'func_80014064':(0x80014064,None),
 'func_800141C8':(0x800141c8,None),'func_80015D80':(0x80015d80,None),
 'func_80015DC0':(0x80015dc0,None),
 'RenderHead2__4COSDUc':(0x80064c18,None),
 'RenderHead1__4COSDUc':(0x80064840,None),
 'RenderWeaponPowerUp__4COSDUc':(0x8006512c,None),
 'func_80061DA4':(0x80061da4,None),'func_8006160C':(0x8006160c,None),
 'RenderHealthBar1__4COSDUc':(0x80063d4c,None),'RenderHealthBar2__4COSDUc':(0x800642bc,None),
 'func_80062A44':(0x80062a44,None),
 'RenderStaticOSDParts__4COSDUc':(0x80063784,None),
 'Initialise__9CFrontEndUcUc':(0x80014544,None),
 'func_8005E70C':(0x8005e70c,None),
}
SERVICES={0x8007c060:('pause_banks',2),0x8007c890:('stop_banks',2),0x8007c2f0:('release',1),
 0x8007c940:('bank_next',1),0x8007c9bc:('bank_finalize',1),
 0x800c6f38:('allocate',1),0x800c6fc8:('free',1),0x800bd3c0:('destroy_record',2),
 0x800be310:('driver_pause',2),0x800be3b8:('driver_resume',2),0x800be468:('driver_status',1),
 0x800bf46c:('driver_volume',1),0x800bf44c:('driver_output',1),0x800be270:('driver_stop',2),
 0x8007c584:('event_operation',2),0x800ad818:('unlink',1),0x800e4ecc:('clear_list',2),
 0x8007c3a0:('lookup',2),0x8007c71c:('construct',5),0x8007c190:('update',1),0x8007ced8:('retire',2)}
SERVICES.update({0x800ad198:('pool_allocate',1),0x800acf24:('pool_free',2),
 0x8007c9d0:('bank_refs',1),0x8007cd60:('start_voice',2),
 0x800bcfbc:('create_bank',8),0x800bf39c:('driver_initialize',1),
 0x80082874:('clear',3),0x800bf19c:('listener_position',1),0x800bf1bc:('listener_velocity',1),
 0x8007c404:('bank_constructor',1),0x8007c9e4:('initialize_bank',3),0x800e4db4:('insert_bank',3),
 0x800b5598:('background',1),0x81080000:('virtual_destroy',2),
 0x80082b58:('strlen',1),0x80082ad4:('strcpy',2),0x8008299c:('strcat',2),
 0x8000c440:('texture',2),0x8000c314:('font',2),0x8001006c:('language',0),
 0x80015a04:('frontend_load',3)})
SERVICES.update({0x81080100:('menu_virtual',1),0x80010078:('reset_language',0),
 0x80015a94:('frontend_initialize',1),0x80015944:('select_background',2),
 0x800b44ec:('draw_quad',3),0x800b41fc:('render_transform',0),
 0x8007c684:('construct_event',4),0x800bcf9c:('driver_tick',0),
 0x800bf1dc:('driver_config',4),0x800c7270:('driver_pump',1),
 0x800bf40c:('driver_level_a',0),0x800bf42c:('driver_level_b',0),
 0x800bd4f0:('create_voice',5),0x800befe8:('voice_radius',1),
 0x800bef14:('voice_pitch',1),0x800bee84:('voice_gain',1),
 0x800bf074:('voice_position',3),0x800bf114:('voice_velocity',2),
 0x8000ffd4:('text_lookup',1),0x8005fb44:('notification',5),
 0x8007b878:('sound_trigger',3),0x80003918:('project',3),
 0x800825f8:('format',3),0x8000b91c:('print',2)})
FLOAT_ARGUMENTS={'draw_quad':4,'render_transform':4,'driver_level_a':1,'driver_level_b':1,
 'voice_radius':2,'voice_pitch':1,'voice_gain':1,'notification':2,'print':2}
SERVICES.update({0x8007bd64:('load_bank_paths',3),0x8007b7f4:('music_event',3),
 0x8007b9b0:('music_active',2),0x800bfa78:('music_level',0),0x8007bce4:('audio_tick',0),
 0x800037f8:('normalize',1),0x80060344:('compute_fade',2),
 0x8005e70c:('results_draw',1),0x8005ee68:('match_over_draw',1),
 0x8006573c:('special_draw',1),0x800626ac:('pause_draw',1),
 0x8006087c:('team_hud_draw',3),0x800635dc:('player_hud_draw',3),
 0x800623bc:('team_overlay_draw',1),0x80065898:('player_overlay_draw',1),
 0x8005fcbc:('bouncing_text',1),0x80060710:('fade_sample',4),
 0x80029ee8:('resume_game',0),0x80063178:('initialize_pause',2),
 0x80006650:('pause_controller',2),0x800b6c24:('find_texture',2),0x800b42ec:('draw_region',2)})
FLOAT_ARGUMENTS.update({'music_level':1,'audio_tick':1,'draw_region':4})
SERVICES.update({0x80029ff0:('game_clock',0),0x8005fa34:('set_head',3),0x8007b9f8:('stop_handle',2),
 0x8000bc6c:('text_width',2),0x80029764:('level_unlocked',2),0x800138d0:('level_show',2),
 0x8007aaac:('select_sound',2),0x8007aba0:('play_sound',1),
 0x81080110:('screen_update',1),0x81080120:('screen_initialize',1),
 0x80009f3c:('fade_value',1),0x80009e54:('fade_end',1),0x80009e30:('fade_start',1),
 0x8001f108:('show_campaign_result',1),0x8001f0c4:('show_match_result',1),
 0x80029ed8:('reset_progression',0),0x8000668c:('reset_controller',2),
 0x80046a94:('game_mode_a',1),0x80046b44:('game_mode_b',0),0x8002957c:('campaign_opponent',2)})
FLOAT_ARGUMENTS.update({'text_width':1})
SERVICES.update({0x8001083c:('widget_id',2),0x80010844:('widget_group',2),
 0x80010e74:('widget_scale',1),0x8001084c:('widget_enabled',2),
 0x80011420:('widget_initialize',3),0x81080200:('widget_append',2),
 0x81080220:('widget_select',3),0x81080240:('widget_start',1)})
FLOAT_ARGUMENTS.update({'widget_scale':1})
SERVICES.update({0x8005eff0:('head_shift',2)})
SERVICES.update({0x80063548:('pause_key',2),0x8007b844:('pause_sound',3),
 0x8007ad0c:('set_audio_levels',1),0x800036e8:('post_event',5),0x80003604:('send_event',4)})
FLOAT_ARGUMENTS.update({'set_audio_levels':2})
SERVICES.update({0x800814ec:('sine',0),0x800813ec:('cosine',0)})
FLOAT_ARGUMENTS.update({'sine':1,'cosine':1})
CHILD_CONSTRUCTORS=(0x80010684,0x80010784,0x800112e4,0x80010f4c,0x8001009c,0x80010e88,0x800123b4,0x80012b58)
OPAQUE_CONSTRUCTORS=(0x80019ca8,0x80016ba8,0x800e3370,0x800e2fa0,0x800e2e7c,0x800e3200,0x800184dc,0x8001bc08)
for address in CHILD_CONSTRUCTORS:SERVICES[address]=(f'child_init_{address:x}',1)
for address in OPAQUE_CONSTRUCTORS:SERVICES[address]=(f'screen_ctor_{address:x}',1)
SERVICES[0x8002a090]=('frontend_camera',4)
SERVICES.update({0x8000650c:('controller_pressed',3),0x8000655c:('controller_released',3)})
SERVICES.update({0x80010254:('sprite_resize',1),0x800101c0:('sprite_half_width',1),
 0x800101c8:('sprite_half_height',1),0x800b42a4:('sprite_width',2),
 0x800b425c:('sprite_height',2),0x800b6a90:('sprite_total_width',1),0x800b6a98:('sprite_total_height',1),
 0x800103d4:('transition_setup',3),0x800103c8:('transition_reset',1),
 0x800105a0:('control_construct',1),0x80010620:('control_destroy',2)})
BASE=0x81200000
SERVICES.update({0x800101b8:('sprite_gds',2),0x800100cc:('sprite_shader',2),
 0x80010108:('sprite_draw',1),0x8001085c:('label_draw',1),
 0x8000af7c:('font_color',2),0x80004c18:('menu_random',2),
 0x8001034c:('sprite_scale',1),0x800113ec:('paired_reset',1)})
FLOAT_ARGUMENTS['sprite_scale']=2
SERVICES.update({0x80011730:('six_sprite_render',2),0x80011284:('sparkle_scale',1),
 0x80011194:('sparkle_update',1),0x80012b50:('character_enabled',2)})
FLOAT_ARGUMENTS['sparkle_scale']=2
SERVICES.update({0x800b6cc8:('preview_geometry',2),0x800b1f58:('preview_alpha',3),
 0x800b1b00:('preview_begin',3),0x800b1ec4:('preview_next',1),0x80012e94:('preview_setup',1)})
SERVICES.update({0x80082a2c:('compare_code',2),0x80029b8c:('unlock_costumes',1),
 0x80029aa0:('unlock_roster',0),0x800295dc:('costume_index',3),
 0x80029a24:('costume_present',2),0x8002954c:('next_campaign_level',1)})
SERVICES.update({0x8001598c:('frontend_input_mode',2),0x80015994:('frontend_input_blocked',1),
 0x80015f54:('validate_code',1),0x81080310:('code_next',2),0x81080320:('code_previous',2)})
SERVICES.update({0x8000af6c:('font_flags',2),0x8000af74:('font_scale',1),0x800143b4:('menu_controls_draw',1)})
FLOAT_ARGUMENTS['font_scale']=1
SERVICES[0x800b48dc]=('credits_print',2)
FLOAT_ARGUMENTS['credits_print']=2
SERVICES.update({0x80013f80:('base_menu_construct',1),0x8001432c:('menu_select',3),0x800066c8:('controller_present',2)})
SERVICES.update({0x80014408:('menu_update',1),0x800068b8:('controller_activity',2),0x80010700:('bitmap_resources',3)})
SERVICES[0x80010040]=('set_language',1)
SERVICES.update({0x80009190:('frontend_pad_mask',2),0x80012b9c:('preview_reset',1),0x80012d44:('preview_bind',1)})
SERVICES.update({0x8007b794:('make_list_event',5),0x8007b8ac:('make_bank_event',4)})
SELF,BANK,DESC,RECORD,ALT,ALLOC,RANGE,INSTANCES,OUT,HEAD,NODES=(BASE+x for x in (0,0x100,0x200,0x400,0x600,0x800,0xa00,0xc00,0x1000,0x1200,0x1400))


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def f32(v):return struct.unpack('>f',struct.pack('>f',v))[0]
def fbits(v):return struct.unpack('>Q',struct.pack('>d',v))[0]


def build_candidate():
    cfg=json.loads((ROOT/'tools/local/research-config.json').read_text(encoding='utf-8'))
    output=ROOT/'build/research/frontend_candidates.elf'
    output.parent.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env['ZIG_GLOBAL_CACHE_DIR']=str(ROOT/'build/zig-global-cache')
    env['ZIG_LOCAL_CACHE_DIR']=str(ROOT/'build/zig-local-cache')
    commands=[
        [cfg['zig'],'c++','-target','powerpc-freestanding-none','-O2','-ffreestanding',
         '-fno-exceptions','-fno-rtti','-fno-stack-protector','-ffp-contract=off',
         '-fno-vectorize','-fno-slp-vectorize','-fno-pic','-nostdlib','-I','.',
         '-I','include','-c','research/frontend_candidates.cpp','-o','build/research/frontend_candidates.o'],
        [cfg['ld_lld'],'-m','elf32ppc','-T','research/player.ld',
         'build/research/frontend_candidates.o','-o',str(output)]]
    for command in commands:subprocess.run(command,cwd=ROOT,env=env,check=True)
    return output,commands


class Machine(PowerPCMachine):
    def __init__(self,dol,elf,original):
        super().__init__(dol,FUNCTIONS,elf=elf,use_original_symbols=original)
        vtables=(0x80190d48,0x80190db0,0x80190c10,0x80191158,0x801910f0,0x80191088,0x80191020,0x801911c0,0x80191360,0x801913c8,0x80190e18,0x80190ba8,0x801912f8,0x80190c78)
        for vtable in vtables:
            for offset in (0x14,0x1c,0x34):
                address=struct.unpack('>I',dol.read(vtable+offset,4))[0]
                if address not in SERVICES:SERVICES[address]=(f'frontend_callback_{address:x}',1)
        self.protected=[(s['address'],s['address']+s['size']) for s in dol.sections if s['kind']=='text']
        with elf.open('rb') as source:
            for section in ELFFile(source).iter_sections():
                if section['sh_flags']&4:self.protected.append((section['sh_addr'],section['sh_addr']+section['sh_size']))
        self.writes=set();self.calls=[];self.env={}
        self.cpu.hook_add(UC_HOOK_MEM_WRITE,self.on_write)
        self.cpu.hook_add(UC_HOOK_CODE,self.on_code)
    def guard_write(self,address,size):
        for start,end in self.protected:
            if address<end and address+size>start:raise AssertionError(f'Test/CPU write overlaps executable code: {address:#x}+{size}')
    def on_write(self,cpu,a,address,size,value,user):
        self.guard_write(address,size);self.track(address,size)
    def track(self,address,size):
        self.guard_write(address,size)
        if not STACK-0x4000<=address<STACK+0x1000:self.writes.update(range(address,address+size))
    def store(self,address,fmt,*v):
        b=struct.pack('>'+fmt,*v);self.guard_write(address,len(b));self.cpu.mem_write(address,b);self.track(address,len(b))
    def word(self,a):return struct.unpack('>I',self.cpu.mem_read(a,4))[0]
    def r(self,n):return self.cpu.reg_read(UC_PPC_REG_0+n)
    def string(self,address):
        data=bytes(self.cpu.mem_read(address,256));end=data.find(b'\0')
        if end<0:raise AssertionError('Unterminated fixture string')
        return data[:end]
    def on_code(self,cpu,address,size,user):
        if address not in SERVICES:return
        # A selected function executes its real original body. Its callees are
        # boundary services, including other selected functions in isolated tests.
        if address==FUNCTIONS[self.current][0]:return
        # Older constructor comparisons include the real base constructor body;
        # isolate it only for this explicitly tested derived-constructor boundary.
        if address==0x80013f80 and self.current!='func_80016BA8':return
        if address==0x80014408 and self.current not in ('func_80016FFC','func_8001780C'):return
        name,n=SERVICES[address];args=[self.r(i+3) for i in range(n)]
        normalized=['stack' if STACK-0x4000<=x<STACK+0x1000 else x for x in args]
        if name=='update':normalized.append(self.cpu.reg_read(UC_PPC_REG_FPR0+1))
        if name in ('listener_position','listener_velocity'):
            normalized.append(bytes(self.cpu.mem_read(args[0],12)).hex())
        if name in ('strcpy','strcat','texture','font'):
            normalized[1]=self.string(args[1]).decode('ascii')
        if name=='strlen':normalized[0]=self.string(args[0]).decode('ascii')
        if name=='frontend_load':normalized[2]=self.string(args[2]).decode('ascii')
        if name=='insert_bank':normalized.append(bytes(self.cpu.mem_read(args[2],8)).hex())
        if name=='start_voice':normalized.append(bytes(self.cpu.mem_read(args[1],0x4c)).hex())
        if name in FLOAT_ARGUMENTS:
            normalized.extend(self.cpu.reg_read(UC_PPC_REG_FPR0+i+1) for i in range(FLOAT_ARGUMENTS[name]))
        if name=='draw_quad':normalized.append(bytes(self.cpu.mem_read(args[2],16)).hex())
        if name in ('voice_position','voice_velocity'):
            normalized.append(bytes(self.cpu.mem_read(args[2 if name=='voice_position' else 1],12)).hex())
        if name=='frontend_initialize':normalized.append(bytes(self.cpu.mem_read(args[0],0x60)).hex())
        if name in ('print','credits_print'):
            normalized[1]=self.string(args[1]).decode('ascii')
            normalized.append(bytes(self.cpu.mem_read(args[0]+4,8)).hex())
            color=self.word(args[0]+8)
            normalized.append(bytes(self.cpu.mem_read(color,16)).hex() if color else None)
        if name=='project':normalized.append(bytes(self.cpu.mem_read(args[2],12)).hex())
        if name in ('format','print','credits_print'):normalized.append(bool(self.cpu.reg_read(UC_PPC_REG_CR)&0x02000000))
        if name=='load_bank_paths':normalized[:2]=[self.string(a).decode('ascii') for a in args[:2]]
        if name=='normalize':normalized.append(bytes(self.cpu.mem_read(args[0],12)).hex())
        if name=='fade_sample':
            normalized.extend(bytes(self.cpu.mem_read(a,8)).hex() for a in args[1:])
        if name=='find_texture':normalized[1]=self.string(args[1]).decode('ascii')
        if name=='sprite_shader':normalized[1]=self.string(args[1]).decode('ascii')
        if name=='font_color':
            normalized[1]='color';normalized.append(bytes(self.cpu.mem_read(args[1],16)).hex())
        if name=='preview_geometry':normalized[1]=self.string(args[1]).decode('ascii')
        if name=='bitmap_resources':normalized[2]=self.string(args[2]).decode('ascii')
        if name=='make_list_event':normalized.append(bytes(self.cpu.mem_read(args[4],16)).hex())
        if name=='compare_code':normalized=[self.string(x).decode('ascii') for x in args]
        if name=='draw_region':
            normalized[0]='region';normalized.append(bytes(self.cpu.mem_read(args[0],14)).hex())
            normalized.append(bytes(self.cpu.mem_read(args[1],16)).hex() if args[1] else None)
        if name=='text_width':normalized[1]=self.string(args[1]).decode('ascii')
        if name=='format' and b'%s' in self.string(args[1]):
            normalized[2]=self.string(args[2]).decode('ascii')
            if b'f' in self.string(args[1]):normalized.append(self.cpu.reg_read(UC_PPC_REG_FPR0+1))
        if name=='frontend_camera':normalized.extend(bytes(self.cpu.mem_read(a,12)).hex() for a in args[1:])
        self.calls.append([name,*normalized]);result=self.env.get('return_value',0x73a1)
        if name in ('allocate','pool_allocate'):
            result=ALLOC
            if self.env.get('allocation_pool'):
                result=0x81500000+self.allocations*0x10000;self.allocations+=1
        elif name=='release':
            record=self.word(args[0])
            if record:self.store(record+0x44,'I',(self.word(record+0x44)-1)&0xffffffff);self.store(args[0],'I',0)
        elif name=='destroy_record' and self.env.get('redirect'):
            self.store(SELF+4,'I',ALT)
        elif name=='lookup':
            self.store(args[1],'I',RECORD);result=self.env.get('lookup',1)
        elif name=='construct':self.store(args[0],'2I',args[1],args[2])
        elif name=='driver_status':
            result=self.env.get('statuses',{}).get(args[0],self.env.get('status',1))
            target=self.env.get('status_write',{}).get(args[0])
            if target:self.store(target,'I',0xA5031211)
        elif name=='update':
            self.store(args[0]+0x30,'I',self.env.get('update_word',0x3f200000))
            if self.env.get('clear_on_update'):self.store(args[0]+0x48,'I',0)
        elif name=='retire' and self.env.get('clear_on_retire'):self.store(args[1]+0x48,'I',0)
        elif name=='unlink':
            result=self.word(args[0]+8)
            if self.env.get('decrement_count'):self.store(0x801ab9b8,'I',self.word(0x801ab9b8)-1)
        elif name=='bank_refs':result=self.env.get('bank_refs',0)
        elif name=='start_voice':
            self.store(args[1]+0x38,'I',self.env.get('voice_handle',0x71))
            if self.env.get('start_mutation'):self.store(args[1]+0x34,'I',0x417)
        elif name=='create_bank':
            result=self.env.get('driver_bank',0x81203300)
            if self.env.get('create_redirect'):self.store(SELF+4,'I',ALT)
        elif name=='driver_initialize' and self.env.get('after_initialize') is not None:
            self.store(self.word(SELF+4),'I',self.env['after_initialize'])
        elif name=='clear':
            self.cpu.mem_write(args[0],bytes([args[1]&255])*args[2]);self.track(args[0],args[2])
            if self.env.get('listener_mutation'):
                self.store(0x801839a8,'3f',1.25,-2.5,3.75);self.store(0x801839c0,'3f',-8.5,7.25,0.125)
        elif name=='bank_constructor':result=0 if self.env.get('constructor_null') else args[0]
        elif name=='initialize_bank':result=self.env.get('bank_success',1)
        elif name=='insert_bank':
            self.store(args[0],'2I',HEAD,1);self.store(0x801ab9b8,'I',self.word(0x801ab9b8)+1)
        elif name=='virtual_destroy' and self.env.get('destroy_mutation'):
            self.store(SELF+4+21*4,'I',0)
        elif name=='strlen':result=len(self.string(args[0]))
        elif name in ('strcpy','strcat'):
            content=self.string(args[1])+b'\0'
            target=args[0]+(len(self.string(args[0])) if name=='strcat' else 0)
            self.cpu.mem_write(target,content);self.track(target,len(content));result=args[0]
        elif name in ('texture','font'):
            self.store(args[0],'2I',0x75192468,len(self.string(args[1])))
            result=self.env.get('texture_result',1)
        elif name=='language':result=self.env.get('language',0)
        elif name=='frontend_load':
            result=self.env.get('fe_results',{}).get(args[1],self.env.get('texture_result',1))
            self.store(args[0]+args[1]*0x34+0x6c,'I',0x77190000+args[1])
        elif name=='frontend_initialize':self.store(args[0]+0x60,'I',0x33117210)
        elif name=='construct_event':self.store(args[0],'2I',RECORD,0);self.store(RECORD+0x44,'I',1)
        elif name=='create_voice':result=self.env.get('voice_handle',0x2345)
        elif name in ('voice_radius','voice_pitch','voice_gain','voice_position','voice_velocity'):
            if self.env.get('voice_mutation'):self.store(RECORD+0x34,'I',self.word(RECORD+0x34)^0xa0000c)
        elif name=='text_lookup':
            result=BASE+0x3000+args[0]*0x20
            value=self.env.get('localized_texts',{}).get(args[0],'Text'+str(args[0])).encode()+b'\0'
            self.cpu.mem_write(result,value);self.track(result,len(value))
        elif name=='sound_trigger':self.store(args[0],'2I',RECORD,0);self.store(RECORD+0x44,'I',1)
        elif name=='notification':self.store(SELF+0x7ec,'I',1)
        elif name=='project':self.store(args[0],'3f',*self.env.get('projection',(123.,456.,.5)))
        elif name=='format':
            fmt=self.string(args[1])
            if b'%s' in fmt:
                text=self.string(args[2])
                if b'f' in fmt:
                    value=struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+1)))[0]
                    text+=b' '+format(value,'.0f').encode()
                content=text+b'\0'
            else:content=str(args[2]).encode()+b'\0'
            self.cpu.mem_write(args[0],content);self.track(args[0],len(content))
        elif name=='music_event':self.store(args[0],'2I',RECORD,0);self.store(RECORD+0x44,'I',1)
        elif name=='music_active':result=self.env.get('music_active',{}).get(args[1],0)
        elif name=='normalize':self.store(args[0],'3f',*self.env.get('normalized',(.25,-.5,.75)))
        elif name=='compute_fade' and self.env.get('render_mode') is not None:self.store(args[0]+0xa18,'B',self.env['render_mode'])
        elif name=='fade_sample':
            results=self.env.get('fade_results',[127,0,64,255,23]);i=sum(call[0]=='fade_sample' for call in self.calls)-1
            result=results[i%len(results)]
        elif name=='initialize_pause' and self.env.get('redirect_osd'):
            self.store(BASE+0x50000+0x2d88c,'I',ALT)
        elif name=='find_texture':result=self.env.get('texture_index',int.from_bytes(hashlib.sha256(self.string(args[1])).digest()[:2],'big'))
        elif name=='stop_handle':self.store(args[1],'2I',0,0)
        elif name=='text_width':
            values=self.env.get('widths',[.1,.5,4.]);i=sum(call[0]=='text_width' for call in self.calls)-1
            self.cpu.reg_write(UC_PPC_REG_FPR0+1,fbits(values[i%len(values)]))
        elif name=='level_unlocked':result=1 if args[1] in self.env.get('unlocked',{2,5,9}) else 0
        elif name=='screen_update':result=self.env.get('next_screen',0)
        elif name=='fade_value':
            values=self.env.get('fade_values',[0,200]);i=sum(call[0]=='fade_value' for call in self.calls)-1;result=values[i%len(values)]
        elif name=='campaign_opponent':result=self.env.get('opponent',0)
        elif name in ('widget_id','widget_group','widget_enabled'):
            offset={'widget_id':0,'widget_group':4,'widget_enabled':8}[name]
            self.store(args[0]+offset,'I',args[1])
        elif name=='widget_scale':self.store(args[0]+12,'f',struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+1)))[0])
        elif name=='widget_initialize':self.store(args[0],'2I',args[1],args[2])
        elif name=='widget_append' and self.env.get('widget_rebind'):self.store(SELF+0x1c,'I',ALT+0x100)
        elif name=='head_shift':
            values=self.env.get('head_shifts',[.01,.02,-.03,-.04]);i=sum(call[0]=='head_shift' for call in self.calls)-1
            self.cpu.reg_write(UC_PPC_REG_FPR0+1,fbits(values[i%len(values)]))
        elif name=='pause_key':result=1 if args[1] in self.env.get('keys',set()) else 0
        elif name=='pause_sound':self.store(args[0],'2I',RECORD,0);self.store(RECORD+0x44,'I',1)
        elif name=='set_audio_levels':
            effects=struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+1)))[0]
            music=struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+2)))[0]
            self.store(args[0],'2f',music,effects)
        elif name in ('sine','cosine'):self.cpu.reg_write(UC_PPC_REG_FPR0+1,fbits(.25 if name=='sine' else -.75))
        elif name.startswith('child_init_'):
            self.store(args[0],'2I',address,0x7731);result=args[0]
        elif name.startswith('screen_ctor_'):
            self.store(args[0]+0x1c,'I',ALT);self.store(args[0],'I',address);result=args[0]
        elif name=='frontend_camera':self.store(args[0],'I',0x33889911)
        elif name in ('controller_pressed','controller_released'):
            result=1 if (args[1],args[2]) in self.env.get(name,set()) else 0
        elif name in ('sprite_half_width','sprite_half_height'):
            offset=0x10 if name=='sprite_half_width' else 0x14
            value=struct.unpack('>f',bytes(self.cpu.mem_read(args[0]+offset,4)))[0]
            self.cpu.reg_write(UC_PPC_REG_FPR0+1,fbits(value))
        elif name in ('sprite_width','sprite_height','sprite_total_width','sprite_total_height'):
            result=self.env.get(name,{'sprite_width':320,'sprite_height':240,'sprite_total_width':640,'sprite_total_height':480}[name])
        elif name=='transition_reset':self.store(args[0]+0x28,'I',0)
        elif name=='transition_setup':
            for source,target in ((args[1],0x2c),(args[2],0x34),(args[1],0x10),(args[2],0x18)):
                data=bytes(self.cpu.mem_read(source,8));self.cpu.mem_write(args[0]+target,data);self.track(args[0]+target,8)
        elif name=='sprite_gds':self.store(args[0],'I',args[1])
        elif name=='sprite_shader':self.store(args[0]+4,'I',0x7810)
        elif name=='menu_random':
            if args[0]==0xffffffff:
                self.random_retries+=1;result=0 if self.random_retries%3!=0 else (0xffffffff if self.random_retries%2 else 1)
            else:result=(self.env.get('random_seed',17)+len(self.calls)*7)%(args[1]+1)
        elif name=='preview_geometry':result=(sum(self.string(args[1]))+self.env.get('geometry_bias',0))%13
        elif name=='preview_begin':
            self.preview_step=0;self.store(args[1],'16I',*([0]*16))
        elif name=='preview_next':
            groups=self.env.get('vertex_groups',())
            if self.preview_step<len(groups):
                pointer,count=groups[self.preview_step];self.store(args[0]+0x34,'2I',count,pointer);result=1
            else:result=0
            self.preview_step+=1
        elif name=='compare_code':result=0 if self.string(args[0])==self.string(args[1]) else 1
        elif name=='costume_index':result=self.env.get('costume_index',2)
        elif name=='costume_present':result=self.env.get('costume_present',0)
        elif name=='next_campaign_level':result=self.env.get('next_level',6)
        elif name=='frontend_input_mode':self.store(args[0]+0x258,'I',args[1])
        elif name=='frontend_input_blocked':result=self.env.get('input_blocked',0)
        elif name=='validate_code':result=self.env.get('code_valid',1)
        elif name in ('code_next','code_previous'):
            selection=self.env.get('code_callback_selection')
            if selection is not None:self.store(SELF,'I',SELF+selection)
        elif name=='font_flags':self.store(args[0]+0x928,'H',args[1]&0xffff)
        elif name=='font_scale':
            value=struct.unpack('>d',struct.pack('>Q',self.cpu.reg_read(UC_PPC_REG_FPR0+1)))[0]
            self.store(args[0]+0x920,'f',value)
        elif name=='font_color':self.store(args[0]+0x924,'I',args[1])
        elif name=='game_clock':
            values=self.env.get('clock_returns')
            if values:result=values[min(self.clock_count,len(values)-1)];self.clock_count+=1
        elif name=='base_menu_construct':self.store(args[0],'8I',*([0]*8));result=args[0]
        elif name=='menu_select':self.store(args[0]+args[2]*4,'I',args[1])
        elif name=='controller_present':result=(self.env.get('controllers_present',3)>>args[1])&1
        elif name=='controller_activity':result=(self.env.get('controller_activity',0)>>args[1])&1
        elif name=='set_language':
            self.store(0x8010d138,'B',args[0]&255);self.store(0x801a5c04,'B',args[0]&255)
        elif name in ('make_list_event','make_bank_event'):
            record=self.env.get('generated_record',RECORD);self.store(args[0],'2I',record,0x1234)
            if record:self.store(record+0x44,'I',self.word(record+0x44)+1)
        self.cpu.reg_write(UC_PPC_REG_0+3,result&0xffffffff)
        self.cpu.reg_write(UC_PPC_REG_PC,self.cpu.reg_read(UC_PPC_REG_LR))
    def execute(self,name,args,fargs):
        cpu=self.cpu;self.calls=[];self.writes=set();self.current=name;self.allocations=0;self.random_retries=0;self.clock_count=0
        for i in range(32):cpu.reg_write(UC_PPC_REG_0+i,0)
        for i in range(32):cpu.reg_write(UC_PPC_REG_FPR0+i,fbits(i+.375))
        for i in range(14,32):cpu.reg_write(UC_PPC_REG_0+i,0xA5300000+i*0x101)
        cpu.reg_write(UC_PPC_REG_0+1,STACK);cpu.reg_write(UC_PPC_REG_0+2,0x802713a0);cpu.reg_write(UC_PPC_REG_0+13,0x802613a0)
        cpu.reg_write(UC_PPC_REG_LR,STOP);cpu.reg_write(UC_PPC_REG_MSR,0x2000)
        for r in (UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR):cpu.reg_write(r,0)
        cpu.reg_write(UC_PPC_REG_CR,0x5a39c6e1)
        for i,v in enumerate(args):cpu.reg_write(UC_PPC_REG_0+3+i,v&0xffffffff)
        for i,v in enumerate(fargs):cpu.reg_write(UC_PPC_REG_FPR0+1+i,fbits(v))
        cpu.emu_start(self.symbols[name],STOP,count=300000)
        if cpu.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(name+': instruction limit')
        for i in range(14,32):
            if self.r(i)!=0xA5300000+i*0x101:raise AssertionError(name+': nonvolatile GPR clobbered '+str(i))
            if cpu.reg_read(UC_PPC_REG_FPR0+i)!=fbits(i+.375):raise AssertionError(name+': nonvolatile FPR clobbered '+str(i))
        if (self.r(1),self.r(2),self.r(13))!=(STACK,0x802713a0,0x802613a0) or cpu.reg_read(UC_PPC_REG_CR)&0x00fff000!=0x0039c000:
            raise AssertionError(name+': stack/SDA/CR nonvolatile ABI mismatch')
        if FUNCTIONS[name][1]=='fpr':return cpu.reg_read(UC_PPC_REG_FPR0+1)
        return self.r(3) if FUNCTIONS[name][1]=='gpr' else None


class Harness:
    def __init__(self,dol,elf):
        self.machines=[Machine(dol,elf,True),Machine(dol,elf,False)];self.counts={n:0 for n in FUNCTIONS};self.memory_bytes=0;self.calls=0
    def write(self,address,fmt,*v):
        data=struct.pack('>'+fmt,*v)
        for m in self.machines:m.guard_write(address,len(data));m.cpu.mem_write(address,data)
    def reset(self,**env):
        for m in self.machines:
            m.cpu.mem_write(BASE,bytes([0xa5])*0x10000);m.env=dict(env)
        self.write(0x801839cc,'f',127);self.write(0x801839d0,'2I',0,0)
        self.write(0x801ab9b0,'3I',0,HEAD,0);self.write(HEAD,'4I',0,0,HEAD,HEAD)
        self.write(0x801ab9bc,'B',0xa5)
        self.write(0x801ab9c0,'14I',*([0xa5a5a5a5]*14))
        self.write(0x801a5bfc,'I',0)
    def compare(self,name,*args,fargs=()):
        a,b=self.machines;left=a.execute(name,args,fargs);right=b.execute(name,args,fargs)
        if left!=right:raise AssertionError(f'{name}: return {left!r} != {right!r}')
        if a.calls!=b.calls:raise AssertionError(f'{name}: services {a.calls!r} != {b.calls!r}')
        addresses=sorted(a.writes|b.writes);start=last=None
        def compare_range(begin,end):
            if begin is None:return
            size=end-begin+1
            if a.cpu.mem_read(begin,size)!=b.cpu.mem_read(begin,size):raise AssertionError(f'{name}: RAM differs at {begin:#x}, length {size}')
        for address in addresses:
            if last is not None and address!=last+1:compare_range(start,last);start=address
            if start is None:start=address
            last=address
        compare_range(start,last);self.counts[name]+=1;self.memory_bytes+=len(addresses);self.calls+=len(a.calls)


def tests(h):
    from verify_frontend_batch04 import fixture,GAME
    table=bytes((i*37+11)&0xff for i in range(1200))
    for mode in (0,1,2,5,15,127,255):
        for character in (0,1,2,3,7,15):
            fixture(h);h.write(0x80174030,'1200B',*table)
            h.write(0x81240000+0x5c0,'B',mode)
            h.write(GAME+0x518,'I',0x81240000)
            h.write(0x801a5b44,'I',GAME)
            h.compare('func_80029518',character)
    for active in (0,1):
        for frozen in (0,0x100,0x10000,0x1000000):
            for slot in (0,3,5):
                for age in (0,109,110,111,128,129,130,255):
                    for locked in (0,1):
                        fixture(h);h.write(SELF+0x7ec,'I',active);h.write(SELF+0x7f0,'2B',slot,(slot+1)%6)
                        h.write(GAME+0x500,'I',frozen)
                        entry=SELF+slot*0x34
                        h.write(entry+0x7f4,'2I',1,locked);h.write(entry+0x7fc,'B',age)
                        h.write(entry+0x800,'2I',0x800f6bc8,0)
                        h.write(entry+0x808,'8f',10.,12.,2.,3.,0.,60.,11.,1.)
                        h.compare('ProcessBouncingText__4COSD',SELF)
    for raw_a in (0,0xFFFFFFFF,0x7FC00001,0x12345678):
        for raw_b in (0,0x80000000,0xA5F10C39):
            h.reset(allocation_pool=True,return_value=0x81501040)
            h.write(0x81500000,'5I',0x11,0x22,0xABCDEF01,0x44,0x55)
            h.write(STACK-0x28,'I',raw_a);h.write(STACK-0x20,'I',raw_b)
            h.compare('func_8007C404',SELF)
    rng_bounce=random.Random(0x5fcbc)
    for case in range(160):
        fixture(h);slot=case%6;entry=SELF+slot*0x34
        h.write(SELF+0x7ec,'I',1);h.write(SELF+0x7f0,'2B',slot,slot)
        h.write(GAME+0x500,'I',0 if case%3 else 0x8000)
        h.write(entry+0x7f4,'2I',0,0);h.write(entry+0x7fc,'B',case%130)
        h.write(entry+0x800,'2I',0x800f6bc8 if case%2 else 0,0x800f6bd0)
        h.write(entry+0x808,'8f',*(rng_bounce.uniform(-100.,100.) for _ in range(8)))
        h.compare('ProcessBouncingText__4COSD',SELF)
    rng=random.Random(0x8007c138)
    for name in ('func_8007C138','func_8007C164','func_8007C914'):
        for ret in (0,1,0x80000000,0xffffffff):h.reset(return_value=ret);h.compare(name)
    for p in (0,RECORD):
        for refs,live in ((0,0),(0,1),(1,0),(1,1),(0xffffffff,0),(0,0xffffffff)):
            h.reset();h.write(SELF,'2I',p,0x13579);h.write(RECORD+0x44,'2I',refs,live)
            h.compare('AUD_EventInstanceActive',SELF)
    for p,flags in [(0,0),(RECORD,0),(RECORD,0x20000),(RECORD,0xffffffff)]:
        h.reset();h.write(SELF,'2I',p,0x7788);h.write(RECORD+0x34,'I',flags);h.compare('func_8007C314',SELF)
    h.reset();h.compare('func_8007C940')
    for name in ('func_8007CA70','func_8007C974'):
        for record,value,redirect in ((0,0,False),(RECORD,0,False),(RECORD,0x81203210,False),(RECORD,0x81203210,True)):
            h.reset(redirect=redirect);h.write(SELF,'2I',0xabcd,record);h.write(RECORD,'I',value);h.write(ALT,'I',0xfedcba98);h.compare(name,SELF)
    for value in (0,1,2,0x80000000,0xffffffff):h.reset();h.compare('func_8007CACC',value)
    for result in (0,1,2,0x80000000,0xffffffff):
        h.reset(status=result);h.write(RECORD+0x38,'I',0x1978);h.compare('func_8007CB14',RECORD)
    values=[0,.25,.5,1,-1,127,2147483520.,2147483648.,4294967040.,4294967296.,float('inf'),-float('inf'),float('nan')]
    values+=[f32(rng.uniform(-100,100)) for _ in range(100)]
    for scale in (0,1,127,-1):
        for value in values:h.reset();h.write(0x801839cc,'f',scale);h.compare('func_8007CB48',fargs=(value,))
    for value in (0,1,2,3,0x80000000,0xffffffff):h.reset();h.compare('func_8007CCF8',value)
    for handle in (0,1,0x1253,0xffffffff):h.reset();h.write(RECORD+0x38,'I',handle);h.compare('func_8007CE98',SELF,RECORD)
    for count in (0,1,2,5):
        for decrement in (False,True):
            h.reset(decrement_count=decrement);h.write(0x801ab9b8,'I',count)
            h.write(HEAD,'4I',0,0x81203000,NODES if count else HEAD,HEAD)
            for i in range(count):
                p=NODES+i*0x20;h.write(p+8,'I',NODES+(i+1)*0x20 if i+1<count else HEAD);h.write(p+0x14,'I',0 if i%2 else RECORD+i*0x50)
            h.compare('func_8007BE70')
    for resource,lookup in ((0,0),(0,1),(1,0),(1,1),(0x80000000,1),(0xffffffff,1)):
        h.reset(lookup=lookup);h.write(BANK,'I',0xabcdef);h.write(DESC,'I',resource);h.compare('func_8007C684',OUT,BANK,DESC,0x1234)
    for paused,count,clear in ((0,0,False),(1,4,False),(0,1,False),(0,4,False),(0,4,True),(0xffffffff,4,True)):
        h.reset(statuses={11:0,12:7,13:0xffffffff},clear_on_update=clear,status_write={11:INSTANCES+0x34})
        h.write(0x801839d0,'I',paused);h.write(SELF,'I',RANGE);h.write(RANGE,'2I',INSTANCES,INSTANCES+count*0x4c)
        for i in range(count):
            p=INSTANCES+i*0x4c;h.write(p+0x34,'2I',0x21000,10+i);h.write(p+0x44,'2I',1,i%3)
        h.compare('func_8007C7E0',SELF,fargs=(f32(.016666667),))


def tests_batch_02(h):
    rng=random.Random(0x800156e4)
    for initialize,selector,count,head in [(i,s,c,p) for i in (0,1,0xffffffff) for s in (0,0xffff,0xffffffff) for c,p in ((0,HEAD),(3,HEAD),(0,0))]:
        h.reset();h.write(0x801ab9b4,'2I',head,count)
        h.write(HEAD,'4I',0x13,0x81203000,0x81203100,0x81203200)
        h.compare('func_8007C060',initialize,selector)
    for initialize in (0,1,0x80000000,0xffffffff):
        for selector in (0,0xffff,0xffffffff):
            h.reset();h.compare('func_8007C890',initialize,selector)
    flags_set=[0,1,2,3,0x20,0x21,0x22,0x40000,0x40020,0x40021,0x40022,0xffffffff]
    flags_set+=[rng.getrandbits(32) for _ in range(40)]
    for flags in flags_set:
        for live,refs,time,delta in ((0,0,1.,.25),(1,0,1.,.25),(1,1,1.,1.),(1,0,-1.,.25),
                (1,0,.125,.25),(1,0,0.,0.),(1,0,float('nan'),.25),(1,0,1.,float('nan')),(0xffffffff,0xffffffff,2.,-.25)):
            h.reset();h.write(RECORD+0x24,'f',time);h.write(RECORD+0x34,'I',flags);h.write(RECORD+0x44,'2I',refs,live)
            h.compare('func_8007C190',RECORD,fargs=(delta,))
    for count in (0,1,2,5):
        for free in range(count+1):
            h.reset();h.write(RANGE,'2I',INSTANCES,INSTANCES+count*0x4c)
            for i in range(count):h.write(INSTANCES+i*0x4c+0x44,'2I',0 if i==free else i%2,0 if i==free else 1-i%2)
            h.compare('func_8007C3A0',RANGE,OUT)
    for refs in (0,1,2,0xffffffff):
        for count in (0,1,2,4):
            for driver_record,driver_refs,deleting in ((0,0,0),(RECORD,0,0),(RECORD,1,3),(RECORD,0,1)):
                h.reset(bank_refs=driver_refs);h.write(SELF,'2I',RANGE,driver_record)
                h.write(RANGE,'5I',INSTANCES,INSTANCES+count*0x4c,0,INSTANCES+count*0x4c,refs)
                h.write(RECORD,'I',0x81203004)
                for i in range(count):h.write(INSTANCES+i*0x4c+0x44,'2I',0xffffffff,1)
                h.compare('func_8007C584',SELF,deleting)
    for first,second,deleting in ((0,0,0),(0,0,3),(0,RECORD,0)):
        h.reset();h.write(SELF,'2I',first,second);h.write(RECORD,'I',0x81203300);h.compare('func_8007C584',SELF,deleting)
    for index in (0,1,3):
        for refs in (0,1,0xffffffff):
            h.reset(start_mutation=True);h.write(BANK,'I',RANGE);h.write(RANGE,'2I',INSTANCES,INSTANCES+4*0x4c)
            h.write(DESC,'2I',0x1911,0x2798);h.write(ALT,'14I',*[rng.getrandbits(32) for _ in range(14)])
            h.write(INSTANCES+index*0x4c+0x44,'I',refs)
            h.compare('func_8007C71C',OUT,BANK,index,DESC,ALT)
    for left,right,tag_a,tag_b in ((0,0,1,1),(RECORD,RECORD,1,1),(RECORD,RECORD,1,2),(0,RECORD,0,1),(RECORD,0,0,1),(RECORD,ALT,3,3)):
        h.reset();h.write(SELF,'2I',left,tag_a);h.write(OUT,'2I',right,tag_b);h.write(RECORD+0x44,'I',5);h.write(ALT+0x44,'I',0xffffffff)
        h.compare('func_8007C274',SELF,OUT)
    h.reset();h.write(SELF,'2I',RECORD,77);h.compare('func_8007C274',SELF,SELF)
    for result,redirect,after in ((0,False,None),(1,False,None),(0xffffffff,True,None),(1,False,0),(0,True,0x73)):
        h.reset(driver_bank=result,create_redirect=redirect,after_initialize=after);h.write(SELF,'2I',RANGE,RECORD)
        h.compare('func_8007C9E4',SELF,0x81203280,0x6789)
    for name in ('func_8007CFF8','func_8007D088'):
        for vector in ((0.,0.,0.),(-0.,-1.,1.),(1.25,-18.5,4096.),(float('inf'),-float('inf'),0.)):
            for mutate in (False,True):
                h.reset(listener_mutation=mutate);h.compare(name,fargs=vector)
    def tree(entries):
        h.write(HEAD+4,'I',NODES if entries else 0)
        # A balanced BST: root 10, lower child 2, upper child 0xfffffff0.
        if entries:
            h.write(NODES,'6I',0,0,NODES+0x20 if entries>1 else 0,NODES+0x40 if entries>2 else 0,10,BANK)
        if entries>1:h.write(NODES+0x20,'6I',0,0,0,0,2,BANK)
        if entries>2:h.write(NODES+0x40,'6I',0,0,0,0,0xfffffff0,BANK)
    for count in (0,1,3):
        for key in (0,1,2,3,9,10,11,0x80000000,0xfffffff0,0xffffffff):
            for success in (0,1):
                h.reset(bank_success=success);tree(count)
                h.compare('func_8007BD64',0x81203020,0x1780,key)
    h.reset(bank_success=0,constructor_null=True);tree(0);h.compare('func_8007BD64',0x81203020,0x1780,37)
    for index in (0,1,2,5):
        for flag in (0,1,0xffffffff):
            h.reset();h.write(SELF+index*0x34+0x68,'I',flag);h.compare('setBackground__9CFrontEnd11BACKGROUNDS',SELF,index)
    for occupied in ([],[0],[21],[0,5,21],list(range(22))):
        for mutate in (False,True):
            h.reset(destroy_mutation=mutate);h.write(SELF+4,'22I',*([0]*22))
            for i in occupied:
                obj=BASE+0x1800+i*0x40;vt=BASE+0x2400+i*0x20
                h.write(SELF+4+i*4,'I',obj);h.write(obj+0x1c,'I',vt)
                h.write(vt+8,'h',(-12,0,16)[i%3]);h.write(vt+0xc,'I',0x81080000)
            h.compare('Shutdown__9CFrontEnd',SELF)
    for index in (0,1,5):
        for name in (b'foo.RAW',b'GFX\\FE\\BG_P2.RAW',b'x'*240+b'.RAW'):
            for result in (0,1,0xffffffff):
                h.reset(texture_result=result);h.write(DESC,str(len(name)+1)+'s',name+b'\0')
                h.compare('FE_Load__FPcUi',SELF,index,DESC)
    for group in (0,1,2,3,255):
        h.reset(fe_results={1:0,2:1,3:0xffffffff,4:0x80000000});h.compare('LoadData__9CFrontEndUc',SELF,group)
    for language in (-1,0,1,2,3,4,5,6):
        for variant in (0,1,0xffffffff):
            for result in (0,1,0xffffffff):
                h.reset(language=language,texture_result=result);h.write(0x801a5bfc,'I',variant)
                h.compare('LoadLoadingScreenData__9CFrontEnd',SELF)


def tests_batch_03(h):
    rng=random.Random(0x80064f5c)
    game=BASE+0x50000;player=BASE+0x10000
    def game_fixture():
        h.write(0x801a5b44,'I',game);h.write(game+0x518,'I',SELF)
        h.write(game+0x2d8d0,'2I',0,0);h.write(game+0x2d894,'I',0x8398)
        h.write(0x800fc960,'I',60)
    h.reset();h.compare('func_80013F80',SELF)
    for slot in range(4):
        h.reset();h.write(SELF,'4I',RECORD,0,ALT,OUT);h.compare('func_800143A8',SELF,slot)
    for multiple in (0,1,0xffffffff):
        for enabled in (0,1,0xffffffff):
            for slot in (0,1,3):
                h.reset();h.write(SELF,'4I',RECORD,0,ALT,RECORD);h.write(SELF+0x10,'I',RECORD);h.write(SELF+0x18,'I',multiple)
                h.write(RECORD+0x68,'I',ALT);h.write(ALT+0x68,'I',0);h.write(OUT+0x48,'I',enabled)
                h.compare('func_8001432C',SELF,OUT,slot)
    for name in ('func_800143B4','func_80014408','func_80014460'):
        for count in (0,1,4):
            h.reset();h.write(SELF+0x10,'I',BASE+0x1800 if count else 0)
            for i in range(count):
                obj=BASE+0x1800+i*0x100;vt=BASE+0x2400+i*0x40
                h.write(obj+0x68,'I',obj+0x100 if i+1<count else 0);h.write(obj+0x70,'I',vt)
                for off in (0x10,0x18,0x20):h.write(vt+off,'h',(-12,0,20)[i%3]);h.write(vt+off+4,'I',0x81080100)
            h.compare(name,SELF)
    h.reset();h.compare('func_800144BC',SELF)
    for mode in (0,1,15,16,21):
        for variant in (0,1,0xffffffff):
            h.reset();game_fixture();h.write(0x801a5bfc,'I',variant);h.write(SELF,'I',mode);h.write(SELF+4+mode*4,'I',RECORD)
            h.write(RECORD+0x1c,'I',ALT);h.write(ALT+0x20,'h',-12);h.write(ALT+0x24,'I',0x81080100)
            h.compare('func_80014F04',SELF)
    for progress in (0,1,2,8,127,255):
        for length in (0,1,2,8,127,255):
            h.reset();h.write(SELF+0x433,'2B',progress,length);h.compare('func_800155BC',SELF)
    for entries in (0,1,3):
        for resource in (0,15,0xffffffff):
            for key in (0,2,3,10,11,0xfffffff0,0xffffffff):
                h.reset();h.write(HEAD+4,'I',NODES if entries else 0)
                if entries:
                    h.write(NODES,'6I',0,0,NODES+0x20 if entries>1 else 0,NODES+0x40 if entries>2 else 0,10,BANK)
                if entries>1:h.write(NODES+0x20,'6I',0,0,0,0,2,BANK)
                if entries>2:h.write(NODES+0x40,'6I',0,0,0,0,0xfffffff0,BANK)
                h.write(DESC,'2I',resource,key);h.compare('func_8007BF28',OUT,DESC)
    for sentinel in (0,1,0xffffffff):
        for initialized in (0,1,0xffffffff):
            for mutate in (False,True):
                h.reset(listener_mutation=mutate);h.write(0x801839d8,'2I',sentinel,initialized)
                h.write(0x801e3a00,'64I',*([0xa5a5a5a5]*64));h.write(0x801839a8,'3f',-1.25,4.5,8.75);h.write(0x801839c0,'3f',9.,0.,-4.)
                h.compare('func_8007CBB0')
    for flags in [0,4,8,0x20,0x2c,0x10000,0x20000,0x80004,0x100008,0x800000,0x400000,0xffffffff]+[rng.getrandbits(32) for _ in range(30)]:
        for mutate in (False,True):
            for name in ('func_8007CD60','func_8007CED8'):
                h.reset(voice_mutation=mutate,start_mutation=True);h.write(SELF+4,'I',ALT);h.write(ALT,'I',0x81203400)
                h.write(RECORD,'3f',1.25,-8.5,16.);h.write(RECORD+0x18,'6f',3.,-2.,5.5,17.,.75,1.25)
                h.write(RECORD+0x30,'2H',150,750);h.write(RECORD+0x34,'3I',flags,0x8211,0x1910)
                h.compare(name,SELF,RECORD)
    for slot in range(4):
        for active in (0,1):
            for charge in (-1.,0.,50.,94.9,95.,97.,100.,110.):
                for direction in (0,1):
                    h.reset();game_fixture();h.write(SELF+0x9ec+slot*4,'I',player)
                    h.write(player+0x87bc+0x18,'f',charge);h.write(player+0x87bc+0x1c,'I',active);h.write(player+0xb3ec,'B',0)
                    bar=SELF+slot*0x14;h.write(bar+0x65c,'I',0);h.write(bar+0x660,'B',11)
                    h.write(bar+0x664,'2f',2.5 if direction else -2.5,0);h.write(bar+0x66c,'I',direction)
                    h.write(SELF+0x770,'2I',0,0);h.compare('ProcessBerserkBar__4COSDUc',SELF,slot)
    for full_latched,cpu,blocked_a,blocked_b in ((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)):
        h.reset();game_fixture();h.write(SELF+0x9ec,'I',player);h.write(player+0x87d4,'f',100.)
        h.write(player+0x87d8,'I',0);h.write(player+0xb3ec,'B',cpu);h.write(SELF+0x65c,'I',full_latched)
        h.write(SELF+0x664,'2f',0,0);h.write(SELF+0x66c,'I',1);h.write(game+0x2d8d0,'2I',blocked_a,blocked_b)
        h.compare('ProcessBerserkBar__4COSDUc',SELF,0)
    for frame in (0,1,10,11,12,254,255):
        h.reset();game_fixture();h.write(SELF+0x9ec,'I',player);h.write(player+0x87d8,'I',1)
        h.write(SELF+0x660,'B',frame);h.compare('ProcessBerserkBar__4COSDUc',SELF,0)
    for charge in (95.,96.,99.,100.,float('inf'),-float('inf'),float('nan')):
        for direction in (0,1):
            h.reset();game_fixture();h.write(SELF+0x9ec,'I',player);h.write(player+0x87d4,'f',charge)
            h.write(player+0x87d8,'I',0);h.write(player+0xb3ec,'B',1)
            h.write(SELF+0x65c,'I',1);h.write(SELF+0x664,'2f',0,0);h.write(SELF+0x66c,'I',direction)
            h.compare('ProcessBerserkBar__4COSDUc',SELF,0)
    for layout in range(4):
        for fps in (40,50,60):
            for timer in (0,1,37,fps*3-1,fps*3,fps*3+1):
                h.reset();game_fixture();h.write(0x800fc960,'I',fps);h.write(0x801a5c9c,'B',layout)
                h.write(0x80183020+layout*0xd8,'4f',.1,.2,.3,.4)
                h.write(SELF+0x9ec,'I',player);h.write(player+0x87e4,'H',timer);h.write(SELF+0x994,'I',0x7f)
                for i in range(fps*3+1):h.write(SELF+0x5c+i*8,'2f',f32(i/200),f32(i/300))
                h.write(SELF+0x6ac,'3I',0x11,0x22,0x33);h.compare('RenderGrabTimer__4COSDUc',SELF,0)
    for slot in range(4):
        for request in (0,1):
            for initialized in (0,1):
                for projection in ((123.,456.,.5),(-10.,5.,0.),(999.,700.,-1.)):
                    h.reset(projection=projection);game_fixture();h.write(game+0x2d534+slot*0x38,'I',player)
                    h.write(player+0x87bc,'B',slot);h.write(SELF+0x92c+slot*4,'I',request)
                    timer=SELF+slot*0x14;h.write(timer+0x93c,'I',initialized);h.write(timer+0x940,'B',99)
                    h.write(timer+0x944,'3f',1.,2.,3.);h.write(player+0xb2f4,'3f',4.,5.,6.);h.write(player+0x869c,'3f',8.,9.,10.)
                    h.compare('RenderBombTimer__4COSDUc',SELF,slot)


def negative_controls(dol,elf):
    """Ensure deliberately incorrect executable code cannot earn a passed report."""
    h=Harness(dol,elf);candidate=h.machines[1];checked=[]
    try:h.write(candidate.symbols['func_80013F80'],'I',0)
    except AssertionError as error:
        if 'executable code' not in str(error):raise
    else:raise AssertionError('Executable fixture write was incorrectly accepted')
    cases=[('return','func_800143A8','386000004e800020',(SELF,0)),
           ('RAM','func_80013F80','380000009003001c4e800020',(SELF,)),
           ('nonvolatile GPR','func_80013F80','39c000004e800020',(SELF,)),
           ('services','func_8007C138','4e800020',())]
    for expected,name,hex_code,args in cases:
        h.reset();h.write(SELF,'I',RECORD)
        address=candidate.symbols[name];code=bytes.fromhex(hex_code);saved=bytes(candidate.cpu.mem_read(address,len(code)))
        candidate.cpu.mem_write(address,code)
        candidate.cpu.ctl_remove_cache(address,address+len(code))
        try:
            try:h.compare(name,*args)
            except AssertionError as error:
                if expected not in str(error):raise
                checked.append(expected)
            else:raise AssertionError('Fault-injected executable was incorrectly accepted: '+expected)
        finally:
            candidate.cpu.mem_write(address,saved)
            candidate.cpu.ctl_remove_cache(address,address+len(code))
    return checked


def main():
    report=ROOT/'build/research/frontend-verification.json';begin_report(report)
    dol=Dol(ROOT/'baserom.dol')
    if dol.sha1!='a88f43e9a1ca1e2c09ad48f106d9341825ac54ab':raise ValueError('Wrong original DOL')
    sources=('research/frontend_candidates.cpp','research/player.ld','include/types.h','tools/verify_frontend_decomp.py','tools/verify_frontend_batch04.py','tools/verify_frontend_batch05.py','tools/verify_frontend_batch06.py','tools/verify_frontend_batch07.py','tools/verify_frontend_batch08.py','tools/verify_frontend_batch09.py','tools/verify_frontend_batch10.py','tools/verify_frontend_batch11.py','tools/ppc_harness.py','tools/dol.py')
    hashes={p:digest(ROOT/p) for p in sources}
    elf,commands=build_candidate();h=Harness(dol,elf);tests(h);tests_batch_02(h);tests_batch_03(h)
    from verify_frontend_batch04 import tests as tests_batch04
    tests_batch04(h)
    from verify_frontend_batch05 import tests as tests_batch05
    tests_batch05(h)
    from verify_frontend_batch06 import tests as tests_batch06
    tests_batch06(h)
    from verify_frontend_batch07 import tests as tests_batch07
    tests_batch07(h)
    from verify_frontend_batch08 import tests as tests_batch08
    tests_batch08(h)
    from verify_frontend_batch09 import tests as tests_batch09
    tests_batch09(h)
    from verify_frontend_batch10 import tests as tests_batch10
    tests_batch10(h)
    from verify_frontend_batch11 import tests as tests_batch11
    tests_batch11(h)
    if not all(h.counts.values()):raise AssertionError('Frontend function lacks comparisons')
    rejected_faults=negative_controls(dol,elf)
    if hashes!={p:digest(ROOT/p) for p in sources}:raise AssertionError('Source changed during verification; rerun')
    data={'status':'passed','dol_sha1':dol.sha1,'function_count':len(h.counts),'total_calls':sum(h.counts.values()),
        'per_function':h.counts,'function_addresses':{n:a for n,(a,_) in FUNCTIONS.items()},
        'source_sha256':hashes,'elf_sha256':digest(elf),
        'object_sha256':digest(ROOT/'build/research/frontend_candidates.o'),'build_commands':commands,
        'ram_bytes_compared':h.memory_bytes,'external_calls_compared':h.calls,
        'negative_controls_rejected':rejected_faults,
        'executable_fixture_guard':'verified',
        'scope':__doc__,'matching':'not_claimed','register_ram_mismatches':0}
    report.write_text(json.dumps(data,indent=2)+'\n');print('Frontend/audio original PPC verification:',len(h.counts),'functions,',sum(h.counts.values()),'calls, zero defined register/RAM differences.')


if __name__=='__main__':main()
