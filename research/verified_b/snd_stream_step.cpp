// Music stream playback (track state at 0x802583F8). 0x800BF97C starts the stream (0x800BF8CC) and marks it playing
// (0x80258400). 0x800BF9A8 queues the next segment (0x800C12CC) of the current track (+0x52C, segment +0x14 of
// +0x18); at the end of a track it remembers it (+0x530), restarts at segment 0 and, unless looping (+8), moves to
// the next track of the play list (+0x32C, position +0xC wrapping at +0x1C) and reads its segment count
// (0x800C16DC).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define TRACKS 0x802583F8u

extern "C" {
void func_800BF8CC(void);
uint32_t func_800C16DC(uint32_t track);
void func_800C12CC(uint32_t track, uint32_t segment, int a, int b);
}

extern "C" void func_800BF97C(void) {
    func_800BF8CC();
    W(0x80258400u) = 1;
}

extern "C" void func_800BF9A8(void) {
    if (W(TRACKS + 0x14) < W(TRACKS + 0x18) - 1) {
        uint32_t seg = W(TRACKS + 0x14) + 1;
        W(TRACKS + 0x14) = seg;
        func_800C12CC(W(TRACKS + 0x52C), seg, 0, 1);
        return;
    }
    W(TRACKS + 0x530) = W(TRACKS + 0x52C);
    W(TRACKS + 0x14) = 0;
    if (W(TRACKS + 8) == 0) {
        uint32_t pos = W(TRACKS + 0xC) + 1;
        W(TRACKS + 0xC) = pos;
        if (pos >= W(TRACKS + 0x1C))
            W(TRACKS + 0xC) = 0;
        uint32_t track = W(TRACKS + 0x32C + W(TRACKS + 0xC) * 4);
        W(TRACKS + 0x52C) = track;
        W(TRACKS + 0x18) = func_800C16DC(track);
    }
    func_800C12CC(W(TRACKS + 0x52C), 0, 0, 1);
}
