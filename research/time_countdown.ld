SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    sprintf = 0x800825F8;
    . = 0x80029FFC;
    .text.TIME_GetCountdownTimeString__FPci : { *(.text.TIME_GetCountdownTimeString__FPci) }
}
