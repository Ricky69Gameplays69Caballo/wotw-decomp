// func_8008031C (0x8008031C, 388 bytes) and func_80080674 (0x80080674, 432 bytes): output-queue flush and event dispatcher of the
// debug print/log channel (buffers described at 0x801ED384..0x801ED390).
#include "H_common.h"
extern "C" {

// queue state (all in the 0x801ED380 block): cursor, remaining whole 0x400-byte chunks minus one, tail byte count, "more pending" flag
#define Q_CURSOR      U32(0x801ED384u)
#define Q_CHUNKS_LEFT S32(0x801ED388u)
#define Q_TAIL        U32(0x801ED38Cu)
#define Q_MORE        U32(0x801ED390u)

typedef void (*FillFn)(void);
typedef void (*SendFn)(uint32_t src, uint32_t length);

// ---- func_8008031C
void func_8008031C(void) {
    if (U32(0x80183CF0u) == 1) reinterpret_cast<FillFn>(0x8008027Cu)();            // mode 1: refill first
    while (U32(0xCC006834u) & 1u) {}                                                // wait for the previous EXI DMA
    // drain the queued whole chunks, then the tail
    if (--Q_CHUNKS_LEFT != -1) {
        do {
            reinterpret_cast<SendFn>(0x8007FCBCu)(Q_CURSOR, 0x400u);
            --Q_CHUNKS_LEFT;
            Q_CURSOR += 0x400u;
        } while (Q_CHUNKS_LEFT != -1);
    }
    if (Q_TAIL != 0) {
        reinterpret_cast<SendFn>(0x8007FCBCu)(Q_CURSOR, Q_TAIL);
        Q_TAIL = 0;
    }
    U32(0xCC006828u) = 0;                                                           // EXI ch2 parameters cleared
    while (Q_MORE != 0) {                                                           // more data produced meanwhile
        reinterpret_cast<FillFn>(0x8008027Cu)();
        if (--Q_CHUNKS_LEFT != -1) {
            do {
                reinterpret_cast<SendFn>(0x8007FCBCu)(Q_CURSOR, 0x400u);
                --Q_CHUNKS_LEFT;
                Q_CURSOR += 0x400u;
            } while (Q_CHUNKS_LEFT != -1);
        }
        if (Q_TAIL != 0) {
            reinterpret_cast<SendFn>(0x8007FCBCu)(Q_CURSOR, Q_TAIL);
            Q_TAIL = 0;
        }
        U32(0xCC006828u) = 0;
    }
    reinterpret_cast<FillFn>(0x80080548u)();                                        // finish / re-arm
}

// ---- func_80080674 : event dispatcher on `event` (r3)
void func_80080674(int32_t event) {
    switch (event) {
    case 1:  reinterpret_cast<void (*)(int32_t)>(0x8008014Cu)(event); break;                         // start a transfer
    case 2:
    case 4:  ++U32(0x80183CFCu); break;                                              // count completions / errors
    case 5:  reinterpret_cast<void (*)(int32_t)>(0x800804A0u)(event); break;
    default: break;                                                                  // 0 and 3: nothing
    }
}
}

