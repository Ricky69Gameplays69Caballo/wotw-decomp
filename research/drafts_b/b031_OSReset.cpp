// UNVERIFIED draft. __OSModuleInit (0x8008B8CC), OSRegisterResetFunction (0x8008BBBC), OSResetSystem (0x8008BCF8), OSGetResetCode (0x8008BFB0).
#include "H_common.h"
extern "C" {

struct OSResetFunctionInfo {
    int32_t (*func)(int32_t final);       // +0   callback: return 0 = "not ready yet" (OSResetSystem loops)
    uint32_t priority;                    // +4
    OSResetFunctionInfo *next;            // +8
    OSResetFunctionInfo *prev;            // +0xC
};
struct OSResetQueue { OSResetFunctionInfo *head; OSResetFunctionInfo *tail; };   // r13-0x7988 / -0x7984
static OSResetQueue &rq() { return *reinterpret_cast<OSResetQueue *>(0x802613A0u - 0x7988u); }

// ---- __OSModuleInit (first 0x18 bytes of the listed span): clears the module list head, tail and count in the low-memory block
void __OSModuleInit(void) { U32(0x800030CCu) = 0; U32(0x800030C8u) = 0; U32(0x800030D0u) = 0; }

// (0x8008B8E4 follows: an OS reset callback that, when called with a nonzero argument, masks all PI interrupts:
//    if (arg) { U16(0xCC004010) = 0xFF; __OSMaskInterrupts(0xF0000000); }  return 1; )
int32_t asm_region_8008B8E4(int32_t final_flag) {
    if (final_flag != 0) { U16(0xCC004010u) = 0xFF; reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008B428u)(0xF0000000u); }
    return 1;
}

// ---- OSRegisterResetFunction(info): sorted insert by priority (ascending) into the doubly linked list
void OSRegisterResetFunction(OSResetFunctionInfo *info) {
    OSResetFunctionInfo *it = rq().head;
    while (it != nullptr && it->priority <= info->priority) it = it->next;
    if (it == nullptr) {                                       // append
        OSResetFunctionInfo *tail = rq().tail;
        if (tail == nullptr) rq().head = info; else tail->next = info;
        info->prev = tail; info->next = nullptr; rq().tail = info;
        return;
    }
    info->next = it;                                           // insert before `it`
    OSResetFunctionInfo *before = it->prev;
    it->prev = info;
    info->prev = before;
    if (before == nullptr) rq().head = info; else before->next = info;
}

// ---- OSResetSystem(reset = r3 (0 = restart, 1 = hot reset, 2 = return to menu), resetCode = r4, forceMenu = r5)
void OSResetSystem(int reset, uint32_t reset_code, int force_menu) {
    reinterpret_cast<void (*)(void)>(0x8008D004u)();                    // OSDisableScheduler
    reinterpret_cast<void (*)(void)>(0x80089C08u)();                    // __OSStopAudioSystem
    uint32_t saved_arena_state = 0;
    if (reset == 2 || (reset == 0 && U32(0x802613A0u - 0x7980u) != 0))
        saved_arena_state = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8009A9D0u)(1);          // __GXShutdown-like helper: returns state to restore
    // run every reset callback with final = 0 until all of them agree (all return nonzero)
    for (;;) {
        bool not_ready = false;
        for (OSResetFunctionInfo *f = rq().head; f != nullptr && !not_ready; f = f->next) not_ready |= (f->func(0) == 0);
        not_ready |= (reinterpret_cast<int32_t (*)(void)>(0x8008CA7Cu)() == 0);                // __OSSyncSram not done
        if (!not_ready) break;
    }
    if (reset == 1 && force_menu != 0) {
        uint8_t *sram = reinterpret_cast<uint8_t *(*)(void)>(0x8008C640u)();                   // __OSLockSram
        sram[0x13] |= 0x40;                                                                      // "boot to IPL menu" flag
        reinterpret_cast<void (*)(uint32_t)>(0x8008CA34u)(1);                                   // __OSUnlockSram(commit)
        while (reinterpret_cast<int32_t (*)(void)>(0x8008CA7Cu)() == 0) {}
    }
    reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();                                       // OSDisableInterrupts (never re-enabled)
    for (OSResetFunctionInfo *f = rq().head; f != nullptr; f = f->next) { if (f->func(1) == 0) break; }   // final pass, stop at the first refusal
    reinterpret_cast<int32_t (*)(void)>(0x8008CA7Cu)();
    reinterpret_cast<void (*)(void)>(0x80089E30u)();                                           // L2 disable / cache flush
    if (reset == 1) {
        reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
        U16(0xCC002002u) = 0;                                                                  // VI: disable output
        reinterpret_cast<void (*)(void)>(0x80089E0Cu)();                                       // ICDisable
        reinterpret_cast<void (*)(uint32_t)>(0x8008BC40u)(reset_code << 3);                    // __OSDoHotReset(resetCode << 3)
    } else if (reset == 0) {
        U32(0x800030ECu) = U32(0x802613A0u - 0x7980u);
        if (U32(0x802613A0u - 0x7980u) != 0) reinterpret_cast<void (*)(uint32_t)>(0x8009A9D0u)(saved_arena_state);
        // kill every thread that is ready or running: walk the thread list at 0x800000DC (next at +0x2FC, state at +0x2C8)
        for (uint32_t t = U32(0x800000DCu); t != 0;) {
            const uint32_t next = U32(t + 0x2FC);
            const uint16_t state = U16(t + 0x2C8);
            if (state == 1 || state == 4) reinterpret_cast<void (*)(uint32_t)>(0x8008D80Cu)(t);   // OSCancelThread
            t = next;
        }
        reinterpret_cast<void (*)(void)>(0x8008D044u)();                                       // OSEnableScheduler
        reinterpret_cast<void (*)(int, int)>(0x8008EBB8u)(reset, force_menu);                  // __OSLaunchMenu-style boot of the next executable
    }
    // second sweep of live threads, then clear the OS low-memory areas that the next executable must not inherit
    for (uint32_t t = U32(0x800000DCu); t != 0;) {
        const uint32_t next = U32(t + 0x2FC);
        const uint16_t state = U16(t + 0x2C8);
        if (state == 1 || state == 4) reinterpret_cast<void (*)(uint32_t)>(0x8008D80Cu)(t);
        t = next;
    }
    typedef void *(*Memset)(void *, int, uint32_t);
    const Memset ms = reinterpret_cast<Memset>(0x80082874u);
    ms(reinterpret_cast<void *>(0x80000040u), 0, 0x8C);
    ms(reinterpret_cast<void *>(0x800000D4u), 0, 0x14);
    ms(reinterpret_cast<void *>(0x800000F4u), 0, 4);
    ms(reinterpret_cast<void *>(0x80003000u), 0, 0xC0);
    ms(reinterpret_cast<void *>(0x800030C8u), 0, 0xC);
    ms(reinterpret_cast<void *>(0x800030E2u), 0, 1);
    reinterpret_cast<void (*)(uint32_t)>(0x8009A9D0u)(saved_arena_state);
}

// ---- OSGetResetCode: 0x80000000 when the soft-reset byte at 0x800030E2 is set, else (PI reset-code register 0xCC003024 & ~7) >> 3
uint32_t OSGetResetCode(void) {
    if (U8(0x800030E2u) != 0) return 0x80000000u;
    return (U32(0xCC003024u) & 0xFFFFFFF8u) >> 3;
}
}
