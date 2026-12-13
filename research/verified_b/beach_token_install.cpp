// Beach event token installer (0x80068F14, full 0x94 bytes): walks the active geometry's text tokens
// (0x800B1B00 begin / 0x800B1EC4 next) and writes the event's token bytes (+0x3F40..) into byte 3 of each entry.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

struct TokenIter {
    uint8_t head[0x28];
    int count;
    uint8_t *entries;
    uint8_t rest[0x14];
};

extern "C" {
void func_800B1B00(uint32_t geometry, TokenIter *it, int kind);
int func_800B1EC4(TokenIter *it);

void func_80068F14(uint8_t *self) {
    uint8_t *src = self + 0x3F40;
    TokenIter it;
    func_800B1B00(W(W(0x801A5B44u) + 0x1E8) + self[0x3F21] * 0x9C, &it, 2);
    while (func_800B1EC4(&it) != 0) {
        uint8_t *e = it.entries;
        for (int i = 0; i != it.count; i++) {
            e[3] = *src++;
            e += 4;
        }
    }
}
}
