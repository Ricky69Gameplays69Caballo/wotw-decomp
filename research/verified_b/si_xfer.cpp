// Dolphin SI.c: SIGetResponse (0x80091D44), SITransfer (0x80091E94).
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;

struct SIPacket {                     // 0x20 bytes at 0x801EE1E0
    int32_t chan;                     // +0x00
    void *output;                     // +0x04
    uint32_t outputBytes;             // +0x08
    void *input;                      // +0x0C
    uint32_t inputBytes;              // +0x10
    void *callback;                   // +0x14
    OSTime fire;                      // +0x18
};

int func_8008B060(void);              // OSDisableInterrupts
int func_8008B088(int);               // OSRestoreInterrupts
uint32_t func_80091A5C(int32_t);      // SIGetStatus
OSTime func_8008E868(void);           // __OSGetSystemTime
void func_80089278(void *alarm, OSTime tick, void *handler);   // OSSetAlarm
int func_80091850(int32_t, void *, uint32_t, void *, uint32_t, void *);   // __SITransfer

#define SIBASE 0x801EE1E0u
#define Packet ((SIPacket *)SIBASE)
#define Alarm(chan) ((void *)(SIBASE + 0x80 + (chan) * 0x28))
#define XferTime ((OSTime *)(SIBASE + 0x140))
#define InputBufferValid ((int32_t *)(SIBASE + 0x1B0))
#define InputBuffer ((uint32_t *)(SIBASE + 0x1C0))
#define SiChan (*reinterpret_cast<int32_t *>(0x80185D2Cu))
#define __SIRegs ((volatile uint32_t *)0xCC006400u)

int SIGetResponse(int32_t chan, void *data) {
    int rc;
    int enabled = func_8008B060();
    if (func_80091A5C(chan) & 0x20) {
        InputBuffer[chan * 2 + 0] = __SIRegs[3 * chan + 1];
        InputBuffer[chan * 2 + 1] = __SIRegs[3 * chan + 2];
        InputBufferValid[chan] = 1;
    }
    rc = InputBufferValid[chan];
    InputBufferValid[chan] = 0;
    if (rc) {
        ((uint32_t *)data)[0] = InputBuffer[chan * 2 + 0];
        ((uint32_t *)data)[1] = InputBuffer[chan * 2 + 1];
    }
    func_8008B088(enabled);
    return rc;
}

int SITransfer(int32_t chan, void *output, uint32_t outputBytes, void *input, uint32_t inputBytes, void *callback, OSTime delay) {
    int enabled;
    SIPacket *packet = &Packet[chan];
    OSTime now;
    OSTime fire;

    enabled = func_8008B060();
    if (packet->chan != -1 || SiChan == chan) {
        func_8008B088(enabled);
        return 0;
    }
    now = func_8008E868();
    if (delay == 0) fire = now;
    else fire = XferTime[chan] + delay;
    if (now < fire) {
        delay = fire - now;
        func_80089278(Alarm(chan), delay, (void *)0x80091E08u);
    } else if (func_80091850(chan, output, outputBytes, input, inputBytes, callback)) {
        func_8008B088(enabled);
        return 1;
    }
    packet->chan = chan;
    packet->output = output;
    packet->outputBytes = outputBytes;
    packet->input = input;
    packet->inputBytes = inputBytes;
    packet->callback = callback;
    packet->fire = fire;
    func_8008B088(enabled);
    return 1;
}
}
