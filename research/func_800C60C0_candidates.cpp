typedef unsigned int u32;

extern "C" void func_800C0460(const char *format, u32 value);

extern "C" __attribute__((section(".text.func_800C60C0"))) void func_800C60C0(u32 buffer_parameter) {
    const u32 arena_base = *(volatile u32 *)0x80259734;
    const u32 global_buffer = *(volatile u32 *)0x80259738;
    const u32 stream_buffer = arena_base + 0x10000;
    const u32 descriptor_buffer = global_buffer + buffer_parameter - 0x20000;
    volatile u32 *descriptor = (volatile u32 *)0x8020921C;

    func_800C0460((const char *)0x800F9A98, arena_base);
    func_800C0460((const char *)0x800F9AB0, global_buffer);

    descriptor[0x5C / 4] = descriptor_buffer;
    descriptor[0x54 / 4] = stream_buffer;
    descriptor[0x58 / 4] = stream_buffer + 0x8000;
    descriptor[0x9C / 4] = stream_buffer + 0x10000;
    descriptor[0x60 / 4] = descriptor_buffer + 0x8000;

    descriptor[0] = 0;
    descriptor[0x48 / 4] = 0;
    descriptor[0x44 / 4] = 0;
    descriptor[0x4C / 4] = 0;
    descriptor[0x50 / 4] = 0;
    descriptor[0x64 / 4] = 0;
    descriptor[0x04 / 4] = 0;
    descriptor[0x68 / 4] = 0;
    descriptor[0x6C / 4] = 0;
    descriptor[0x70 / 4] = 0;
    descriptor[0x74 / 4] = 0;
    descriptor[0x78 / 4] = 0;
    descriptor[0x7C / 4] = 0;
    descriptor[0x80 / 4] = 0;
    descriptor[0x84 / 4] = 0;
    descriptor[0x8C / 4] = 0;
    descriptor[0x90 / 4] = 0;
    descriptor[0x98 / 4] = 0;
    descriptor[0xA0 / 4] = 0;
    descriptor[0xA4 / 4] = 0;
    descriptor[0xE4 / 4] = 0;
    descriptor[0xEC / 4] = 0;
    descriptor[0x88 / 4] = 0;

    func_800C0460((const char *)0x800F9AC8, descriptor_buffer);
    func_800C0460((const char *)0x800F9AE8, descriptor_buffer + 0x8000);
}
