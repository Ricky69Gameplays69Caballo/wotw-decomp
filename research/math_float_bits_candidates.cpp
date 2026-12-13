#include "types.h"

extern "C" {

// 0x80011460 (4 bytes): empty return stub.
__attribute__((naked)) void func_80011460(void) { __asm__ volatile ("blr"); }

// 0x80082518 (52 bytes): combine the magnitude of the first input with
// the sign bit of the second input.
f32 func_80082518(f32 magnitude_source, f32 sign_source) {
    union FloatBits {
        f32 floating;
        u32 bits;
    } magnitude, sign;
    magnitude.floating = magnitude_source;
    sign.floating = sign_source;
    magnitude.bits = (magnitude.bits & 0x7FFFFFFFu) | (sign.bits & 0x80000000u);
    return magnitude.floating;
}

}
