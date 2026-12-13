// Dolphin AX AXOut.c: __AXOutAiCallback (0x800CB32C) and __AXDSPResumeCallback (0x800CB3F4), kept apart from
// __AXOutNewFrame (ax_out.cpp) so their calls into it stay external.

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
void func_800CB174(uint32_t lessDspCycles);   // __AXOutNewFrame

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define OUTBASE ((uint8_t *)0x8022D2A0u)
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))

void func_800CB32C(void) {                     // __AXOutAiCallback
    if (SDA(0x7580) == 0) {
        uint64_t t = func_8008E848();
        SDA(0x7574) = (uint32_t)t;
        SDA(0x7578) = (uint32_t)(t >> 32);
    }
    if (SDA(0x7580) == 1) {
        SDA(0x7580) = 0;
        func_800CB174(0);
    } else {
        SDA(0x7580) = 2;
        func_800D0B48((void *)0x80231CA0u);
    }
    if (SDA(0x7558) == 1) {
        func_8009AA90(OUTBASE + SDA(0x7584) * 0x280, 0x280);
        SDA(0x7584) = SDA(0x7584) + 1;
        SDA(0x7584) = SDA(0x7584) % 3;
    }
}

void func_800CB3F4(void) {                     // __AXDSPResumeCallback
    if (SDA(0x7580) == 2) {
        uint64_t t;
        SDA(0x7580) = 0;
        t = func_8008E848();
        func_800CB174(((uint32_t)t - SDA(0x7574)) >> 2);
    } else {
        SDA(0x7580) = 1;
    }
}

}
