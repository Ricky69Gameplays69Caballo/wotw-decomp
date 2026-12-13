typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;

extern "C" void func_800CDAD4(void *record);

extern "C" __attribute__((section(".text.func_800CDB90")))
void func_800CDB90(void) {
    volatile u8 *record = (volatile u8 *)0x80243580;
    for (u32 i = 0; i < 64; ++i, record += 0x60) {
        *(volatile u32 *)(record + 0x04) = 0x50000000;
        *(volatile u32 *)(record + 0x08) = 0;
        *(volatile u32 *)(record + 0x0C) = (u32)-960;
        *(volatile u32 *)(record + 0x10) = (u32)-960;
        *(volatile u32 *)(record + 0x14) = 0x40;
        *(volatile u32 *)(record + 0x18) = 0x7F;
        *(volatile u32 *)(record + 0x1C) = 0;
        for (u32 offset = 0x38; offset <= 0x5C; offset += 4)
            *(volatile u16 *)(record + offset) = 0;
        func_800CDAD4((void *)record);
    }
    *(volatile u32 *)0x80259E98 = 0;
    *(volatile u32 *)0x80259E9C = 0;
    *(volatile u32 *)0x80259EA0 = 1;
}
