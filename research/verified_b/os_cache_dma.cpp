// Dolphin OS OSCache.c: DMAErrorHandler (0x80089EF0), __OSCacheInit (0x8008A050).
#include <stdint.h>
extern "C" {

struct OSContextView { uint8_t pad[0x19C]; uint32_t srr1; };

void func_8008A9B4(const char *fmt, ...);            // OSReport
#define OSReport func_8008A9B4
void func_800928AC(const char *fmt, ...);            // DBPrintf
void func_8008A640(OSContextView *);                 // OSDumpContext
void func_80088400(void);                            // PPCHalt
uint32_t func_8008848C(void);                        // PPCMfhid2
void func_80088494(uint32_t);                        // PPCMthid2
uint32_t func_800883D0(void);                        // PPCMfhid0
uint32_t func_800883E0(void);                        // PPCMfl2cr
void func_800883E8(uint32_t);                        // PPCMtl2cr
uint32_t func_800883C0(void);                        // PPCMfmsr
void func_800883C8(uint32_t);                        // PPCMtmsr
void func_80089E1C(void);                            // ICEnable
void func_80089CE0(void);                            // DCEnable
void func_80089E58(void);                            // L2Init
void *func_8008AB60(uint32_t error, void *handler);  // OSSetErrorHandler

#define SYNC() __asm__ volatile("sync" ::: "memory")
#define STR(off) ((const char *)(0x80184BB0u + (off)))

void DMAErrorHandler(uint32_t error, OSContextView *context, ...) {
    uint32_t hid2 = func_8008848C();
    (void)error;
    OSReport(STR(0x2C));
    OSReport(STR(0x44), hid2, context->srr1);
    if (!(hid2 & 0x00F00000u) || !(context->srr1 & 0x00200000u)) {
        OSReport(STR(0x60));
        func_8008A640(context);
        func_80088400();
    }
    OSReport(STR(0x90));
    OSReport(STR(0xCC));
    if (hid2 & 0x00800000u) OSReport(STR(0x104));
    if (hid2 & 0x00400000u) OSReport(STR(0x144));
    if (hid2 & 0x00200000u) OSReport(STR(0x170));
    if (hid2 & 0x00100000u) OSReport(STR(0x190));
    func_80088494(hid2);
}

void __OSCacheInit(void) {
    uint32_t msr;
    if (!(func_800883D0() & 0x8000u)) {
        func_80089E1C();
        func_800928AC(STR(0x1AC));
    }
    if (!(func_800883D0() & 0x4000u)) {
        func_80089CE0();
        func_800928AC(STR(0x1C8));
    }
    if (!(func_800883E0() & 0x80000000u)) {
        msr = func_800883C0();
        SYNC();
        func_800883C8(0x30);
        SYNC();
        SYNC();
        func_800883E8(func_800883E0() & 0x7FFFFFFFu);
        SYNC();
        func_80089E58();
        func_800883C8(msr);
        func_800883E8((func_800883E0() | 0x80000000u) & 0xFFDFFFFFu);
        func_800928AC(STR(0x1E4));
    }
    func_8008AB60(1, (void *)DMAErrorHandler);
    func_800928AC(STR(0x1FC));
}
}


