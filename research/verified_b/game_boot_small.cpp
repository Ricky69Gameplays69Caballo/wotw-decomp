// Small DUN_Main helpers: the two OS callbacks registered by the boot init (0x8000CDA4 / 0x8000CDCC forward the
// reset / power events to the two global handler objects at 0x800FC1F0 / 0x800FC218), and the language string
// lookup at 0x8000FFD4 (0xFF-byte entries in 0x110EE-byte language banks at 0x8010D139, or the fallback string at
// 0x8010F515 when the id is not valid).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" {
void func_80008BA0(uint32_t obj);
void func_80009234(uint32_t obj);
int func_80010054(int id);

void func_8000CDA4(void) {
    func_80008BA0(W(0x800FC1F0u));
}

void func_8000CDCC(void) {
    func_80009234(W(0x800FC218u));
}

uint32_t func_8000FFD4(int id) {
    if (func_80010054(id) == 0)
        return 0x8010F515u;
    return B(0x8010D138u) * 0x110EEu + (uint32_t)(id * 0xFF) + 0x8010D139u;
}
}
