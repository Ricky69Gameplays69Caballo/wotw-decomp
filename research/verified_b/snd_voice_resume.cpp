// Resume a paused voice (0x800C40A0, func_800C40A0): restarts the voice's paused channels (state 3 -> 2), unless it is the
// streamed voice and the stream is still waiting for data; marks the slot (and the stream's owner slot) as playing.
#include <stdint.h>
extern "C" {

void func_800C03A8(const char *fmt, ...);
int32_t func_800C4C84(uint32_t handle);    // handle -> voice slot
void func_800C45A4(uint8_t *ch);           // unpause channel

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define SLOTS ((uint8_t *)0x8020741Cu)
#define STREAMS ((uint8_t *)0x8020921Cu)
#define CH(i) ((uint8_t *)(0x80204E1Cu + (i) * 0x98))
#define CHUSED ((uint32_t *)0x80208D1Cu)

void func_800C40A0(uint32_t handle) {
    int streamed = 0;
    int32_t slot;
    uint8_t *v;
    uint32_t c;
    int32_t c2;
    uint32_t i;

    if (!SDA(0x7C70)) return;
    func_800C03A8((const char *)0x800F97A4u);
    slot = func_800C4C84(handle);
    if (slot < 0) return;
    v = SLOTS + slot * 0x64;
    if (W(v, 0x5C) == 0) return;
    for (i = 0; i < 1; i++) {                  // a single stream
        if (W(STREAMS + i * 0xF0, 0) == (uint32_t)v) {
            streamed = 1;
            break;
        }
    }
    if (streamed) W(W(STREAMS, 0), 0x40) = 1;
    c = W(v, 0);
    if (CHUSED[c] != 3) return;
    if (streamed && W(STREAMS, 0x88) != 0) return;
    func_800C45A4(CH(c));
    CHUSED[c] = 2;
    c2 = W(v, 4);
    if (c2 >= 0) {
        if (CHUSED[c2] == 3) func_800C45A4(CH(c2));
        CHUSED[c2] = 2;
    }
    W(v, 0x40) = 1;
}
}
