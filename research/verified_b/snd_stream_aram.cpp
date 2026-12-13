// Stream buffer -> ARAM. func_800C6670 (0x800C6670) posts the ARQ transfer(s) for the buffer half that was just read (mono:
// one transfer, stereo: left / right halves of the interleaved block), tagging the last one with (half << 16 | stream) so
// the completion callback func_800C68CC (0x800C68CC) can clear the half's busy flag and handle end-of-file (loop restart
// or stop). func_800C68C8 is an empty callback. func_800C6974 (0x800C6974) is the per-frame stream manager: resumes paused
// streams, starts playback once the first buffer is resident (setting the loop window), and schedules the next read.
#include <stdint.h>
extern "C" {

void func_80089D20(void *addr, uint32_t len);   // DCFlushRange
void func_800C0DE8(void *buf, uint32_t len);    // cache maintenance
uint32_t func_800C0D88(void);                   // next ARQ request slot
void func_8009B594(void *req, uint32_t owner, uint32_t type, uint32_t prio, void *src, uint32_t dst, uint32_t len, void *cb);   // ARQPostRequest
void func_800C03A8(const char *fmt, ...);
void func_800C6D68(uint8_t *st);                // loop the stream
int32_t func_800C4CBC(uint32_t slot);           // slot -> handle
void func_800C40A0(uint32_t handle);            // resume voice
void func_800C6C00(uint8_t *st);                // free stream
void func_800C0D28(uint8_t *ch, uint32_t pos);  // loop start
void func_800C0D58(uint8_t *ch, uint32_t pos);  // loop end
void func_800C4470(uint8_t *ch);                // start channel
void func_800C63D4(uint8_t *st);                // next read

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define STREAMS ((uint8_t *)0x8020921Cu)
#define ARQ ((uint8_t *)0x80204534u)
#define CH(i) ((uint8_t *)(0x80204E1Cu + (i) * 0x98))
#define CHUSED ((uint32_t *)0x80208D1Cu)
#define CB_DONE ((void *)0x800C68CCu)

void func_800C6670(uint8_t *st) {
    uint32_t half = W(st, 0x64) == 0;
    uint32_t len;

    if (W(st, 0x90) == 0) {
        uint32_t tag = (half << 16) + H(st, 0x46);
        void *src;
        len = 0x8000;
        if (W(st, 0x74) && W(st, 0x98)) len = (W(st, 0x94) + 0x1F) & ~0x1Fu;
        src = (void *)W(st, 0x54 + half * 4);
        func_80089D20(src, len);
        func_800C0DE8((void *)W(st, 0x54 + half * 4), len);
        func_8009B594(ARQ + func_800C0D88() * 32, tag, 0, 1, (void *)W(st, 0x54 + half * 4), W(st, 0x5C + half * 4), len, CB_DONE);
        W(st, 0x4C + half * 4) = 1;
    } else if (W(st, 0x90) == 1) {
        uint8_t *src;
        uint32_t dst, tag;
        len = W(st, 0x98) ? ((W(st, 0xE8) >> 1) + 0x1F) & ~0x1Fu : 0x4000;
        if (W(st, 0x74) && !W(st, 0x98)) len = ((W(st, 0x94) >> 1) + 0x1F) & ~0x1Fu;
        if (half == 0) {
            src = (uint8_t *)W(st, 0x54);
            dst = W(st, 0x5C);
        } else {
            src = (uint8_t *)W(st, 0x58);
            dst = W(st, 0x5C) + 0x4000;
        }
        func_80089D20(src, len);
        func_800C0DE8(src, len);
        func_8009B594(ARQ + func_800C0D88() * 32, 0, 0, 1, src, dst, len, 0);
        tag = (half << 16) + H(st, 0x46);
        if (half == 0) {
            src = (uint8_t *)W(st, 0x54) + len;
            dst = W(st, 0x60);
        } else {
            src = (uint8_t *)W(st, 0x58) + len;
            dst = W(st, 0x60) + 0x4000;
        }
        func_80089D20(src, len);
        func_800C0DE8(src, len);
        func_8009B594(ARQ + func_800C0D88() * 32, tag, 0, 1, src, dst, len, CB_DONE);
        W(st, 0x4C + half * 4) = 1;
    } else {
        func_800C03A8((const char *)0x800F9C1Cu);
    }
}

void func_800C68C8(void) {}

void func_800C68CC(uint8_t *req) {
    uint32_t si = H(req, 6);
    uint32_t half = H(req, 4);
    uint8_t *st = STREAMS + si * 0xF0;

    W(STREAMS + 0x4C, half * 4 + si * 0xF0) = 0;
    if (W(st, 0x74)) {
        if (W(st, 0xA0)) func_800C6D68(st);
        else W(st, 0x68) = 0;
        if (W(STREAMS + si * 0xF0, 0x98)) W(STREAMS + si * 0xF0, 0x74) = 0;
    }
}

void func_800C6974(void) {
    uint8_t *S = STREAMS;
    uint32_t i;

    for (i = 0; i < 1; i++, S += 0xF0) {       // a single stream
        uint8_t *v;
        if (W(S, 0x88)) {
            v = (uint8_t *)W(S, 0);
            if (!v || W(S, 0x48) || W(v, 0x40) == 2) continue;
            W(S, 0x88) = 0;
            if (W(v, 0x40) == 1) {
                int32_t h;
                W(v, 0x40) = 2;
                h = func_800C4CBC(W(CH(W(W(S, 0), 0)), 0));
                if (h != -1) func_800C40A0(h);
            }
            continue;
        }
        if (W(S, 0xE4) && W(S, 0x80) == 0) {
            v = (uint8_t *)W(S, 0);
            if (!v) {
                func_800C6C00(S);
                continue;
            }
            if (W(v, 0x40) != 2) {
                uint32_t c;
                if (W(S, 0x90) == 0) {
                    c = W(v, 0);
                } else {
                    uint32_t len = W(S, 0xE8) >> 1;
                    c = W(v, 0);
                    if (W(S, 0x7C) > 0x8000) {
                        func_800C0D28(CH(c), W(S, 0x5C) + 0x4000);
                        func_800C0D58(CH(c), W(S, 0x5C) + len);
                    } else {
                        func_800C0D58(CH(c), W(S, 0x5C) + len);
                    }
                    func_800C4470(CH(c));
                    CHUSED[c] = 2;
                    c = W(W(S, 0), 4);
                    if (W(S, 0x7C) > 0x8000) {
                        func_800C0D28(CH(c), W(S, 0x60) + 0x4000);
                        func_800C0D58(CH(c), W(S, 0x60) + len);
                    } else {
                        func_800C0D58(CH(c), W(S, 0x60) + len);
                    }
                }
                func_800C4470(CH(c));
                W(S, 0x84) = 1;
                CHUSED[c] = 2;
                W(S, 0x80) = 1;
                W(S, 0xA4) = 0;
                W(S, 0x8C) = 0;
            }
        }
        if (W(S, 0x6C) && W(S, 0x48) == 0 && W(S, 0x4C + W(S, 0x64) * 4) == 0) {
            W(S, 0x6C) -= 1;
            func_800C63D4(S);
        }
    }
}
}
