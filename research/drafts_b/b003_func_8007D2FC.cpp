// UNVERIFIED draft. func_8007D2FC span 0x8007D2FC..0x8007D674: a host/debug-link command stub (context at 0x801E4B20).
// The span holds five code pieces, drafted separately below:
//   A 0x8007D2FC initialiser (mode 2/3/4)          B 0x8007D3C0 common setup (reached from A)
//   C 0x8007D54C one-word flag setter              D 0x8007D560 command receive/dispatch loop
//   E 0x8007D64C report tail used by D
#include "H_common.h"
extern "C" {

static const uint32_t kCtx = 0x801E4B20u;           // r31 = lis(-0x7fe2)|0x4B20
// context layout (offsets from kCtx)
//   +0x688/+0x68C/+0x690 words cleared by B   +0x694 callback table copy (0x1C bytes: [0]=open [4]=? [+0x08]=poll [+0x0C]=read [+0x14]=close ...)
//   +0x69C  poll callback (returns byte count)  +0x6A0 read callback(buf)->nonzero on error   +0x6A8 post-open callback
//   +0x6B0  word, +0x6B4 pending length, +0x6B8 chunk length, +0x6BC stop flag
//   +0x6CC  mode (2,3,4)  +0x6D0  "log through OSReport-like sink" flag  +0x6D4 one-shot flag set by C
//   +0x700  receive buffer (first byte = command id)

typedef void    (*Fn0)(void);
typedef int32_t (*FnPoll)(void);
typedef int32_t (*FnRead)(uint32_t buf);

// ---- A: 0x8007D2FC
int32_t func_8007D2FC(int32_t mode /* r3 */) {
    U32(kCtx + 0x6CCu) = static_cast<uint32_t>(mode);
    U32(kCtx + 0x6D0u) = 0;
    uint32_t table;
    if (mode == 2)      table = 0x80183A50u;
    else if (mode == 3) table = 0x80183A6Cu;
    else if (mode == 4) {
        table = 0x80183A88u;
        U32(kCtx + 0x6D0u) = 1;
        // self-patching of two code words: the routine at 0x80090C8C starts with the words 3 / blr,
        // and the routine at 0x80090C1C with `li r3,0` (0x38600000) / blr.
        U32(0x80090C8Cu) = 3u;          U32(0x80090C90u) = 0x4E800020u;
        U32(0x80090C1Cu) = 0x38600000u; U32(0x80090C20u) = 0x4E800020u;
        const uint32_t boot_info = U32(0x800000F4u);                    // OS bootinfo pointer
        reinterpret_cast<void (*)(uint32_t)>(0x80080D6Cu)(U32(boot_info - 4u));
    } else {
        return 1;                                                       // unsupported mode
    }

    // ---- B: 0x8007D3C0
    reinterpret_cast<void (*)(uint32_t dst, uint32_t src, uint32_t len)>(0x8007D120u)(kCtx + 0x694u, table, 0x1Cu);
    U32(kCtx + 0x6BCu) = 0;
    U32(kCtx + 0x6B0u) = 0;
    reinterpret_cast<Fn0>(U32(kCtx + 0x694u))();                         // table[0]
    reinterpret_cast<Fn0>(U32(kCtx + 0x6A8u))();                         // table[5]

    uint32_t flags_a = 0x00041040u, flags_b = 0x1440u;
    if (U32(0x80183A3Cu) != 0) { flags_a |= 0x04u; flags_b |= 0x04u; }
    if (U32(0x80183A38u) != 0) { flags_a |= 0x08u; flags_b |= 0x08u; }
    if (U32(0x80183A40u) != 0) { flags_a |= 0x20u; flags_b |= 0x20u; }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8007E87Cu)(flags_a, flags_b);

    U32(kCtx + 0x688u) = 0; U32(kCtx + 0x68Cu) = 0; U32(kCtx + 0x690u) = 0;

    // compare the -1 terminated word list at 0x80183AA4 with the words at 0x80088400; if every listed word matches,
    // the word at 0x8008840C is set to 1 (a match leaves the code untouched, a mismatch skips the update).
    {
        uint32_t expected = 0x80183AA4u, actual = 0x80088400u;
        for (;;) {
            const int32_t want = S32(expected);
            if (want == -1) { U32(0x8008840Cu) = 1; break; }
            if (U32(actual) != static_cast<uint32_t>(want)) break;
            expected += 4; actual += 4;
        }
    }
    reinterpret_cast<Fn0>(0x8007F390u)();

    // flush data cache then invalidate instruction cache for the four patched spans (0x100 bytes each)
    const uint32_t spans[4] = {0x80090C8Cu, 0x80090C1Cu, 0x8007F480u, 0x80088400u};
    for (unsigned i = 0; i < 4; ++i) reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(spans[i], 0x100u);
    for (unsigned i = 0; i < 4; ++i) reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089DD8u)(spans[i], 0x100u);
    return 0;   // r3 is not defined by the original on this path (value left from the last call)
}

// ---- C: 0x8007D54C
void asm_region_8007D54C(void) { U32(kCtx + 0x6D4u) = 1; }

// ---- D: 0x8007D560 (entered with r31 = kCtx; loops until the stop flag +0x6BC is set, then continues at 0x8007DCB4)
void asm_region_8007D560(void) {
    static const char *kBadRead  = reinterpret_cast<const char *>(0x80183B2Cu);   // message used when the read callback fails
    static const char *kBadCmd   = reinterpret_cast<const char *>(0x80183B45u);   // message used for command id >= 0x14
    typedef void (*Report)(const char *);
    const Report os_report = reinterpret_cast<Report>(0x8008A9B4u);               // OSReport
    const Report sink      = reinterpret_cast<Report>(0x8007DE68u);               // alternate sink when +0x6D0 != 0
    for (;;) {
        U32(kCtx + 0x6B4u) = 0;
        int32_t length;
        do { length = reinterpret_cast<FnPoll>(U32(kCtx + 0x69Cu))(); } while (length == 0);
        U32(kCtx + 0x6B4u) = static_cast<uint32_t>(length);
        const uint32_t chunk = static_cast<uint32_t>(length) > 0x8008u ? 0x8008u : static_cast<uint32_t>(length);
        U32(kCtx + 0x6B8u) = chunk;
        const bool failed = reinterpret_cast<FnRead>(U32(kCtx + 0x6A0u))(kCtx + 0x700u) != 0;
        if (failed) {
            (U32(kCtx + 0x6D0u) == 0 ? os_report : sink)(kBadRead);
        } else {
            U32(kCtx + 0x6B4u) = U32(kCtx + 0x6B4u) - U32(kCtx + 0x6B8u);
            const uint8_t command = U8(kCtx + 0x700u);
            if (command >= 0x14u) {
                (U32(kCtx + 0x6D0u) == 0 ? os_report : sink)(kBadCmd);
            } else {
                U32(0x80183A4Cu) = 1;
                reinterpret_cast<Fn0>(U32(0x80183AC0u + command * 4u))();          // command handler table
            }
        }
        if (U32(kCtx + 0x6BCu) != 0) break;                                       // continue at 0x8007DCB4
    }
    reinterpret_cast<Fn0>(0x8007DCB4u)();
}

// ---- E: 0x8007D64C (report tail: r30 is the saved link register of the enclosing caller)
void asm_region_8007D64C(void) {
    const char *message = reinterpret_cast<const char *>(0x80183BA2u);
    if (U32(kCtx + 0x6D0u) == 0) reinterpret_cast<void (*)(const char *)>(0x8008A9B4u)(message);
    else                         reinterpret_cast<void (*)(const char *)>(0x8007DE68u)(message);
}
}
