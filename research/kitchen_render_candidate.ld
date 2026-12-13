ENTRY(Render__10CKitchenSE)
SECTIONS {
  . = 0x81010000;
  .text.Render__10CKitchenSE : { KEEP(*(.text.Render__10CKitchenSE)) }
  g_pGameGlob = 0x801A5B44;
  PSR_ClipAndAddObjectToRenderList = 0x800B8B68;
  PSR_SetObjectAlpha = 0x800B1F58;
}
