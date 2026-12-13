// Music stream open (0x800BF728). After resetting the stream (0x800BF2B8) it opens the file of the stream state at
// 0x80254840 through its callbacks: asynchronously (+0x310, completion 0x800BF7DC) when +0x300 is set, otherwise
// synchronously (+0x30C) and then completes immediately (0x800BF7DC(1)). A failed open formats the error message
// (0x800F8C2C with the file name) for 0x800BF4C4 and shuts the stream (0x800BF340).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define STREAM 0x80254840u

extern "C" {
void func_800BF2B8(void);
void func_800BF7DC(int ok, ...);
int func_800825F8(char *buf, const char *fmt, ...);             // sprintf
void func_800BF4C4(const char *msg);
void func_800BF340(void);
}

extern "C" void func_800BF728(void) {
    char msg[0x200];
    func_800BF2B8();
    if (W(STREAM + 0x300) != 0) {
        if (((int (*)(uint32_t, uint32_t, void *))W(STREAM + 0x310))(STREAM, W(STREAM + 0x324), (void *)0x800BF7DCu) != 0)
            return;
    } else {
        if (((int (*)(uint32_t, uint32_t))W(STREAM + 0x30C))(STREAM, W(STREAM + 0x324)) != 0) {
            func_800BF7DC(1);
            return;
        }
    }
    func_800825F8(msg, (const char *)0x800F8C2Cu, STREAM);
    func_800BF4C4(msg);
    func_800BF340();
}
