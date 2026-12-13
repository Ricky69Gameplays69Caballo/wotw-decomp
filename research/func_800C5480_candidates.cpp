typedef unsigned int u32;
typedef float f32;

// Initialize the renderer resource record while preserving its opaque word at +0x10.
extern "C" __attribute__((section(".text.func_800C5480")))
void func_800C5480(volatile unsigned char *record) {
    volatile u32 *words = (volatile u32 *)record;
    volatile f32 *floats = (volatile f32 *)record;
    words[0x00 / 4] = 0xFFFFFFFFu;
    words[0x04 / 4] = 0xFFFFFFFFu;
    floats[0x08 / 4] = 1.0f;
    floats[0x0C / 4] = 100000.0f;
    floats[0x14 / 4] = 0.0f;
    floats[0x18 / 4] = 0.0f;
    floats[0x1C / 4] = 0.0f;
    floats[0x20 / 4] = 0.0f;
    floats[0x24 / 4] = 0.0f;
    floats[0x28 / 4] = 0.0f;
    words[0x2C / 4] = 1;
    floats[0x30 / 4] = 0.0f;
    floats[0x34 / 4] = 0.0f;
    words[0x38 / 4] = 1;
    words[0x3C / 4] = 1;
    words[0x40 / 4] = 0;
    floats[0x44 / 4] = 1.0f;
    words[0x48 / 4] = 0;
    words[0x4C / 4] = 0;
    words[0x50 / 4] = 0;
    words[0x54 / 4] = 0;
    words[0x58 / 4] = 0;
    words[0x5C / 4] = 0;
}
