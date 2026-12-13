// Music stream per-frame update (0x800C1D04, stream state 0x80204970). Only while a stream is open (+4): a pending
// resume (+0x20) is carried out (0x800C15E8) once the stream is neither paused (+0x10) nor already resuming (+0x24);
// otherwise a queued buffer count (+0xCC) drains when the current buffer slot (+0x14 + +0xD0 * 4) is free
// (0x800C1E2C), and when both channel buffers are filled (+8) but not yet started (+0xC) the two voices (+0xB4 /
// +0xB8, hardware voice +4) get their loop start (ARAM area +0xC4 / +0xC8 plus 16 KB, 0x800C22B8) and end (area plus
// half the buffer size +0xE4, 0x800C22E4) before playback starts (0x800C1BCC).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define STATE 0x80204970u

extern "C" {
void func_800C15E8(void);                                       // resume
void func_800C1E2C(void);
void func_800C22B8(uint32_t hw, uint32_t addr);
void func_800C22E4(uint32_t hw, uint32_t addr);
void func_800C1BCC(void);
}

extern "C" void func_800C1D04(void) {
    if (W(STATE + 4) == 0)
        return;
    if (W(STATE + 0x20) != 0) {
        if (W(STATE + 0x10) == 0 && W(STATE + 0x24) == 0) {
            W(STATE + 0x20) = 0;
            W(STATE + 0x24) = 1;
            func_800C15E8();
        }
        return;
    }
    uint32_t queued = W(STATE + 0xCC);
    if (queued != 0 && W(STATE + 0x10) == 0 && W(STATE + 0x14 + W(STATE + 0xD0) * 4) == 0) {
        W(STATE + 0xCC) = queued - 1;
        func_800C1E2C();
    }
    if (W(STATE + 8) == 0 || W(STATE + 0xC) != 0)
        return;
    uint32_t half = W(STATE + 0xE4) >> 1;
    func_800C22B8(W(W(STATE + 0xB4) + 4), W(STATE + 0xC4) + 0x4000);
    func_800C22E4(W(W(STATE + 0xB4) + 4), W(STATE + 0xC4) + half);
    func_800C22B8(W(W(STATE + 0xB8) + 4), W(STATE + 0xC8) + 0x4000);
    func_800C22E4(W(W(STATE + 0xB8) + 4), W(STATE + 0xC8) + half);
    func_800C1BCC();
}
