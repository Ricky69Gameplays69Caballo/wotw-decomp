// UNVERIFIED draft. func_80080AF8 (0x80080AF8..0x80080D6C): data-access exception handler that virtualises the DVD interface
// "start transfer" register (0xCC00601C = DICR). func_80080EC4 (0x80080EC4..0x800810E4): atan2f.
#include "H_common.h"
extern "C" {

struct OSContextView {            // only the fields used here
    uint32_t gpr[32];             // +0x00
    uint32_t pad[0x198 / 4 - 32];
    uint32_t *srr0;               // +0x198 : pointer to the faulting instruction (the caller stores SRR0 here)
};

// exception handler signature as called by the OS dispatcher: (exception, context, dsisr, dar)
void func_80080AF8(uint32_t exception, OSContextView *ctx, uint32_t dsisr, uint32_t dar) {
    (void)exception; (void)dsisr;
    const uint32_t insn = *ctx->srr0;                                   // r30 : the faulting load/store
    uint32_t displacement = insn & 0xFFFFu;                              // r31
    if (insn & 0x8000u) displacement |= 0xFFFF0000u;                     // sign extend
    const uint32_t base_register = (insn >> 14) & 0x7Cu;                 // byte offset of GPR[RA] inside the context
    uint32_t effective = displacement + *reinterpret_cast<uint32_t *>(reinterpret_cast<uint8_t *>(ctx) + base_register);

    if (dar == 0xCC00601Cu) {                                            // store to DICR
        // snapshot the ten DI registers 0xCC006000..0xCC006024
        uint32_t regs[10];
        for (unsigned i = 0; i < 10; ++i) regs[i] = U32(0xCC006000u + 4u * i);
        const uint32_t command   = regs[4];                               // 0x10(r1): DICMDBUF0
        const uint32_t cmd_arg   = regs[5];                               // 0x14(r1): DICMDBUF1 (offset in words)
        const uint32_t length    = regs[6];                               // 0x18? (DICMDBUF2 is regs[6]); 0x20(r1) = regs[8] = DILENGTH
        (void)length;
        const uint32_t image_offset = U32(0x801ED40Cu) + (cmd_arg << 2);  // r28 : start of the requested data inside the image
        const uint32_t sub = command >> 16;
        typedef void (*Complete)(uint32_t status_block);                  // 0x800808D8 : post completion
        const Complete complete = reinterpret_cast<Complete>(0x800808D8u);
        const uint32_t kStatusBlock = 0x801ED3E0u;

        auto finish_error_check = [&]() {
            if (U32(0x801ED400u) != 0) reinterpret_cast<void (*)(void)>(0x80080960u)();     // report DI error
        };
        if (sub == 0x1200u) {                                              // DVD inquiry: answer from the buffer at DIMAR
            complete(regs[7]);
        } else if (sub == 0xA800u) {                                       // read
            if (regs[8] == 0u) {                                           // zero length: nothing to read
                complete(kStatusBlock);
                finish_error_check();
            } else {
                const uint32_t ret = reinterpret_cast<uint32_t (*)(uint32_t)>(0x80080A24u)(image_offset);   // range check against the image
                U32(0x801ED400u) = ret;
                if (ret != 0u) {
                    reinterpret_cast<void (*)(void)>(0x80080960u)();
                } else {
                    U32(0x801ED408u) = regs[8];
                    const int32_t started = reinterpret_cast<int32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t)>(0x800801D8u)(
                        U32(0x80183D00u), regs[7], regs[8], 0x800809A4u /* completion callback */, image_offset, 1u);
                    if (started == -1) U32(0x801ED400u) = 0x00031100u;
                    finish_error_check();
                }
            }
        } else if (sub == 0xE000u) {                                       // stream status: copy status to DICVR, keep only the top byte
            const uint32_t status = U32(0x801ED400u);
            U32(0xCC006020u) = status;
            U32(0x801ED400u) = status & 0xFF000000u;
            complete(kStatusBlock);
        } else if (sub == 0xE100u || sub == 0xE200u || sub == 0xE401u) {   // stream control: executed for real when the stream hook is active
            if (U32(0x801ED3C0u) != 0u) goto emulate_store;
            complete(kStatusBlock);
        } else if (sub == 0xAB00u || sub == 0xE300u) {                     // seek / stop: complete immediately
            complete(kStatusBlock);
        } else {                                                           // unknown command
            reinterpret_cast<void (*)(const char *)>(0x8008A9B4u)(reinterpret_cast<const char *>(0x80096C88u));
            U32(0x801ED400u) = 0x00052000u;
            reinterpret_cast<void (*)(void)>(0x80080960u)();
        }
    } else {
emulate_store:
        reinterpret_cast<void (*)(void)>(0x80080894u)();                   // disable the virtualisation window
        const uint32_t source_register = (insn >> 19) & 0x7Cu;             // GPR[RS]
        U32(effective) = *reinterpret_cast<uint32_t *>(reinterpret_cast<uint8_t *>(ctx) + source_register);   // perform the store
        reinterpret_cast<void (*)(void)>(0x800808B4u)();                   // re-enable
    }
    ctx->srr0 += 1;                                                         // skip the emulated instruction
    reinterpret_cast<void (*)(OSContextView *)>(0x8008A480u)(ctx);          // OSLoadContext (resume)
}

// ---- func_80080EC4 : atan2f(y = f1, x = f2)   (fdlibm e_atan2 for single precision, constants from the small-data area r13)
//   r13-0x8000 = pi            r13-0x7ffc = -pi          r13-0x7ff8 = -pi/2   r13-0x7ff4 = +pi/2
//   r13-0x7ff0 = pi/4          r13-0x7fec = 3pi/4        r13-0x7fe8 = -3pi/4  r13-0x7fe4 = -pi/4
//   r13-0x7fe0 = +0.0          r13-0x7fdc = -0.0          r13-0x7fd8 = huge-exponent clamp value (pi/2 + tiny)   r13-0x7fd4 = pi_lo
float func_80080EC4(float y, float x) {
    const uint32_t ix = *reinterpret_cast<uint32_t *>(&x) & 0x7FFFFFFFu;
    const uint32_t iy = *reinterpret_cast<uint32_t *>(&y) & 0x7FFFFFFFu;
    const uint32_t hx = *reinterpret_cast<uint32_t *>(&x), hy = *reinterpret_cast<uint32_t *>(&y);
    if (ix > 0x7F800000u || iy > 0x7F800000u) return x + y;                 // NaN
    if (hx == 0x3F800000u) return atanf_(y);                                // x == 1.0 : atan(y)
    const uint32_t m = (hy >> 31) | ((hx >> 30) & 2u);                       // quadrant: bit0 = sign y, bit1 = sign x
    if (iy == 0) {                                                           // y == 0
        switch (m) { case 0: case 1: return y; case 2: return PI; default: return -PI; }
    }
    if (ix == 0) return (static_cast<int32_t>(hy) < 0) ? -PI_2 : PI_2;       // x == 0
    if (ix == 0x7F800000u) {                                                 // x == inf
        if (iy == ix) { switch (m) { case 0: return PI_4; case 1: return -PI_4; case 2: return THREE_PI_4; default: return -THREE_PI_4; } }
        switch (m) { case 0: return 0.0f; case 1: return -0.0f; case 2: return PI; default: return -PI; }
    }
    if (iy == 0x7F800000u) return (static_cast<int32_t>(hy) < 0) ? -PI_2 : PI_2;   // y == inf
    const int32_t k = static_cast<int32_t>(iy - ix) >> 23;                  // exponent difference
    float z;
    if (k > 60) z = PI_2_HUGE;                                              // |y/x| > 2^60
    else if (static_cast<int32_t>(hx) < 0 && k < -60) z = 0.0f;             // x negative, |y/x| < 2^-60
    else z = atanf_(fabsf_(y / x));
    switch (m) {
    case 0:  return z;                                                      // atan2(+,+)
    case 1:  return -z;                                                     // atan2(-,+)
    case 2:  return PI - (z - PI_LO);                                       // atan2(+,-)
    default: return (z - PI_LO) - PI;                                       // atan2(-,-)
    }
}
}
