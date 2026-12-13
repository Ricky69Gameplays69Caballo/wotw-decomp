// Dolphin SI.c / SISamplingRate.c: SIGetTypeAsync (0x8009245C), SISetSamplingRate (0x80092708).
#include <stdint.h>
extern "C" {

typedef void (*SITypeCallback)(int32_t chan, uint32_t type);
struct XY { uint16_t line; uint8_t count; uint8_t pad; };

int func_8008B060(void);                 // OSDisableInterrupts
int func_8008B088(int);                  // OSRestoreInterrupts
uint32_t func_80092298(int32_t);         // SIGetType
int func_80098AA0(void);                 // VIGetTvFormat
void func_80091AFC(uint32_t line, uint8_t count);   // SISetXY
void func_8008A9B4(const char *, ...);   // OSReport

#define Type ((uint32_t *)0x80185D40u)
#define TypeCallback ((SITypeCallback *)0x801EE340u)
#define SamplingRate (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7910u))
#define XYNTSC ((XY *)0x80185E00u)
#define XYPAL ((XY *)0x80185E30u)

uint32_t SIGetTypeAsync(int32_t chan, SITypeCallback callback) {
    int enabled = func_8008B060();
    uint32_t type = func_80092298(chan);
    if (Type[chan] & 0x80) {
        int i;
        for (i = 0; i < 4; ++i) {
            if (TypeCallback[chan * 4 + i] == callback) break;
            if (TypeCallback[chan * 4 + i] == 0) {
                TypeCallback[chan * 4 + i] = callback;
                break;
            }
        }
    } else {
        callback(chan, type);
    }
    func_8008B088(enabled);
    return type;
}

void SISetSamplingRate(uint32_t msec) {
    XY *xy;
    int progressive;
    int enabled;

    if (msec > 11) msec = 11;
    enabled = func_8008B060();
    SamplingRate = msec;
    switch (func_80098AA0()) {
    case 0:
    case 2:
    case 5:
        xy = XYNTSC;
        break;
    case 1:
        xy = XYPAL;
        break;
    default:
        func_8008A9B4((const char *)0x80185E60u);
        msec = 0;
        xy = XYNTSC;
        break;
    }
    progressive = *(volatile uint16_t *)0xCC00206Cu & 1;
    func_80091AFC((progressive ? 2u : 1u) * xy[msec].line, xy[msec].count);
    func_8008B088(enabled);
}
}
