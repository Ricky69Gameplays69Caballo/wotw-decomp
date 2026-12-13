// Dolphin OS OSReset.c: OSGetResetButtonState (0x8008C0D4, named func_8008C0D4 in the inventory).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;

int func_8008B060(void);                        // OSDisableInterrupts
int func_8008B088(int);                         // OSRestoreInterrupts
OSTime func_8008E868(void);                     // __OSGetSystemTime
OSTime func_8007FF50(OSTime a, OSTime b);       // 64-bit divide used by OSTicksToSeconds

#define OS_BUS_CLOCK (*(volatile uint32_t *)0x800000F8u)
#define OS_TIMER_CLOCK (OS_BUS_CLOCK / 4)
#define OSMicrosecondsToTicks(usec) (((usec) * (OS_TIMER_CLOCK / 125000)) / 8)
#define OSMillisecondsToTicks(msec) ((msec) * (OS_TIMER_CLOCK / 1000))

#define Down (*reinterpret_cast<int *>(0x802613A0u - 0x7974u))
#define LastState (*reinterpret_cast<int *>(0x802613A0u - 0x7970u))
#define HoldUp (*reinterpret_cast<OSTime *>(0x802613A0u - 0x7968u))
#define DownTime (*reinterpret_cast<OSTime *>(0x802613A0u - 0x7960u))
#define __OSStartTime (*reinterpret_cast<OSTime *>(0x802613A0u - 0x79C8u))

int func_8008C0D4(void) {
    int enabled;
    int state;
    uint32_t reg;
    OSTime now;

    enabled = func_8008B060();
    now = func_8008E868();
    reg = *(volatile uint32_t *)0xCC003000u;
    if (!(reg & 0x00010000)) {
        if (!Down) {
            Down = 1;
            state = HoldUp ? 1 : 0;
            DownTime = now;
        } else {
            state = 1;
            if (!HoldUp) {
                if (!((OSTime)OSMicrosecondsToTicks(100) < now - DownTime)) state = 0;
            }
        }
    } else if (Down) {
        Down = 0;
        state = LastState;
        if (state) HoldUp = now;
        else HoldUp = 0;
    } else if (HoldUp) {
        if ((now - HoldUp) < (OSTime)OSMillisecondsToTicks(40)) {
            state = 1;
        } else {
            HoldUp = 0;
            state = 0;
        }
    } else {
        HoldUp = 0;
        state = 0;
    }
    uint32_t minutes = *(volatile uint8_t *)0x800030E3u & 0x1F;
    if (minutes) {
        OSTime fire = (OSTime)((int32_t)(minutes * 60)) * (OSTime)OS_TIMER_CLOCK;
        if (fire + __OSStartTime < now) {
            now -= fire + __OSStartTime;
            now = func_8007FF50(now, (OSTime)OS_TIMER_CLOCK);
            now = func_8007FF50(now, 2);
            state = ((now & 1) == 0) ? 1 : 0;
        }
    }
    LastState = state;
    func_8008B088(enabled);
    return state;
}
}
