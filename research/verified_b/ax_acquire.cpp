// Dolphin AX AXVPB.c: AXAcquireVoice (0x800CA394, func_800CA394). Takes a free voice, or steals the oldest voice of the
// lowest priority below the requested one (notifying its owner), pushes it on the priority's stack and resets its PB.
#include <stdint.h>
extern "C" {

typedef void (*AXVoiceCallback)(void *vpb);

int func_8008B060(void);              // OSDisableInterrupts
int func_8008B088(int);               // OSRestoreInterrupts
void func_800CC820(uint8_t *vpb);     // __AXSetPBDefault

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define __AXStackHead ((uint8_t **)0x80229E90u)
#define __AXStackTail ((uint8_t **)0x80229F10u)

uint8_t *func_800CA394(uint32_t priority, AXVoiceCallback callback, uint32_t userContext) {
    int old = func_8008B060();
    uint8_t *pvpb = __AXStackHead[0];
    uint32_t i;

    if (pvpb) __AXStackHead[0] = (uint8_t *)W(pvpb, 0);
    if (!pvpb) {
        for (i = 1; i < priority; i++) {
            uint8_t *head = __AXStackHead[i];
            uint8_t *got = 0;
            if (head) {
                uint8_t *tail = __AXStackTail[i];
                if (head == tail) {
                    __AXStackTail[i] = 0;
                    got = head;
                    __AXStackHead[i] = 0;
                } else if (tail) {
                    got = tail;
                    __AXStackTail[i] = (uint8_t *)W(tail, 4);
                    W(__AXStackTail[i], 0) = 0;
                }
            }
            pvpb = got;
            if (got) {
                if (H(got, 0x146) == 1) W(got, 0x20) = 1;
                if (W(got, 0x10)) ((AXVoiceCallback)W(got, 0x10))(got);
                break;
            }
        }
    }
    if (pvpb) {
        W(pvpb, 0) = (uint32_t)__AXStackHead[priority];
        W(pvpb, 4) = 0;
        if (W(pvpb, 0)) {
            W(__AXStackHead[priority], 4) = (uint32_t)pvpb;
            __AXStackHead[priority] = pvpb;
        } else {
            __AXStackTail[priority] = pvpb;
            __AXStackHead[priority] = pvpb;
        }
        W(pvpb, 0xC) = priority;
        W(pvpb, 0x10) = (uint32_t)callback;
        W(pvpb, 0x14) = userContext;
        func_800CC820(pvpb);
    }
    func_8008B088(old);
    return pvpb;
}
}
