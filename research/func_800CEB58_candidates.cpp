typedef unsigned int u32;
typedef unsigned char u8;

extern "C" __attribute__((section(".text.func_800CEB58")))
void func_800CEB58(const void *object, u32 value) {
    if (*(volatile u32 *)0x80259EA0 == 3) return;

    const u32 index = *(const volatile u32 *)((const volatile u8 *)object + 0x18);
    volatile u32 *record = (volatile u32 *)(0x80243580 + index * 0x60);
    record[4] = value;
    record[1] |= 0x40000000;
}
