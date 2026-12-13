// Dolphin OS OSError.c: OSSetErrorHandler (0x8008AB60).
#include <stdint.h>
extern "C" {

typedef void (*OSErrorHandler)(uint16_t, void *, uint32_t, uint32_t);

struct OSContextView {            // only the members touched here, at the offsets used by the code
    uint8_t pad0[0x90];
    uint32_t fpr_ps[0x70];        // +0x90 .. +0x250 : fpr/ps images (stride 0x40 groups)
};
struct OSThreadView {
    uint8_t context[0x2FC];
    OSThreadView *activeNext;     // +0x2FC
};

#define OSErrorTable ((OSErrorHandler *)0x801ED650u)
#define ActiveThreadHead (*reinterpret_cast<uint8_t **>(0x800000DCu))
#define __OSFpscrEnableBits (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7EB0u))

int func_8008B060(void);                  // OSDisableInterrupts
int func_8008B088(int);                   // OSRestoreInterrupts
uint32_t func_800883C0(void);             // PPCMfmsr
void func_800883C8(uint32_t);             // PPCMtmsr
uint32_t func_80088444(void);             // PPCMffpscr
void func_80088464(uint32_t);             // PPCMtfpscr

static inline uint32_t &W(uint8_t *base, uint32_t off) { return *reinterpret_cast<uint32_t *>(base + off); }

OSErrorHandler OSSetErrorHandler(uint32_t errorArg, OSErrorHandler handler) {
    uint16_t error = (uint16_t)errorArg;                               /* the original masks the argument itself (clrlwi 16) */
    OSErrorHandler old;
    int enabled;
    uint32_t msr, fpscr;
    uint8_t *thread;
    int i;

    enabled = func_8008B060();
    old = OSErrorTable[error];
    OSErrorTable[error] = handler;
    if (error == 0x10) {                                               /* OS_ERROR_FPE */
        msr = func_800883C0();
        func_800883C8(msr | 0x2000);
        fpscr = func_80088444();
        if (handler != 0) {
            for (thread = ActiveThreadHead; thread; thread = *reinterpret_cast<uint8_t **>(thread + 0x2FC)) {
                W(thread, 0x19C) |= 0x900;                              /* context.srr1 |= MSR_FE0 | MSR_FE1 */
                uint16_t &state = *reinterpret_cast<uint16_t *>(thread + 0x1A2);
                if (!(state & 1)) {
                    state |= 1;                                         /* FP state is now live: initialise fpr and ps images to -1 */
                    for (i = 0; i < 4; i++) {
                        uint8_t *g = thread + i * 0x40;
                        W(g, 0x94) = 0xFFFFFFFF; W(g, 0x90) = 0xFFFFFFFF; W(g, 0x1CC) = 0xFFFFFFFF; W(g, 0x1C8) = 0xFFFFFFFF;
                        W(g, 0x9C) = 0xFFFFFFFF; W(g, 0x98) = 0xFFFFFFFF; W(g, 0x1D4) = 0xFFFFFFFF; W(g, 0x1D0) = 0xFFFFFFFF;
                        W(g, 0xA4) = 0xFFFFFFFF; W(g, 0xA0) = 0xFFFFFFFF; W(g, 0x1DC) = 0xFFFFFFFF; W(g, 0x1D8) = 0xFFFFFFFF;
                        W(g, 0xAC) = 0xFFFFFFFF; W(g, 0xA8) = 0xFFFFFFFF; W(g, 0x1E4) = 0xFFFFFFFF; W(g, 0x1E0) = 0xFFFFFFFF;
                        W(g, 0xB4) = 0xFFFFFFFF; W(g, 0xB0) = 0xFFFFFFFF; W(g, 0x1EC) = 0xFFFFFFFF; W(g, 0x1E8) = 0xFFFFFFFF;
                        W(g, 0xBC) = 0xFFFFFFFF; W(g, 0xB8) = 0xFFFFFFFF; W(g, 0x1F4) = 0xFFFFFFFF; W(g, 0x1F0) = 0xFFFFFFFF;
                        W(g, 0xC4) = 0xFFFFFFFF; W(g, 0xC0) = 0xFFFFFFFF; W(g, 0x1FC) = 0xFFFFFFFF; W(g, 0x1F8) = 0xFFFFFFFF;
                        W(g, 0xCC) = 0xFFFFFFFF; W(g, 0xC8) = 0xFFFFFFFF; W(g, 0x204) = 0xFFFFFFFF; W(g, 0x200) = 0xFFFFFFFF;
                    }
                    W(thread, 0x194) = 4;                               /* context.fpscr = FPSCR_NI-less default */
                }
                W(thread, 0x194) = W(thread, 0x194) | (__OSFpscrEnableBits & 0xF8);
                W(thread, 0x194) = W(thread, 0x194) & 0x6005F8FFu;
            }
            fpscr = fpscr | (__OSFpscrEnableBits & 0xF8);
            msr |= 0x900;
        } else {
            for (thread = ActiveThreadHead; thread; thread = *reinterpret_cast<uint8_t **>(thread + 0x2FC)) {
                W(thread, 0x19C) &= ~0x900u;
                W(thread, 0x194) &= 0xFFFFFF07u;                        /* clear the exception-enable bits */
                W(thread, 0x194) &= 0x6005F8FFu;
            }
            fpscr &= 0xFFFFFF07u;
            msr &= ~0x900u;
        }
        fpscr &= 0x6005F8FFu;
        func_80088464(fpscr);
        func_800883C8(msr);
    }
    func_8008B088(enabled);
    return old;
}
}

