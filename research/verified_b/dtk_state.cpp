// Dolphin DTK (DVD audio streaming) dtk.c: DTKSetState (0x8009D2A0, func_8009D2A0).
#include <stdint.h>
extern "C" {

struct DTKTrack {
    uint8_t pad[0xC];
    uint32_t eventMask;               // +0x0C
    void (*callback)(uint32_t event); // +0x10
    uint8_t dvdFileInfo[0x3C];        // +0x14
};

void func_8009AE2C(uint8_t);          // AISetStreamVolLeft
void func_8009AE58(uint8_t);          // AISetStreamVolRight
void func_8009AB6C(uint32_t);         // AISetStreamPlayState
void func_8009AB48(void);             // AIResetStreamSampleCount
void func_8009AB60(uint32_t);         // AISetStreamTrigger
void func_800951DC(void *block, void *cb);                    // DVDCancelStreamAsync
void func_80093190(void *fileInfo, uint32_t len, uint32_t off, void *cb);   // DVDPrepareStreamAsync

#define R13W(off) (*reinterpret_cast<uint32_t *>(0x802613A0u - (off)))
#define __DTKState R13W(0x76EC)
#define __DTKCurrentTrack (*reinterpret_cast<DTKTrack **>(0x802613A0u - 0x76F8u))
#define __DTKVolumeL (*reinterpret_cast<uint8_t *>(0x802613A0u - 0x76D8u))
#define __DTKVolumeR (*reinterpret_cast<uint8_t *>(0x802613A0u - 0x76D7u))
#define __DTKTrigger R13W(0x76DC)
#define __DTKShutdownFlag R13W(0x76D0)

void func_8009D2A0(uint32_t state) {
    DTKTrack *track;
    if (__DTKState == state) return;
    if (__DTKState == 3) return;                         // a DVD request is in flight
    switch (state) {
    case 0:                                              // stop
        if (__DTKCurrentTrack) {
            __DTKState = 3;
            func_8009AE2C(0);
            func_8009AE58(0);
            func_8009AB6C(0);
            func_800951DC((void *)0x801EF8C0u, (void *)0x8009D250u);
        }
        break;
    case 1:                                              // play
        if (__DTKState == 2) {
            func_8009AE2C(__DTKVolumeL);
            func_8009AE58(__DTKVolumeR);
            func_8009AB48();
            func_8009AB60(__DTKTrigger);
            func_8009AB6C(1);
            __DTKState = 1;
            track = __DTKCurrentTrack;
            if (track && track->callback && (track->eventMask & 1)) track->callback(track->eventMask & 1);
        } else if (__DTKCurrentTrack) {
            __DTKState = 3;
            func_80093190(__DTKCurrentTrack->dvdFileInfo, 0, 0, (void *)0x8009D154u);
        } else {
            __DTKState = 1;
        }
        __DTKShutdownFlag = 0;
        break;
    case 4:                                              // prepare
        if (__DTKState == 0) {
            if (__DTKCurrentTrack) {
                __DTKState = 3;
                func_80093190(__DTKCurrentTrack->dvdFileInfo, 0, 0, (void *)0x8009D1D8u);
            }
            __DTKShutdownFlag = 0;
        }
        break;
    case 2:                                              // pause
        func_8009AB6C(0);
        if (__DTKState == 1) __DTKState = 2;
        track = __DTKCurrentTrack;
        if (track && track->callback && (track->eventMask & 4)) track->callback(track->eventMask & 4);
        break;
    }
}
}
