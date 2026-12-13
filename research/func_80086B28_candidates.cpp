typedef unsigned int u32;

extern "C" __attribute__((section(".text.func_80086B28")))
void func_80086B28(void) {
    volatile u32 *table = (volatile u32 *)0x800EEAC0;
    u32 count = table[0];

    if (count == 0xFFFFFFFFu) {
        count = 0;
        if (table[1] != 0) {
            volatile u32 *entry = table + 1;
            do {
                ++entry;
                ++count;
            } while (*entry != 0);
        }
    }

    while (count != 0) {
        void (*constructor)(void) = (void (*)(void))table[count];
        --count;
        constructor();
    }
}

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
CTOR_STUB(4)
CTOR_STUB(5)
CTOR_STUB(6)
CTOR_STUB(7)
