// UNVERIFIED draft. OSInit (0x80088788, 984 B): Dolphin SDK OS bring-up.  Globals are r13-relative (small data): see the SDK's OSInit.c.
#include "H_common.h"
extern "C" {

#define SDATA(off)   U32(0x802613A0u + (off))
static const uint32_t kOSMsgTable = 0x801843A8u;     // r31 : banner / console type message strings (offsets +0x44.. used with OSReport)
static const uint32_t kBootCheck  = 0x801EF600u;     // r30 : 0x20 byte scratch used by the "bootloader boot" probe (0x801EEE00 + 0x...)

void OSInit(void) {
    static const uint32_t kAlreadyInit = 0x802613A0u - 0x79E0u;
    if (U32(kAlreadyInit) != 0) return;
    U32(kAlreadyInit) = 1;

    // base time captured with __OSGetSystemTime (r3:r4) -> r13-0x79C8 / -0x79C4
    {
        uint64_t t = reinterpret_cast<uint64_t (*)(void)>(0x8008E868u)();
        U32(0x802613A0u - 0x79C8u) = static_cast<uint32_t>(t >> 32);
        U32(0x802613A0u - 0x79C4u) = static_cast<uint32_t>(t);
    }
    reinterpret_cast<void (*)(void)>(0x8008B060u)();                         // OSDisableInterrupts

    // clear the six debug/hardware watch registers (0x80088414 .. 0x8008843C): DBAT/IBAT-style setters with argument 0
    static const uint32_t setters[6] = {0x80088414u, 0x8008841Cu, 0x80088424u, 0x8008842Cu, 0x80088434u, 0x8008843Cu};
    for (unsigned i = 0; i < 6; ++i) reinterpret_cast<void (*)(uint32_t)>(setters[i])(0);
    reinterpret_cast<void (*)(void)>(0x800884A4u)();                         // __OSPSInit
    reinterpret_cast<void (*)(void)>(0x800884CCu)();                         // __OSFPRInit setup stub

    // BI2/boot-info discovery
    SDATA(-0x79FC) = 0;                                                      // pointer to the DVD boot info
    SDATA(-0x7A00) = 0x80000000u;                                            // BootInfo base
    SDATA(-0x78EC) = 0;
    const uint32_t bi2 = U32(0x800000F4u);                                   // BI2 pointer
    if (bi2 != 0) {
        SDATA(-0x79FC) = bi2 + 0xC;                                          // BootInfo->consoleType area
        SDATA(-0x779C) = U32(bi2 + 0x24);
        U8(0x800030E8u) = static_cast<uint8_t>(U32(bi2 + 0xC));
        U8(0x800030E9u) = static_cast<uint8_t>(SDATA(-0x779C));
    } else if (U32(0x80000034u) != 0) {                                      // arena hi present: use the cached copy in 0x800030E8
        SDATA(-0x79F8) = U8(0x800030E8u);
        SDATA(-0x79FC) = 0x802613A0u - 0x79F8u;
        SDATA(-0x779C) = U8(0x800030E9u);
    }
    SDATA(-0x78EC) = 1;

    // arena setup
    uint32_t arena_lo = U32(0x80000030u);
    if (arena_lo == 0) arena_lo = 0x80280000u - 0x5020u;                     // default: end of the static image
    reinterpret_cast<void (*)(uint32_t)>(0x80089A44u)(arena_lo);             // OSSetArenaLo
    if (U32(0x80000030u) == 0) {
        const uint32_t boot = SDATA(-0x79FC);
        if (boot != 0 && U32(boot) < 2) {                                    // boot-info says "no debugger": raise the low mark past the stub area
            reinterpret_cast<void (*)(uint32_t)>(0x80089A44u)((0x80280000u - 0x5040u + 0x1Fu) & ~0x1Fu);
        }
    }
    uint32_t arena_hi = U32(0x80000034u);
    if (arena_hi == 0) arena_hi = 0x81800000u;                               // default top of main memory (24 MB)
    reinterpret_cast<void (*)(uint32_t)>(0x80089A3Cu)(arena_hi);             // OSSetArenaHi

    reinterpret_cast<void (*)(void)>(0x80088B60u)();                         // __OSInitMemoryProtection / exception init
    reinterpret_cast<void (*)(void)>(0x8008CE28u)();                         // __OSInitSystemCall
    reinterpret_cast<void (*)(void)>(0x80088FC0u)();                         // OSInitAlarm-setup
    reinterpret_cast<void (*)(void)>(0x8008B8CCu)();                         // __OSModuleInit
    reinterpret_cast<void (*)(void)>(0x8008B0DCu)();                         // __OSInterruptInit
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8008B0ACu)(0x16u, 0x80090000u - 0x4020u);   // __OSSetInterruptHandler(22 = memory protection)
    reinterpret_cast<void (*)(void)>(0x8008A96Cu)();                         // __OSContextInit
    reinterpret_cast<void (*)(void)>(0x8008A050u)();                         // __OSCacheInit
    reinterpret_cast<void (*)(void)>(0x80090140u)();                         // EXIInit
    reinterpret_cast<void (*)(void)>(0x8009179Cu)();                         // SIInit
    reinterpret_cast<void (*)(void)>(0x8008C504u)();                         // __OSInitSram
    reinterpret_cast<void (*)(void)>(0x8008CE90u)();                         // __OSThreadInit
    reinterpret_cast<void (*)(void)>(0x80089A4Cu)();                         // __OSInitAudioSystem-ish
    reinterpret_cast<uint32_t (*)(void)>(0x8008848Cu)();                     // read HID2
    reinterpret_cast<void (*)(uint32_t)>(0x80088494u)(reinterpret_cast<uint32_t (*)(void)>(0x8008848Cu)() & 0xBFFFFFFFu);   // clear HID2 bit 1 (DMAR)
    if (SDATA(-0x79D0) == 0) reinterpret_cast<void (*)(void)>(0x8008BAA4u)();        // OSRegisterVersion

    // banner (OSReport)
    typedef void (*Report)(const char *, ...);
    const Report report = reinterpret_cast<Report>(0x8008A9B4u);
    report(reinterpret_cast<const char *>(kOSMsgTable + 0x44));                      // "\nDolphin OS\n"
    report(reinterpret_cast<const char *>(kOSMsgTable + 0x54), reinterpret_cast<const char *>(kOSMsgTable + 0x6C), reinterpret_cast<const char *>(kOSMsgTable + 0x78));   // "Kernel built : %s %s\n"
    report(reinterpret_cast<const char *>(kOSMsgTable + 0x84));                      // "Console Type : "
    const uint32_t boot = SDATA(-0x7A00);
    uint32_t console = (boot != 0 && U32(boot + 0x2C) != 0) ? U32(boot + 0x2C) : 0x10000002u;   // default retail HW2
    const uint32_t kind = console & 0xF0000000u;
    if (kind == 0x10000000u || kind == 0x20000000u) {
        const uint32_t rev = console & 0x0FFFFFFFu;
        if (rev == 0x10000000u - 0x10000000u + 0x10000000u) report(reinterpret_cast<const char *>(kOSMsgTable + 0xA0));
        else if (rev == 0x10000002u - 0x10000000u + 0x10000000u) report(reinterpret_cast<const char *>(kOSMsgTable + 0xC0));
        else report(reinterpret_cast<const char *>(kOSMsgTable + 0xE0), rev - 3u, console);   // "Revision %d" / "Retail %d"
    } else if (kind == 0) {
        report(reinterpret_cast<const char *>(kOSMsgTable + 0x94));              // "Mac Emulator"
    } else {
        report(reinterpret_cast<const char *>(0x802613A0u - 0x7ECCu));           // unknown console type
    }
    report(reinterpret_cast<const char *>(kOSMsgTable + 0xFC), U32(boot + 0x28) >> 20);   // "Memory %d MB\n"
    const uint32_t hi = reinterpret_cast<uint32_t (*)(void)>(0x80089A2Cu)();
    const uint32_t lo = reinterpret_cast<uint32_t (*)(void)>(0x80089A34u)();
    report(reinterpret_cast<const char *>(kOSMsgTable + 0x10C), lo, hi);              // "Arena : 0x%x - 0x%x\n"
    reinterpret_cast<void (*)(uint32_t)>(0x80088F94u)(SDATA(-0x7ED0));                // OSInitAlloc-style heap setup
    if (SDATA(-0x79FC) != 0 && U32(SDATA(-0x79FC)) >= 2) reinterpret_cast<void (*)(void)>(0x8007D298u)();   // debugger attach (checks the link at 0x8007D298)
    reinterpret_cast<void (*)(void)>(0x80088624u)();                                  // ClearArena
    reinterpret_cast<void (*)(void)>(0x8008B074u)();                                  // OSEnableInterrupts
    if (SDATA(-0x79D0) == 0) {
        reinterpret_cast<void (*)(void)>(0x800932B0u)();                              // DVDInit
        if (SDATA(-0x79F4) != 0) U16(0x800030E6u) = 0x9000;                           // boot-from-debugger flag
        else {
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(kBootCheck, 0x20);        // DCInvalidateRange
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x80095354u)(kBootCheck + 0x20, kBootCheck, 0x80090000u - 0x78B4u);   // DVDReadDiskID
        }
    }
}
}
