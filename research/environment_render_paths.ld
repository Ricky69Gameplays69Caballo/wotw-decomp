SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  PROVIDE(PSR_SetCurrentLightingEnv = 0x800B5D58);
  PROVIDE(PSR_SetObjectAlpha = 0x800B1F58);
  PROVIDE(PSR_ReturnGeometryFromID = 0x800B6CC8);
  PROVIDE(SetRotation__10CRotMatrixG5Vec3Ff = 0x800045B8);
  PROVIDE(MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix = 0x80003E88);
  PROVIDE(MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20 = 0x80003F00);
  PROVIDE(PSR_ClipAndAddObjectToRenderList = 0x800B8B68);
  PROVIDE(MISC_RenderShadow = 0x80079B5C);
  . = 0x810E5000;
  .text.render_objects_verified_paths : { *(.text.render_objects_verified_paths) }
  .text : { *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .bss : { *(.bss .bss.*) *(COMMON) }
}
