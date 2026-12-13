// Sound bank registration (0x800BF520, func_800BF520): asks the size callback for the bank file size, takes the last free
// slot of the 128-entry bank table, creates a bank instance, allocates the bank memory (through the caller's allocator or a
// one-shot override installed beforehand), records name / path / priority and kicks the loader. Returns the bank memory
// or 0 after reporting why it failed.
#include <stdint.h>
extern "C" {

typedef int32_t (*SizeFn)(const char *name);
typedef void *(*AllocFn)(uint32_t align, int32_t size);
typedef void *(*AllocExFn)(uint32_t align, int32_t size, uint32_t user);

int func_800825F8(char *buf, const char *fmt, ...);    // sprintf
void func_800BF4C4(const char *msg);                    // report
uint8_t *func_800BF25C(void);                           // new bank instance
void func_800BF340(void);                               // release instance
char *func_80082AD4(char *dst, const char *src);        // strcpy
int func_800BF39C(int a);                               // loader idle
void func_800BF728(void);                               // start loader

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define gAllocOverride (*(AllocExFn *)0x80259F40u)
#define gAllocUser (*(uint32_t *)0x80259708u)
#define gBankSlots ((uint8_t *)0x80254C78u)

void *func_800BF520(const char *name, const char *path, int32_t prio, SizeFn getSize, AllocFn alloc) {
    char msg[0x200];
    int32_t size;
    uint8_t *slot;
    uint8_t *inst;
    void *buf;
    AllocExFn over;
    int k;

    if (!getSize) {
        func_800825F8(msg, (const char *)0x800F8AC0u, name);
        goto report;
    }
    size = getSize(name);
    if (size == 0 || size == -1) {
        func_800825F8(msg, (const char *)0x800F8B04u, name);
        goto report;
    }
    if (!alloc && !gAllocOverride) {
        func_800825F8(msg, (const char *)0x800F8B50u, prio);   // format has no conversions; r5 still holds prio
        goto report;
    }
    for (k = 0; k < 0x80; k++)
        if (W(gBankSlots, k * 8) == 0) slot = gBankSlots + k * 8;
    if (prio == 0) {
        func_800825F8(msg, (const char *)0x800F8B88u, prio);
        goto report;
    }
    inst = func_800BF25C();
    if (!inst) {
        func_800825F8(msg, (const char *)0x800F8BC4u, name);
        func_800BF4C4(msg);
        func_800BF340();
        return 0;
    }
    over = gAllocOverride;
    if (!over) {
        buf = alloc(0x40, size);
        W(inst, 0x318) = (uint32_t)alloc;
        W(inst, 0x31C) = 0;
        W(slot, 4) = 0;
    } else {
        buf = over(0x40, size, gAllocUser);
        W(inst, 0x31C) = (uint32_t)gAllocOverride;
        W(inst, 0x318) = 0;
        W(slot, 4) = gAllocUser;
        gAllocOverride = 0;
    }
    W(slot, 0) = (uint32_t)buf;
    if (!buf) {
        func_800825F8(msg, (const char *)0x800F8BF8u, name);
        goto report;
    }
    W(inst, 0x30C) = prio;
    W(inst, 0x324) = (uint32_t)buf;
    W(inst, 0x310) = 0;
    W(inst, 0x300) = 0;
    W(inst, 0x304) = 0;
    W(inst, 0x308) = 0;
    func_80082AD4((char *)inst, name);
    func_80082AD4((char *)inst + 0x100, path);
    if (func_800BF39C(0)) func_800BF728();
    return buf;

report:
    func_800BF4C4(msg);
    return 0;
}
}
