// Dolphin DTK (DVD audio streaming) dtk.c state callbacks just before DTKSetState: start-playing (0x8009D154:
// restore the stream volume, reset the sample count, arm the trigger, start AI streaming, queue a DVD status
// request, state 1, user event bit 0), stop (0x8009D1D8: mute and stop AI streaming, state 2, user event bit 5)
// and the cancel-complete callback (0x8009D250: user event bit 1, state 0).
#include <stdint.h>
extern "C" {

struct DTKTrack {
    uint8_t pad[0xC];
    uint32_t eventMask;               // +0x0C
    void (*callback)(uint32_t event); // +0x10
};

void func_8009AE2C(uint8_t);          // AISetStreamVolLeft
void func_8009AE58(uint8_t);          // AISetStreamVolRight
void func_8009AB6C(uint32_t);         // AISetStreamPlayState
void func_8009AB48(void);             // AIResetStreamSampleCount
void func_8009AB60(uint32_t);         // AISetStreamTrigger
void func_80095298(void *block, void *cb);

#define R13W(off) (*reinterpret_cast<volatile uint32_t *>(0x802613A0u - (off)))
#define __DTKState R13W(0x76EC)
#define __DTKCurrentTrack (*reinterpret_cast<DTKTrack *volatile *>(0x802613A0u - 0x76F8u))
#define __DTKVolumeL (*reinterpret_cast<volatile uint8_t *>(0x802613A0u - 0x76D8u))
#define __DTKVolumeR (*reinterpret_cast<volatile uint8_t *>(0x802613A0u - 0x76D7u))
#define __DTKTrigger R13W(0x76DC)

void func_8009D154(void) {
    func_8009AE2C(__DTKVolumeL);
    func_8009AE58(__DTKVolumeR);
    func_8009AB48();
    func_8009AB60(__DTKTrigger);
    func_8009AB6C(1);
    func_80095298((void *)0x801EF7A0u, 0);
    DTKTrack *t = __DTKCurrentTrack;
    __DTKState = 1;
    if (t && t->callback && (t->eventMask & 1))
        t->callback(1);
}

void func_8009D1D8(void) {
    func_8009AE2C(0);
    func_8009AE58(0);
    func_8009AB6C(0);
    func_80095298((void *)0x801EF7D0u, 0);
    DTKTrack *t = __DTKCurrentTrack;
    __DTKState = 2;
    if (t && t->callback && (t->eventMask & 0x20))
        t->callback(0x20);
}

void func_8009D250(void) {
    DTKTrack *t = __DTKCurrentTrack;
    if (t && t->callback && (t->eventMask & 2))
        t->callback(2);
    __DTKState = 0;
}
}
