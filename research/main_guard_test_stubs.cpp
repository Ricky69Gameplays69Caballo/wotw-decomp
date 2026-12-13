typedef unsigned int u32;

static void record_constructor(u32 id) {
    volatile u32 *count = (volatile u32 *)0x81602000;
    volatile u32 *log = (volatile u32 *)0x81602100;
    log[*count] = id;
    *count += 1;
}

#define CTOR_STUB(n) \
    extern "C" __attribute__((section(".text.ctor_stub_" #n))) \
    void ctor_stub_##n(void) { record_constructor(n); }

CTOR_STUB(0)
CTOR_STUB(1)
CTOR_STUB(2)
CTOR_STUB(3)
