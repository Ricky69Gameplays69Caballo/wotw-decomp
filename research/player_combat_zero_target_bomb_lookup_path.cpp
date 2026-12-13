#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetBombLookupInput {
    uint32_t instance;
    uint32_t object_index;
};

struct Func8004AFACZeroTargetBombLookupOutput {
    uint32_t route;
    uint32_t is_bomb;
};

typedef uint32_t (*BombClassifier)(void *, void *);

// Reconstructs the zero-target property lookup and bomb-classifier call at
// 0x8004C1BC-0x8004C1EC. The independently verified DOL classifier remains a
// dependency; this path reproduces its caller's table address and timer gate.
void Func8004AFACZeroTargetBombLookupPath(
    const Func8004AFACZeroTargetBombLookupInput *input,
    Func8004AFACZeroTargetBombLookupOutput *output) {
    uint8_t *gameGlobal = *reinterpret_cast<uint8_t *volatile *>(0x801A5B44u);
    uint8_t *table = *reinterpret_cast<uint8_t **>(gameGlobal + 0x2D87Cu);
    uint8_t *property = table + input->object_index * 0x1BB0u + 0x22ACu;
    BombClassifier classify = reinterpret_cast<BombClassifier>(0x80031F18u);
    const uint32_t isBomb = classify(table, property);
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    if (isBomb != 0)
        *reinterpret_cast<float *>(self + 0x1C) =
            *reinterpret_cast<const float *>(0x800F4AE8u);
    output->route = 0x8004C1EC;
    output->is_bomb = isBomb;
}
}
