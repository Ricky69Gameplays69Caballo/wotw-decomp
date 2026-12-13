typedef unsigned int u32;

extern "C" void DCFlushRange(void *address, u32 size);
extern "C" u32 func_800C0DE8(void *address, u32 size);
extern "C" u32 func_800C0D88(void);
extern "C" void ARQPostRequest(void *queue, u32 owner, u32 type, u32 priority, u32 source, u32 destination, u32 size, void *callback);
extern "C" void func_800C03A8(const char *format, ...);

extern "C" __attribute__((section(".text.func_800C6D68"))) void func_800C6D68(volatile u32 *stream) {
    const u32 read_offset = stream[0x94 / 4];
    const u32 transfer_size = 0x8000 - read_offset;
    const u32 buffer_index = stream[0x64 / 4] == 0;
    const u32 state = stream[0x90 / 4];
    stream[0x68 / 4] = transfer_size;

    if (state != 0) {
        func_800C03A8((const char *)0x800F9C48);
        return;
    }

    const u32 destination_base = stream[(buffer_index ? 0x60 : 0x5C) / 4];
    const u32 destination = destination_base + read_offset;
    const u32 source = stream[0x9C / 4];
    DCFlushRange((void *)source, transfer_size);
    func_800C0DE8((void *)source, transfer_size);
    const u32 channel = func_800C0D88();
    const u32 queue = 0x80204534 + channel * 0x20;
    ARQPostRequest((void *)queue, 0, 0, 1, source, destination, transfer_size, (void *)0x800C68C8);
}
