// UNVERIFIED draft. DMAErrorHandler (0x80089EF0), __OSCacheInit (0x8008A050), __OSLoadFPUContext (0x8008A144).
#include "H_common.h"
extern "C" {

static const uint32_t kMsg = 0x80184BB0u;            // r31 : message strings used with OSReport / DBPrintf

typedef void (*ReportFn)(const char *, ...);
static ReportFn const OSReport_ = reinterpret_cast<ReportFn>(0x8008A9B4u);

// ---- DMAErrorHandler(exception = r3, context = r4, ...) : machine-check / DMA error report.
// (the variadic prologue spills r3..r10 and f1..f8 into the frame; the arguments are not used further)
void DMAErrorHandler(uint32_t exception, OSContext *context, ...) {
    const uint32_t hid2 = reinterpret_cast<uint32_t (*)(void)>(0x8008848Cu)();                      // read HID2 (r30)
    OSReport_(reinterpret_cast<const char *>(kMsg + 0x2C));                                         // "Machine check receieved\n"
    OSReport_(reinterpret_cast<const char *>(kMsg + 0x44), hid2, context->srr1);                    // "HID2 = 0x%x   SRR1 = 0x%x\n"
    if ((hid2 & 0x00F00000u) == 0u || (context->srr1 & 0x00200000u) == 0u) {                       // no DMA/cache error bit set: genuine machine check
        OSReport_(reinterpret_cast<const char *>(kMsg + 0x60));                                     // "Machine check was not DMA/Locked cache related\n"
        reinterpret_cast<void (*)(OSContext *)>(0x8008A640u)(context);                              // OSDumpContext
        reinterpret_cast<void (*)(void)>(0x80088400u)();                                            // PPCHalt
    }
    OSReport_(reinterpret_cast<const char *>(kMsg + 0x90));                                         // "The following errors have been detected and cleared :\n"
    OSReport_(reinterpret_cast<const char *>(kMsg + 0xCC));
    if (hid2 & 0x00800000u) OSReport_(reinterpret_cast<const char *>(kMsg + 0x104));                // "\t- Requested a locked cache tag that was already in the cache\n"
    if (hid2 & 0x00400000u) OSReport_(reinterpret_cast<const char *>(kMsg + 0x144));                // "\t- DMA attempted to access normal cache\n"
    if (hid2 & 0x00200000u) OSReport_(reinterpret_cast<const char *>(kMsg + 0x170));                // "\t- DMA Queue overflowed\n"
    if (hid2 & 0x00100000u) OSReport_(reinterpret_cast<const char *>(kMsg + 0x190));                // "\t- DMA unaligned\n"
    reinterpret_cast<void (*)(uint32_t)>(0x80088494u)(hid2);                                        // write HID2 back (clears the sticky error bits)
}

// ---- __OSCacheInit (244 B)
void __OSCacheInit(void) {
    const uint32_t hid0 = reinterpret_cast<uint32_t (*)(void)>(0x800883D0u)();                      // mfspr HID0
    if ((hid0 & 0x00008000u) == 0u) {                                                               // instruction cache disabled
        reinterpret_cast<void (*)(void)>(0x80089E1Cu)();                                            // ICEnable-sequence
        reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(kMsg + 0x1AC));   // DBPrintf("L1 i-caches initialized\n")
    }
    if ((hid0 & 0x00004000u) == 0u) {                                                               // data cache disabled
        reinterpret_cast<void (*)(void)>(0x80089CE0u)();                                            // DCEnable-sequence
        reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(kMsg + 0x1C8));   // "L1 d-caches initialized\n"
    }
    if ((reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)() & 0x80000000u) == 0u) {                // L2CR[L2E] clear: bring up the L2
        const uint32_t msr = reinterpret_cast<uint32_t (*)(void)>(0x800883C0u)();                   // read MSR
        sync();
        reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(0x30u);                                   // MSR := 0x30 (IR|DR on, EE off)
        sync(); sync();
        reinterpret_cast<void (*)(uint32_t)>(0x800883E8u)(reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)() & 0x7FFFFFFFu);   // L2CR &= ~L2E
        sync();
        reinterpret_cast<void (*)(void)>(0x80089E58u)();                                            // L2Init (global invalidate)
        reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(msr);                                     // restore MSR
        const uint32_t l2cr = reinterpret_cast<uint32_t (*)(void)>(0x800883E0u)();
        reinterpret_cast<void (*)(uint32_t)>(0x800883E8u)((l2cr | 0x80000000u) & 0xFFBFFFFFu);      // enable the L2, clear the invalidate bit
        reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(kMsg + 0x1E4));   // "L2 cache initialized\n"
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008AB60u)(1u, 0x80090000u - 0x6110u);         // __OSSetExceptionHandler(1, DMAErrorHandler)
    reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(kMsg + 0x1FC));   // "Locked cache machine check handler installed\n"
}

// ---- __OSLoadFPUContext(unused = r3, context = r4) : load FP state from an OSContext when its "FPU used" flag (state bit 0) is set
void __OSLoadFPUContext(uint32_t unused, OSContext *context) {
    if ((context->state & 1u) == 0u) return;
    mtfsf(0xFF, *reinterpret_cast<double *>(reinterpret_cast<uint8_t *>(context) + 0x190));        // FPSCR
    if (((mfspr(0x398) >> 29) & 1u) != 0u)                                                           // HID2[PSE]: psq_l ps0..ps31 from context+0x1C8 + 8*i
        for (unsigned i = 0; i < 32; ++i) psq_l(i, reinterpret_cast<uint32_t>(context) + 0x1C8u + 8u * i, 0, 0);
    for (unsigned i = 0; i < 32; ++i) fpr[i] = *reinterpret_cast<double *>(reinterpret_cast<uint8_t *>(context) + 0x90u + 8u * i);   // lfd f_i
}
}
