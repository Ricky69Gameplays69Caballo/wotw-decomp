#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetD7F4ReturnInput {
    uint32_t instance;
    uint32_t r28;
    uint32_t r29;
};

struct Func8004AFACZeroTargetD7F4ReturnOutput {
    uint32_t route;
    uint32_t r28;
    uint32_t r29;
};

typedef void (*D7F4Routine)(void *);

// Reconstructs the C3E0 call/return bridge through the shared C418 join.
// func_8004D7F4 is an independently verified original-game dependency.
void Func8004AFACZeroTargetD7F4ReturnPath(
    const Func8004AFACZeroTargetD7F4ReturnInput *input,
    Func8004AFACZeroTargetD7F4ReturnOutput *output) {
    D7F4Routine resetAi = reinterpret_cast<D7F4Routine>(0x8004D7F4u);
    resetAi(reinterpret_cast<void *>(input->instance));

    output->r28 = input->r28;
    output->r29 = input->r29 | 0x000000E0u;
    output->route = 0x8004C418u;
}
}
