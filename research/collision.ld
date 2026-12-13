/* Isolated behavioral test for collision & vector-math decompilation candidates.
 * The original executable (baserom.dol) remains untouched at 0x80000000..0x80200000.
 */
ENTRY(COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb)

sqrt = 0x800810e4;
memset = 0x80082874;
memcpy = 0x800827d0;
PostEvent__13CEventManagerUiUiUi = 0x80003604;
gs_pCOL_MallocFUNC = 0x800fc1a0;
lbl_800FC1A8 = 0x800fc1a8;
g_pGameGlob = 0x801a5b44;
lbl_801A5C28 = 0x801a5c28;
lbl_801A5C2C = 0x801a5c2c;
DUN_RandomNumber__Fii = 0x80004c04;
sinf = 0x800814ec;
cosf = 0x800813ec;
func_800811DC = 0x800811dc;
ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc = 0x80030768;
GetPlayerWeaponAttack__7CPlayerP5Vec3FPf = 0x80043088;
g_frameRate = 0x800fc960;
lbl_8017B7A8 = 0x8017b7a8;
lbl_8017B340 = 0x8017b340;
lbl_8017B9DC = 0x8017b9dc;
lbl_8017B574 = 0x8017b574;
lbl_8017BC10 = 0x8017bc10;
lbl_8017C2AC = 0x8017c2ac;
lbl_8017BE44 = 0x8017be44;
lbl_8017C714 = 0x8017c714;
lbl_8017C948 = 0x8017c948;
lbl_8017C078 = 0x8017c078;
lbl_8017C4E0 = 0x8017c4e0;
PSR_ReturnGeometryFromID = 0x800B6CC8;
StartLevelSound__6CAudioi = 0x8007B7F4;
CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv = 0x8004DFCC;
SwitchDeadFlamerOn__8CHazardsUc = 0x8002EB00;
DamagePlayer__12CPlayerStatsfb = 0x80047590;
SAVE_UnlockCostume__FUcUc = 0x800299AC;
TXT_GetString__FUs = 0x8000FFD4;
CreateCostumeToken__12CEnvironmentP5Vec3FT1 = 0x8002E3D8;
StartBouncingText__4COSDPcT1ffbT5 = 0x8005FB44;
StartGenericSound__6CAudioi = 0x8007B844;
PSR_ClipAndAddObjectToRenderList = 0x800B8B68;
PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver = 0x800B6D8C;
musunk_FUN_8007c2f0 = 0x8007c2f0;
lbl_800F3E3C = 0x800F3E3C;
lbl_8017DDC2 = 0x8017DDC2;

SECTIONS {
    . = 0x81000000;
    .text : { *(.text*) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) }
}
