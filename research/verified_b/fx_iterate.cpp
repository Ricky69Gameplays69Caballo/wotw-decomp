// Effect-pool iteration (0x800BB1E8, func_800BB1E8): runs the update callback over every live 0xE8-byte instance (freeing the
// ones already marked dead, marking the ones the callback retires), then the emitter callback over every 32-byte emitter
// slot; a callback that removes an emitter makes the loop revisit the same index.
#include <stdint.h>
extern "C" {

typedef int (*InstanceFn)(uint8_t *inst, uint8_t *params, uint8_t *state);
typedef void (*EmitterFn)(uint8_t *def, uint8_t *link, uint8_t *data, uint32_t id, uint32_t index, uint32_t kind);

void func_800BB0A0(uint32_t index);      // free instance

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define G ((uint8_t *)0x801F7D64u)

void func_800BB1E8(EmitterFn emitter, InstanceFn update) {
    uint32_t i;

    if (update) {
        uint32_t off = 0;
        for (i = 0; i < W(G, 0x28); i++, off += 0xE8) {
            uint8_t *inst = (uint8_t *)W(G, 0x10) + off;
            if ((int32_t)W(inst, 0xE0) == 0xFFFF) {
                func_800BB0A0(i & 0xFFFF);
                off -= 0xE8;
                i--;
            } else if (update(inst, (uint8_t *)W(G, 8) + H(G, 0xC) * i, inst + 0x9C)) {
                W(W(G, 0x10) + off, 0xE0) = 0xFFFF;
            }
        }
    }
    if (emitter) {
        for (i = 0; i < W(G, 0x20); i++) {
            uint8_t *e = (uint8_t *)W(G, 0x1C) + i * 32;
            uint32_t idx = H(e, 0x1C);
            uint32_t before = W(G, 0x20);
            emitter((uint8_t *)W(G, 0x18) + idx * 0x1C, (uint8_t *)W(G, 0x14) + idx * 4, (uint8_t *)W(G, 0) + H(G, 4) * idx,
                    H(W(G, 0x1C) + i * 32, 0), i & 0xFFFF, B(e, 0x1E));
            if (W(G, 0x20) != before) i--;
        }
    }
}
}
