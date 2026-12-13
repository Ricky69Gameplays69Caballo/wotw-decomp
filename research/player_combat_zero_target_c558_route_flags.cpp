#include <stdint.h>

extern "C" {
struct Func8004AFACC558RouteFlagsInput {
    uint32_t instance;
    uint32_t player;
    uint32_t r22;
    uint32_t r29;
    uint32_t stack70;
    uint32_t stack74;
    uint32_t stack80;
};

struct Func8004AFACC558RouteFlagsOutput {
    uint32_t route;
    uint32_t r29;
};

// Reconstructs the stack/player type route flags through C5E0.
void Func8004AFACC558RouteFlagsPath(
    const Func8004AFACC558RouteFlagsInput *input,
    Func8004AFACC558RouteFlagsOutput *output) {
    uint32_t r29 = input->r29;
    if ((input->r22 & 0x40u) != 0 && input->stack70 == 0) {
        if (input->stack80 != 0) {
            r29 |= 0x00100000u;
        } else if (*reinterpret_cast<const uint8_t *>(input->player + 0x87AEu) == 0x63u &&
                   input->stack74 == 1) {
            r29 |= 0x10u;
        } else if ((input->r22 & 4u) == 0) {
            r29 |= 1u;
        }
    }
    if ((input->r22 & 0x20u) != 0) {
        r29 |= 4u;
    }
    output->r29 = r29;
    output->route = 0x8004C5E0u;
}
}
