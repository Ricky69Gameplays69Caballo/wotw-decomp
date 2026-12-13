#include <stdint.h>

extern "C" {
struct Func8004AFACC4E0NavReturnInput {
    uint32_t instance;
    uint32_t position;
    uint32_t stack_value;
    uint32_t r29;
};

struct Func8004AFACC4E0NavReturnOutput {
    uint32_t route;
    uint32_t r29;
};

typedef uint32_t (*NavTest)(void *, void *);

// Reconstructs the navigation result, cached value and stack-triggered flag
// path through C558. The original func_8004A524 is composed as a dependency.
void Func8004AFACC4E0NavReturnPath(
    const Func8004AFACC4E0NavReturnInput *input,
    Func8004AFACC4E0NavReturnOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    NavTest testNavigation = reinterpret_cast<NavTest>(0x8004A524u);
    const uint32_t result = testNavigation(self,
        reinterpret_cast<void *>(input->position));
    if (result == 0 && *reinterpret_cast<const uint32_t *>(self + 0xA4) != 0) {
        *reinterpret_cast<uint32_t *>(self + 0x9C) = 1;
    }

    const uint32_t state = *reinterpret_cast<const uint32_t *>(self + 0x9C);
    *reinterpret_cast<uint32_t *>(self + 0xA4) = result;
    uint32_t r29 = input->r29;
    if (state != 0 && *reinterpret_cast<const uint32_t *>(self + 0xA8) == 0) {
        if (input->stack_value != 0) {
            *reinterpret_cast<uint32_t *>(self + 0x9C) = 0;
            r29 |= 0x00100000u;
        } else {
            *reinterpret_cast<uint32_t *>(self + 0x9C) = input->stack_value;
            r29 |= 4u;
        }
    }
    output->r29 = r29;
    output->route = 0x8004C558u;
}
}
