// Dolphin SI.c: SIGetType (0x80092298).
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;

int func_8008B060(void);              // OSDisableInterrupts
int func_8008B088(int);               // OSRestoreInterrupts
OSTime func_8008E868(void);           // __OSGetSystemTime
int func_80091E94(int32_t, void *, uint32_t, void *, uint32_t, void *, OSTime);   // SITransfer

#define Type ((uint32_t *)0x80185D40u)
#define SiPoll (*reinterpret_cast<uint32_t *>(0x80185D30u))
#define TypeTime ((OSTime *)0x801EE300u)
#define cmdTypeAndStatus ((void *)(0x802613A0u - 0x791Cu))
#define OS_TIMER_CLOCK (*(volatile uint32_t *)0x800000F8u / 4)
#define OSMillisecondsToTicks(ms) ((ms) * (OS_TIMER_CLOCK / 1000))
#define OSMicrosecondsToTicks(us) (((us) * (OS_TIMER_CLOCK / 125000)) / 8)

uint32_t SIGetType(int32_t chan) {
    int enabled;
    uint32_t type;
    OSTime diff;

    enabled = func_8008B060();
    type = Type[chan];
    diff = func_8008E868() - TypeTime[chan];
    if (SiPoll & (0x80 >> chan)) {
        if (type != 8) {
            TypeTime[chan] = func_8008E868();
            func_8008B088(enabled);
            return type;
        }
        Type[chan] = type = 0x80;
    } else if (diff <= (OSTime)OSMillisecondsToTicks(50) && type != 8) {
        func_8008B088(enabled);
        return type;
    } else if (diff <= (OSTime)OSMillisecondsToTicks(75)) {
        Type[chan] = 0x80;
    } else {
        Type[chan] = type = 0x80;
    }
    TypeTime[chan] = func_8008E868();
    func_80091E94(chan, cmdTypeAndStatus, 1, &Type[chan], 3, (void *)0x80092000u, (OSTime)OSMicrosecondsToTicks(65));
    func_8008B088(enabled);
    return type;
}
}
