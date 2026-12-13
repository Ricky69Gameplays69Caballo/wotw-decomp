typedef unsigned int u32;
typedef int s32;
typedef float f32;
extern "C" void func_800C5AEC(u32 slot_index, f32 resource_value);
extern "C" void func_800C5BB0(u32 slot_index);

// Sweep the 64 renderer resource records and dispatch the required cleanup.
extern "C" __attribute__((section(".text.func_800C5504")))
void func_800C5504(void) {
    volatile unsigned char *table = (volatile unsigned char *)0x8020741C;
    for (u32 i = 0; i < 64; ++i) {
        volatile unsigned char *record = table + 0x40 + i * 0x64;
        if (*(volatile u32 *)(record + 0x1C) == 0)
            continue;
        if (*(volatile s32 *)(record - 0x3C) != -1 ||
            *(volatile u32 *)(record + 0x10) != 0) {
            func_800C5AEC(i, *(volatile f32 *)(record + 0x04));
        } else if (*(volatile u32 *)(record + 0x00) == 1) {
            func_800C5BB0(i);
        }
    }
}
