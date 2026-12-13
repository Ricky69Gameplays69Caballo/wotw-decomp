// UNVERIFIED draft. OSInitAlloc (0x80089950), OSCreateHeap (0x800899C0), __OSInitAudioSystem (0x80089A4C), __OSStopAudioSystem (0x80089C08).
#include "H_common.h"
extern "C" {

struct Cell { Cell *prev; Cell *next; int32_t size; };            // free-list cell stored in the first 0x20 bytes of a free block
struct HeapDesc { int32_t size; Cell *free; Cell *allocated; };   // 12 bytes; size < 0 means "unused"

#define HEAP_ARRAY  (*reinterpret_cast<HeapDesc **>(0x802613A0u - 0x79B8u))
#define NUM_HEAPS   (*reinterpret_cast<int32_t *>(0x802613A0u - 0x79B4u))
#define ARENA_END   (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79B0u))
#define ARENA_START (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79ACu))
#define CURR_HEAP   (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7EC0u))

// ---- OSInitAlloc(lo = r3, hi = r4, maxHeaps = r5) : returns the new arena low mark
void *OSInitAlloc(void *arena_lo, void *arena_hi, int max_heaps) {
    HEAP_ARRAY = static_cast<HeapDesc *>(arena_lo);
    NUM_HEAPS = max_heaps;
    for (int i = 0; i < max_heaps; ++i) { HEAP_ARRAY[i].size = -1; HEAP_ARRAY[i].free = nullptr; HEAP_ARRAY[i].allocated = nullptr; }
    ARENA_START = reinterpret_cast<uint32_t>(arena_hi) & ~0x1Fu;                       // hi rounded down to 32 bytes
    CURR_HEAP = -1;
    uint32_t lo = reinterpret_cast<uint32_t>(arena_lo) + static_cast<uint32_t>(max_heaps) * 12u;
    ARENA_END = (lo + 0x1Fu) & ~0x1Fu;                                                  // first usable address, 32-byte aligned
    return reinterpret_cast<void *>(ARENA_END);
}

// ---- OSCreateHeap(start = r3, end = r4) : returns the heap index or -1
int OSCreateHeap(void *start, void *end) {
    Cell *base = reinterpret_cast<Cell *>((reinterpret_cast<uint32_t>(start) + 0x1Fu) & ~0x1Fu);
    const uint32_t limit = reinterpret_cast<uint32_t>(end) & ~0x1Fu;
    for (int i = 0; i < NUM_HEAPS; ++i) {
        HeapDesc *heap = &HEAP_ARRAY[i];
        if (heap->size < 0) {
            heap->size = static_cast<int32_t>(limit - reinterpret_cast<uint32_t>(base));
            base->prev = nullptr; base->next = nullptr;
            base->size = heap->size;                                                    // one free cell spanning the heap
            heap->free = base;
            heap->allocated = nullptr;
            return i;
        }
    }
    return -1;
}

// ---- __OSInitAudioSystem (444 B): boots the DSP with the small stub program.
//   1. saves 0x80 bytes of the top of the arena into 0x80000000.. area (memcpy from arena_hi-0x80 to the low-memory scratch), copies the DSP boot
//      stub (0x80184B30, 0x80 bytes) over it and flushes (DCFlushRange 0x80089D20);
//   2. DSP interface 0xCC005000: writes DSPCR 0x8AC (reset+halt+...) with RESET set, waits for it to clear, then waits for the DSP mailbox
//      (reg 0x5004/0x5006) high bit to clear; programs the ARAM DMA registers 0xCC005020/24/28 (main address 0x01000000, ARAM address 0, size 0x20)
//      and waits for the DMA-complete bit (0x20 of DSPCR) twice with a 0x892-tick delay between the two transfers (OSGetTick = 0x8008E860);
//   3. restores DSPCR and the mailbox state, waits for the halt acknowledge and finally copies the saved 0x80 bytes back.
void __OSInitAudioSystem(void) {
    const uint32_t arena_hi = reinterpret_cast<uint32_t (*)(void)>(0x80089A2Cu)();
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(arena_hi - 0x80, 0x80900000u - 0x80900000u + 0x81000000u - 0x1000000u, 0x80);     // save low-memory scratch
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(0x81000000u - 0x1000000u, 0x80184B30u, 0x80);     // install the stub
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x81000000u - 0x1000000u, 0x80);                           // DCFlushRange
    volatile uint16_t *dsp = reinterpret_cast<volatile uint16_t *>(0xCC005000u);
    dsp[0x12 / 2] = 0x43;                                         // AR_DMA control
    dsp[0x0A / 2] = 0x08AC;                                        // DSPCR
    dsp[0x0A / 2] |= 1;                                            // RESET
    while (dsp[0x0A / 2] & 1) {}
    do { dsp[0] = 0; } while ((dsp[2] << 16 | dsp[3]) & 0x80000000u);   // wait for the DSP mailbox to be free
    volatile uint32_t *ar = reinterpret_cast<volatile uint32_t *>(0xCC005000u);
    ar[0x20 / 4] = 0x01000000u; ar[0x24 / 4] = 0; ar[0x28 / 4] = 0x20;     // DMA: 0x20 bytes
    while (!(dsp[0x0A / 2] & 0x20)) {}
    dsp[0x0A / 2] = dsp[0x0A / 2];                                 // ack
    const uint32_t t0 = reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)();
    while (reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)() - t0 < 0x892u) {}
    ar[0x20 / 4] = 0x01000000u; ar[0x24 / 4] = 0; ar[0x28 / 4] = 0x20;
    while (!(dsp[0x0A / 2] & 0x20)) {}
    dsp[0x0A / 2] = dsp[0x0A / 2];
    dsp[0x0A / 2] &= ~0x0200u;                                      // clear DSP halt-request
    while (dsp[0x0A / 2] & 0x0400u) {}                              // wait
    dsp[0x0A / 2] &= ~0x0004u;
    reinterpret_cast<void>(0);
    dsp[0x0A / 2] = 0x08AC | 4; dsp[0x0A / 2] |= 1; while (dsp[0x0A / 2] & 1) {}
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(0x81000000u - 0x1000000u, arena_hi - 0x80, 0x80);   // restore
}

// ---- __OSStopAudioSystem (216 B): halts the DSP.
void __OSStopAudioSystem(void) {
    volatile uint16_t *dsp = reinterpret_cast<volatile uint16_t *>(0xCC005000u);
    dsp[0x0A / 2] = 0x0804;                                        // DSPCR: halt + reset request
    dsp[0x36 / 2] &= 0x7FFF;                                       // AR size register: clear top bit
    while (dsp[0x0A / 2] & 0x0400u) {}                             // wait for DSP interrupt
    while (dsp[0x0A / 2] & 0x0200u) {}
    dsp[0x0A / 2] = 0x08AC;
    dsp[0] = 0;
    while ((dsp[2] << 16 | dsp[3]) & 0x80000000u) {}               // mailbox
    const uint32_t t0 = reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)();
    while (reinterpret_cast<uint32_t (*)(void)>(0x8008E860u)() - t0 < 0x2Cu) {}
    dsp[0x0A / 2] |= 1;                                            // RESET
    while (dsp[0x0A / 2] & 1) {}
}
}
