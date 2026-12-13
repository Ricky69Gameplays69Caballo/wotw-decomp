SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6D68;
  .text : { *(.text.func_800C6D68) *(.text.align32) *(.text.channel_queue) }
}
