typedef unsigned int u32;
typedef unsigned char u8;

extern "C" __attribute__((section(".text.func_800C6E38"))) u32 func_800C6E38(const volatile u32 *stream) {
    const u32 buffer_index = stream[0x64 / 4] == 0;
    const volatile u8 *buffer = (const volatile u8 *)stream[0x54 / 4 + buffer_index];
    u32 offset = 0x7FF8;
    for (;;) {
        // The original loop exits once its decremented scan pointer reaches
        // the buffer base, so the two bytes at offset zero are never tested.
        if (offset == 0) break;
        if (buffer[offset] != 0 && buffer[offset + 1] != 0) return offset + 8;
        offset -= 8;
    }
    return (u32)stream + 0x54;
}
