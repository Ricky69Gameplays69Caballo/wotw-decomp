// Small wrappers. 0x800CDA54 releases an object's resource (0x800CD4C4 on its first word) unless the owner's keep
// flag (+0x13C) is set. 0x800CDA84 / 0x800CDAAC allocate / free from the game heap (handle in small-data 0x802594E0)
// with OSAllocFromHeap (0x800897C8) / OSFreeToHeap (0x800898C4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define HEAP W(0x802613A0u - 0x7EC0)

extern "C" {
void func_800CD4C4(uint32_t res);
void *func_800897C8(uint32_t heap, uint32_t size);              // OSAllocFromHeap
void func_800898C4(uint32_t heap, void *p);                     // OSFreeToHeap
}

extern "C" void func_800CDA54(uint32_t *obj, uint8_t *owner) {
    if (*(volatile uint8_t *)(owner + 0x13C) == 0)
        func_800CD4C4(*(volatile uint32_t *)obj);
}

extern "C" void *func_800CDA84(uint32_t size) {
    return func_800897C8(HEAP, size);
}

extern "C" void func_800CDAAC(void *p) {
    func_800898C4(HEAP, p);
}
