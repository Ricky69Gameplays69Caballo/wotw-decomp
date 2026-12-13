typedef unsigned int u32;
typedef unsigned char u8;
typedef int s32;

extern "C" void func_800CDAD4(void *record);

static void update_scene_value(const void *object, u32 value, u32 field) {
    const u32 index = *(const volatile u32 *)((const volatile u8 *)object + 0x18);
    volatile u32 *record = (volatile u32 *)(0x80243580 + index * 0x60);
    s32 clamped = (s32)value;
    if (clamped < 0) clamped = 0;
    else if (clamped > 0x7F) clamped = 0x7F;
    *(volatile u32 *)((volatile u8 *)record + field) = (u32)clamped;
    func_800CDAD4((void *)record);
    record[1] |= 0x40000000;
}

extern "C" __attribute__((section(".text.func_800CEB8C")))
void func_800CEB8C(const void *object, u32 value) {
    update_scene_value(object, value, 0x14);
}

extern "C" __attribute__((section(".text.func_800CEBF8")))
void func_800CEBF8(const void *object, u32 value) {
    update_scene_value(object, value, 0x18);
}
