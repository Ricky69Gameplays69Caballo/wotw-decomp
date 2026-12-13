#include <stdint.h>

extern "C" {
struct Func8004AFACC418StackGateInput {
    uint32_t r22;
    uint32_t stack_value;
    uint32_t r28;
    uint32_t r29;
};

struct Func8004AFACC418StackGateOutput {
    uint32_t route;
    uint32_t r28;
    uint32_t r29;
};

// Reconstructs the C418 bit-mask and stack-flag gate up to C454.
void Func8004AFACC418StackGatePath(
    const Func8004AFACC418StackGateInput *input,
    Func8004AFACC418StackGateOutput *output) {
    uint32_t r29 = input->r29;
    if ((input->r22 & 0xAu) == 0xAu) {
        if (input->stack_value != 0) {
            r29 |= 0x00100000u;
        } else if ((input->r22 & 4u) == 0) {
            r29 |= 4u;
        }
    }
    output->r28 = input->r28;
    output->r29 = r29;
    output->route = 0x8004C454u;
}
}
