// Dolphin OS OS.c: OSInit (0x80088788).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;
struct OSBootInfoView {                       // low-memory boot block at 0x80000000 (only the members used here)
    uint8_t pad0[0x28];
    uint32_t memorySize;                      // +0x28
    uint32_t consoleType;                     // +0x2C
    uint32_t arenaLo;                         // +0x30
    uint32_t arenaHi;                         // +0x34
};

OSTime func_8008E868(void);                   // __OSGetSystemTime
int func_8008B060(void);                      // OSDisableInterrupts
void func_8008B074(void);                     // OSEnableInterrupts
void func_80088414(uint32_t); void func_8008841C(uint32_t); void func_80088424(uint32_t);
void func_8008842C(uint32_t); void func_80088434(uint32_t); void func_8008843C(uint32_t);   // PPCMtmmcr0/1, PPCMtpmc1..4
void func_800884A4(void);                     // PPCDisableSpeculation
void func_800884CC(void);                     // PPCSetFpNonIEEEMode
void func_80089A44(void *);                   // OSSetArenaLo
void func_80089A3C(void *);                   // OSSetArenaHi
void *func_80089A34(void);                    // OSGetArenaLo
void *func_80089A2C(void);                    // OSGetArenaHi
void func_80088B60(void);                     // OSExceptionInit
void func_8008CE28(void);                     // __OSInitSystemCall
void func_80088FC0(void);                     // OSInitAlarm
void func_8008B8CC(void);                     // __OSModuleInit
void func_8008B0DC(void);                     // __OSInterruptInit
void func_8008B0AC(int, void *);              // __OSSetInterruptHandler
void func_8008A96C(void);                     // __OSContextInit
void func_8008A050(void);                     // __OSCacheInit
void func_80090140(void);                     // EXIInit
void func_8009179C(void);                     // SIInit
void func_8008C504(void);                     // __OSInitSram
void func_8008CE90(void);                     // __OSThreadInit
void func_80089A4C(void);                     // __OSInitAudioSystem
uint32_t func_8008848C(void);                 // PPCMfhid2
void func_80088494(uint32_t);                 // PPCMthid2
void func_8008BAA4(void);                     // __OSInitMemoryProtection
void func_8008A9B4(const char *fmt, ...);     // OSReport
#define OSReport func_8008A9B4
void func_80088F94(uint32_t);                 // OSInitStopwatch-style helper taking the saved value at r13-0x7ED0
void func_8007D298(int);                      // debug link init
void func_80088624(void);                     // ClearArena
void func_800932B0(void);                     // __OSInitEnd helper
void func_80089CF4(void *, uint32_t);         // DCInvalidateRange
void func_80095354(void *, void *, void *);   // callback registration

#define R13(off) (*reinterpret_cast<uint32_t *>(0x802613A0u + (off)))
#define STR(off) ((const char *)(0x801843A8u + (off)))
#define BootInfo (*reinterpret_cast<OSBootInfoView **>(0x802613A0u - 0x7A00u))
#define BI2DebugFlag (*reinterpret_cast<uint32_t **>(0x802613A0u - 0x79FCu))
#define AreWeInitialized R13(-0x79E0)
#define __OSInIPL R13(-0x78EC)
#define __PADSpec R13(-0x779C)

void OSInit(void) {
    uint32_t consoleType;
    OSTime start;
    void *arenaHi;

    if (AreWeInitialized) return;
    AreWeInitialized = 1;
    start = func_8008E868();
    R13(-0x79C8) = (uint32_t)(start >> 32);
    R13(-0x79C4) = (uint32_t)start;
    func_8008B060();
    func_80088414(0); func_8008841C(0); func_80088424(0); func_8008842C(0); func_80088434(0); func_8008843C(0);
    func_800884A4();
    func_800884CC();
    BI2DebugFlag = 0;
    BootInfo = (OSBootInfoView *)0x80000000u;
    __OSInIPL = 0;
    {
        uint32_t bi2 = *(uint32_t *)0x800000F4u;
        if (bi2 != 0) {
            BI2DebugFlag = (uint32_t *)(bi2 + 0xC);
            __PADSpec = *(uint32_t *)(bi2 + 0x24);
            *(uint8_t *)0x800030E8u = (uint8_t)*BI2DebugFlag;
            *(uint8_t *)0x800030E9u = (uint8_t)__PADSpec;
        } else if (BootInfo->arenaHi != 0) {
            R13(-0x79F8) = *(uint8_t *)0x800030E8u;
            BI2DebugFlag = &R13(-0x79F8);
            __PADSpec = *(uint8_t *)0x800030E9u;
        }
    }
    __OSInIPL = 1;
    arenaHi = 0;
    {
        void *lo = (void *)BootInfo->arenaLo;
        if (lo == 0) lo = (void *)0x8027AFE0u;
        func_80089A44(lo);
    }
    if (BootInfo->arenaLo == 0 && BI2DebugFlag && *BI2DebugFlag < 2) {
        func_80089A44((void *)(((uint32_t)0x8027AFC0u + 0x1F) & ~0x1Fu));
    }
    arenaHi = (void *)BootInfo->arenaHi;
    if (arenaHi == 0) arenaHi = (void *)0x81780000u;
    func_80089A3C(arenaHi);
    func_80088B60();
    func_8008CE28();
    func_80088FC0();
    func_8008B8CC();
    func_8008B0DC();
    func_8008B0AC(0x16, (void *)0x8008BFE0u);
    func_8008A96C();
    func_8008A050();
    func_80090140();
    func_8009179C();
    func_8008C504();
    func_8008CE90();
    func_80089A4C();
    func_80088494(func_8008848C() & ~0x40000000u);
    if (R13(-0x79D0) == 0) func_8008BAA4();
    OSReport(STR(0x44));
    OSReport(STR(0x54), STR(0x6C), STR(0x78));
    OSReport(STR(0x84));
    consoleType = (BootInfo && BootInfo->consoleType) ? BootInfo->consoleType : 0x10000002u;
    switch (consoleType & 0xF0000000u) {
    case 0x00000000u:
        OSReport(STR(0x94), consoleType);
        break;
    case 0x10000000u:
    case 0x20000000u:
        OSReport(STR(0xE0), (consoleType & 0x0FFFFFFFu) - 3, consoleType);
        break;
    default:
        OSReport((const char *)(0x802613A0u - 0x7ECCu), consoleType);
        break;
    }
    OSReport(STR(0xFC), BootInfo->memorySize >> 20);
    {
        uint32_t hi = (uint32_t)func_80089A2C();
        uint32_t lo = (uint32_t)func_80089A34();
        OSReport(STR(0x10C), lo, hi);
    }
    func_80088F94(R13(-0x7ED0));
    if (BI2DebugFlag && *BI2DebugFlag >= 2) func_8007D298(0);
    func_80088624();
    func_8008B074();
    if (R13(-0x79D0) == 0) {
        func_800932B0();
        if (R13(-0x79F4) != 0) {
            *(uint16_t *)0x800030E6u = 0x9000;
        } else {
            func_80089CF4((void *)0x801ED600u, 0x20);
            func_80095354((void *)(0x801ED600u + 0x20), (void *)0x801ED600u, (void *)0x8008874Cu);
        }
    }
}
}


