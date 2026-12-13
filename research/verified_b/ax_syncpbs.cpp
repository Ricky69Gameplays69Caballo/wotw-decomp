// Dolphin AX AXVPB.c: __AXSyncPBs (0x800CC59C, func_800CC59C). Walks the voice stacks from priority 31 down, estimating the
// DSP cycles each running voice costs (source-rate conversion, low-pass, mixer and ITD tables at 0x8018A9D8); voices that fit
// the budget are synced (0x800CBE50), the rest are silenced and queued for their drop callback. Free voices are silenced too,
// and the PB / ITD areas are flushed for the DSP.
#include <stdint.h>
extern "C" {

void func_80089CF4(void *addr, uint32_t len);   // DCInvalidateRange
void func_80089D20(void *addr, uint32_t len);   // DCFlushRange
uint32_t func_800CAA44(void);                   // __AXGetCommandListCycles
uint8_t *func_800CA0C0(uint32_t prio);          // __AXGetStackHead
void func_800CBDB4(uint8_t *dsppb);             // __AXDepopVoice
void func_800CBE50(uint8_t *vpb);               // sync one voice
void func_800CA2D4(uint8_t *vpb);               // __AXPushCallbackStack

#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define PB ((uint8_t *)0x80231D80u)
#define CYC ((uint8_t *)0x8018A9D8u)

void func_800CC59C(uint32_t lessDspCycles) {
    uint32_t cycles;
    uint32_t prio;
    uint8_t *v;

    SDA(0x7520) = 0;
    func_80089CF4(PB, 0x3D00);
    func_80089CF4(PB + 0x3D00, 0x1000);
    cycles = func_800CAA44() + 0x10000 + lessDspCycles - 0x55F0;
    for (prio = 0x1F; prio; prio--) {
        for (v = func_800CA0C0(prio); v; v = (uint8_t *)W(v, 0)) {
            if (W(v, 0x20)) func_800CBDB4(PB + W(v, 0x18) * 0xF4);
            if (H(v, 0x146) == 1 || W(v, 0x28)) {
                uint32_t m;
                if (H(v, 0x140) != 2) cycles += W(CYC, H(v, 0x1DE) * 4);
                if (H(v, 0x1F2)) cycles += 0x22B;
                m = H(v, 0x144);
                cycles = W(CYC + ((m >> 2) & 0x7C), 0x54) + W(CYC + ((m >> 7) & 0x7C), 0x54) + 0x8C + cycles + W(CYC + ((m << 2) & 0x3C), 0x14);
                if (SDA(0x7528) > cycles) {
                    func_800CBE50(v);
                } else {
                    uint8_t *dsp = PB + W(v, 0x18) * 0xF4;
                    if (H(dsp, 0xE) == 1) func_800CBDB4(dsp);
                    H(dsp, 0x4C) = 0;
                    H(dsp, 0x4A) = 0;
                    H(dsp, 0x48) = 0;
                    H(dsp, 0x46) = 0;
                    H(dsp, 0x44) = 0;
                    H(dsp, 0xE) = 0;
                    H(v, 0x146) = 0;
                    func_800CA2D4(v);
                }
            } else {
                func_800CBE50(v);
            }
            W(v, 0x1C) = 0;
            W(v, 0x20) = 0;
            W(v, 0x28) = 0;
            W(v, 0x24) = 0;
            W(v, 0x30) = (uint32_t)(v + 0x34);
        }
    }
    SDA(0x7524) = cycles;
    for (v = func_800CA0C0(0); v; v = (uint8_t *)W(v, 0)) {
        if (W(v, 0x20)) func_800CBDB4(PB + W(v, 0x18) * 0xF4);
        W(v, 0x20) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0x4C) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0x4A) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0x48) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0x46) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0x44) = 0;
        H(PB + W(v, 0x18) * 0xF4, 0xE) = 0;
    }
    func_80089D20(PB, 0x3D00);
    func_80089D20(PB + 0x3D00, 0x1000);
    func_80089D20(PB + 0x4D00, 0x4000);
}
}
