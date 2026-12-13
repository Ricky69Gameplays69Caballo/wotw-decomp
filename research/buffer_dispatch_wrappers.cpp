typedef unsigned int u32;

extern "C" void func_800CCDA0(void *buffer, u32 byte_count);
extern "C" void func_800CCDF4(void *buffer, u32 byte_count);

extern "C" void func_800C22B8(void *buffer, u32 element_count) {
    if (buffer != 0) func_800CCDA0(buffer, element_count << 1);
}

extern "C" void func_800C22E4(void *buffer, u32 element_count) {
    if (buffer != 0) func_800CCDF4(buffer, element_count << 1);
}
