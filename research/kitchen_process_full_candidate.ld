ENTRY(Process__10CKitchenSE)
SECTIONS {
  . = 0x813F0000;
  .text.Process__10CKitchenSE : { KEEP(*(.text.Process__10CKitchenSE)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  u8FramesPerSecond = 0x800FC960;
  ResetTextures__10CKitchenSEb = 0x8006E650;
  PSR_ReturnGeometryFromID = 0x800B6CC8;
  RandomGeometryOffset__Fv = 0x80004B70;
  UnFreezePlayer__11CPlayerAnim = 0x8003BBE0;
  TIME_GetElapsedGameTime__Fv = 0x80029FF0;
  AddControlPoint__7CCameraP5Vec3FT1b = 0x8002B2E8;
  RemoveControlPoint__7CCameraUc = 0x8002B37C;
  StartLevelSound__6CAudioi = 0x8007B7F4;
  musunk_FUN_8007c274 = 0x8007C274;
  musunk_FUN_8007c2f0 = 0x8007C2F0;
  CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv = 0x8004DFCC;
  func_8004DFCC = 0x8004DFCC;
  StopEvent__6CAudioPv = 0x8007B9D4;
  BoundedRandom__FUlUl = 0x80004C18;
  func_800B1B00 = 0x800B1B00;
  func_800B1EC4 = 0x800B1EC4;
}
