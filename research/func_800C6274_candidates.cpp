typedef unsigned int u32;
typedef unsigned char u8;

extern "C" int DVDFastOpen(const char *path, void *file_info);
extern "C" void func_800C03A8(const char *format, ...);
extern "C" void func_800C0460(const char *format, ...);

extern "C" __attribute__((section(".text.func_800C6274"))) int func_800C6274(const char *path, u32 buffer_size, u32 read_mode) {
    volatile u32 *slot_busy = (volatile u32 *)0x80209220;
    volatile u32 *slot_index = (volatile u32 *)0x802092A0;
    volatile u32 *next_slot = (volatile u32 *)0x80209300;
    volatile u8 *file_info = (volatile u8 *)0x80209224;
    if (*slot_busy != 0) {
        func_800C03A8((const char *)0x800F9B0C);
        return -1;
    }
    *slot_busy = 1;
    *slot_index = 0;
    *next_slot = 0;

    if (DVDFastOpen(path, (void *)file_info) == 0) {
        func_800C03A8((const char *)0x800F9B30, (u32)path);
        return -1;
    }
    func_800C0460((const char *)0x800F9B50, (u32)path);
    const u32 file_size = *(volatile u32 *)(file_info + 0x34);
    if (file_size == 0) {
        func_800C03A8((const char *)0x800F9B74);
        return -1;
    }

    *(volatile u32 *)(file_info + 0x68) = (file_size + 0x1Fu) & ~0x1Fu;
    *(volatile u32 *)(file_info + 0x70) = buffer_size;
    *(volatile u32 *)(file_info + 0x74) = read_mode;
    *(volatile u32 *)(file_info + 0x80) = 0;
    volatile u8 *buffer = (volatile u8 *)*(volatile u32 *)(file_info + 0x4C);
    for (u32 i = 0; i < 0x10000; ++i) buffer[i] = 0;

    if (DVDFastOpen(path, (void *)(file_info + 0xA0)) == 0) {
        func_800C03A8((const char *)0x800F9B30, (u32)path);
        return -1;
    }
    func_800C03A8((const char *)0x800F9B50, (u32)path);
    return 0;
}
