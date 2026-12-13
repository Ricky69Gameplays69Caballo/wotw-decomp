typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef signed short s16;

extern "C" __attribute__((section(".text.func_800CDAD4")))
void func_800CDAD4(volatile u8 *record) {
    const u32 first = *(volatile u32 *)(record + 0x14);
    const u32 second = *(volatile u32 *)(record + 0x18);
    const u32 first_reverse = 0x7F - first;
    const u32 second_reverse = 0x7F - second;
    const volatile u8 *curve = (const volatile u8 *)0x8018E3D0;

    if (*(volatile u32 *)0x80259EA0 == 3) {
        const volatile s16 *samples = (const volatile s16 *)(curve + 0x98C);
        *(volatile u32 *)(record + 0x20) = samples[first];
        *(volatile u32 *)(record + 0x24) = samples[first_reverse];
        *(volatile u32 *)(record + 0x28) = samples[second_reverse];
        *(volatile u32 *)(record + 0x2C) = samples[second];
        samples = (const volatile s16 *)(curve + 0xA8C);
        *(volatile u32 *)(record + 0x30) = samples[first_reverse];
        *(volatile u32 *)(record + 0x34) = samples[first];
    } else {
        const volatile u32 *samples = (const volatile u32 *)(curve + 0x78C);
        *(volatile u32 *)(record + 0x20) = samples[first];
        *(volatile u32 *)(record + 0x24) = samples[first_reverse];
        *(volatile u32 *)(record + 0x28) = samples[second_reverse];
        *(volatile u32 *)(record + 0x2C) = samples[second];
    }
}
