// Stream reader. func_800C63D4 (0x800C63D4) issues the next DVD read of up to 32 KB into the stream's current buffer
// (zero-padding the tail of the last block of a non-looping stream) and flips the buffer index; func_800C6520 (0x800C6520)
// is the read-done callback: on the first completion of a looping stream whose whole file fits it also preloads the loop
// buffer, re-arms the stereo split, and hands the data to the ARAM upload (0x800C6670).
#include <stdint.h>
extern "C" {

void func_800C0460(const char *fmt, ...);
void func_800C03A8(const char *fmt, ...);
void *func_80082874(void *dst, int c, uint32_t n);                 // memset
void func_800C0DE8(void *buf, uint32_t len);                       // cache maintenance
int func_800930A0(void *fi, void *buf, uint32_t len, uint32_t off, void *cb, uint32_t prio);   // DVDReadAsyncPrio
uint32_t func_800C6E38(uint8_t *st);                               // stereo split position
void func_800C6670(uint8_t *st);                                   // upload buffer to ARAM

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define STREAMS ((uint8_t *)0x8020921Cu)

void func_800C63D4(uint8_t *st) {
    uint32_t chunk = 0x8000;
    uint32_t len = 0x8000;
    uint32_t off = W(st, 0x68);
    uint32_t idx = W(st, 0x64);
    uint32_t pos = W(st, 0x78) + off;
    int32_t padded;
    int ok;

    if (off + chunk >= W(st, 0x7C)) {
        len = W(st, 0x7C) - off;
        func_800C0460((const char *)0x800F9B94u);
        W(st, 0x74) = 1;
        W(st, 0x6C) = 0;
        W(st, 0xA4) = idx;
    }
    padded = (len + 0x1F) & ~0x1Fu;
    if (padded <= 0) {
        func_800C03A8((const char *)0x800F9BACu, padded);
        return;
    }
    if (W(st, 0x98) == 0 && W(st, 0x74)) func_80082874((uint8_t *)W(st, 0x54 + idx * 4) + len, 0, chunk - padded);
    W(st, 0x48) = 1;
    W(st, 0x64) = W(st, 0x64) == 0;
    func_800C0DE8((void *)W(st, 0x54 + idx * 4), padded);
    ok = func_800930A0(st + 8, (void *)W(st, 0x54 + idx * 4), padded, pos, (void *)0x800C6520u, 2);
    if (ok) {
        W(st, 0x94) = padded;
        W(st, 0x68) += padded;
    } else {
        func_800C03A8((const char *)0x800F9BD4u);
        W(st, 0x48) = ok;
    }
}

void func_800C6520(int32_t result, uint8_t *fi) {
    uint8_t *st = STREAMS;
    uint32_t i;

    if (result == -1) {
        func_800C03A8((const char *)0x800F9BFCu);
        return;
    }
    for (i = 0; i < 1; i++, st += 0xF0) {      // a single stream
        if (fi != st + 8) continue;
        if (W(st, 4) == 0) return;
        if (W(st, 0xE4) == 0) {
            W(st, 0xE4) = 1;
            if (W(st, 0xA0) != 0 && W(st, 0x94) == W(st, 0x68)) {
                void *buf = (void *)W(st, 0x9C);
                func_800C0DE8(buf, 0x8000);
                func_800930A0(st + 0xA8, buf, 0x8000, 0, (void *)0x800C6D64u, 2);
            }
        }
        if (W(st, 0x90) == 1 && W(st, 0x98)) W(st, 0xE8) = func_800C6E38(st);
        func_800C6670(st);
        W(st, 0x48) = 0;
        return;
    }
}
}
