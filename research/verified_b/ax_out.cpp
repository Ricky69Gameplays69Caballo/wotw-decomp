// Dolphin AX AXOut.c (0x800CB174..0x800CB478): __AXOutNewFrame, __AXOutAiCallback, the DSP task init / resume / done
// callbacks. __AXOutNewFrame syncs the voice PBs, hands the command list to the DSP, services callbacks and aux, builds the
// next command list and rotates the output buffers, recording OSGetTime() checkpoints for the profiler.
#include <stdint.h>
extern "C" {

uint64_t func_8008E848(void);                 // OSGetTime
void func_800CC59C(uint32_t lessDspCycles);   // __AXSyncPBs
void func_800CB98C(void);                     // __AXPrintStudio
uint32_t func_800CAA4C(void);                 // __AXGetCommandListAddress
void func_800D09B8(uint32_t mail);            // DSPSendMailToDSP
uint32_t func_800D0980(void);                 // DSPCheckMailToDSP
void func_800CA0D8(void);                     // __AXServiceCallbackStack
void func_800CA7FC(void);                     // __AXProcessAux
void func_800CAA88(uint32_t out, uint32_t surround);   // build the next command list
void func_8009AA90(void *buf, uint32_t len);  // AIInitDMA
uint32_t func_800CBE48(void);                 // __AXGetNumVoices
uint8_t *func_800CD000(void);                 // __AXGetCurrentProfile
void func_800D0B48(void *task);               // DSPAssertTask
void func_8008DEAC(void *queue);              // OSWakeupThread

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define OUTBASE ((uint8_t *)0x8022D2A0u)
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))

static inline void stamp(uint32_t off) {
    uint64_t t = func_8008E848();
    W(OUTBASE, off + 4) = (uint32_t)t;
    W(OUTBASE, off) = (uint32_t)(t >> 32);
}

void func_800CB174(uint32_t lessDspCycles) {
    uint32_t cl;
    uint8_t *prof;

    stamp(0x4A50);
    func_800CC59C(lessDspCycles);
    func_800CB98C();
    cl = func_800CAA4C();
    func_800D09B8(0xBABE0180u);
    while (func_800D0980()) ;
    func_800D09B8(cl);
    while (func_800D0980()) ;
    func_800CA0D8();
    stamp(0x4A58);
    func_800CA7FC();
    stamp(0x4A60);
    stamp(0x4A68);
    if (SDA(0x7570)) ((void (*)(void))SDA(0x7570))();
    stamp(0x4A70);
    func_800CAA88((uint32_t)(OUTBASE + 0x780), (uint32_t)(OUTBASE + SDA(0x7588) * 0x280));
    SDA(0x7588) += 1;
    if (SDA(0x7558) == 1) {
        SDA(0x7588) = SDA(0x7588) % 3;
    } else {
        SDA(0x7588) &= 1;
        func_8009AA90(OUTBASE + SDA(0x7588) * 0x280, 0x280);
    }
    stamp(0x4A78);
    W(OUTBASE, 0x4A80) = func_800CBE48();
    prof = func_800CD000();
    if (prof) {
        int i;
        for (i = 0; i < 0x38; i++) prof[i] = OUTBASE[0x4A50 + i];
    }
}

void func_800CB3E8(void) {                     // __AXDSPInitCallback
    SDA(0x756C) = 1;
}

void func_800CB44C(void) {                     // __AXDSPDoneCallback
    SDA(0x7568) = 1;
    func_8008DEAC((void *)(0x802613A0u - 0x7560));
}
}
