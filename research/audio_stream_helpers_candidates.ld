SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810D0000;
  .text.func_8007DE68 : { *(.text.func_8007DE68) }
  . = 0x810D0100;
  .text.func_8007DE8C : { *(.text.func_8007DE8C) }
  . = 0x810D0200;
  .text.func_8007D120 : { *(.text.func_8007D120) }
  . = 0x810D0300;
  .text.func_8007D198 : { *(.text.func_8007D198) }
  . = 0x810D0400;
  .text.func_8007D1A8 : { *(.text.func_8007D1A8) }
  . = 0x810D0580;
  .text.audio_reader_float_sync_tail_path : { *(.text.audio_reader_float_sync_tail_path) }
  . = 0x810D0600;
  .text : { *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .bss : { *(.bss .bss.*) *(COMMON) }
  . = 0x810E0000;
  .text.audio_reader_unsupported_mode : { *(.text.audio_reader_unsupported_mode) }
  . = 0x810E1000;
  .text.audio_reader_supported_mode : { *(.text.audio_reader_supported_mode) }
  . = 0x810E2000;
  .text.audio_reader_command_dispatch_path : { *(.text.audio_reader_command_dispatch_path) }
  . = 0x810E3000;
  .text.audio_reader_payload_handlers : { *(.text.audio_reader_payload_handlers) }
  . = 0x810E4000;
  .text.audio_reader_aram_cache_paths : { *(.text.audio_reader_aram_cache_paths) }
  . = 0x810E5000;
  .text.audio_reader_opcode6_path : { *(.text.audio_reader_opcode6_path) }
  . = 0x810E6000;
  .text.audio_reader_restore_preamble_path : { *(.text.audio_reader_restore_preamble_path) }
  . = 0x810E7000;
  .text.audio_reader_opcode8_status_path : { *(.text.audio_reader_opcode8_status_path) }
  . = 0x810E8000;
  .text.audio_reader_opcode11_record_path : { *(.text.audio_reader_opcode11_record_path) }
  . = 0x810E9000;
  .text.audio_reader_opcode12_records_path : { *(.text.audio_reader_opcode12_records_path) }
  . = 0x810EA000;
  .text.audio_reader_opcode14_stop_path : { *(.text.audio_reader_opcode14_stop_path) }
  . = 0x810EB000;
  .text.func_8007DECC : { *(.text.func_8007DECC) }
  . = 0x810EC000;
  .text.audio_reader_float_restore_path : { *(.text.audio_reader_float_restore_path) }
}
