// Dolphin OS OSAlarm.c: InsertAlarm (0x80089028), OSSetAlarm (0x80089278), OSCancelAlarm (0x800892E0), DecrementerExceptionCallback (0x800893FC).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;
struct OSContext;
struct OSAlarm;
typedef void (*OSAlarmHandler)(OSAlarm *, OSContext *);

struct OSAlarm {
    OSAlarmHandler handler;     // +0x00
    uint32_t tag;               // +0x04
    OSTime fire;                // +0x08
    OSAlarm *prev;              // +0x10
    OSAlarm *next;              // +0x14
    OSTime period;              // +0x18
    OSTime start;               // +0x20
};
struct OSAlarmQueue { OSAlarm *head; OSAlarm *tail; };

#define AlarmQueue (*reinterpret_cast<OSAlarmQueue *>(0x802613A0u - 0x79C0u))

OSTime func_8008E868(void);                  // __OSGetSystemTime
void func_800883F0(int32_t ticks);           // PPCMtdec
int func_8008B060(void);                     // OSDisableInterrupts
int func_8008B088(int);                      // OSRestoreInterrupts
void func_8008D004(void);                    // OSDisableScheduler (returns previous count)
void func_8008D044(void);                    // OSEnableScheduler
void func_8008D510(void);                    // __OSReschedule
void func_8008A560(OSContext *);             // OSClearContext
void func_8008A398(OSContext *);             // OSSetCurrentContext
void func_8008A480(OSContext *);             // OSLoadContext

static void SetTimer(OSAlarm *alarm) {
    OSTime delta = alarm->fire - func_8008E868();
    if (delta < 0) func_800883F0(0);
    else if (delta < 0x80000000LL) func_800883F0((int32_t)delta);
    else func_800883F0(0x7fffffff);
}

void InsertAlarm(OSAlarm *alarm, OSTime fire, OSAlarmHandler handler) {
    OSAlarm *next;
    OSAlarm *prev;

    if (0 < alarm->period) {
        OSTime time = func_8008E868();
        fire = alarm->start;
        if (alarm->start < time) {
            fire += alarm->period * ((time - alarm->start) / alarm->period + 1);
        }
    }
    alarm->handler = handler;
    alarm->fire = fire;
    for (next = AlarmQueue.head; next; next = next->next) {
        if (next->fire <= fire) continue;
        alarm->prev = next->prev;
        next->prev = alarm;
        alarm->next = next;
        prev = alarm->prev;
        if (prev) prev->next = alarm;
        else {
            AlarmQueue.head = alarm;
            SetTimer(alarm);
        }
        return;
    }
    alarm->next = 0;
    prev = AlarmQueue.tail;
    AlarmQueue.tail = alarm;
    alarm->prev = prev;
    if (prev) prev->next = alarm;
    else {
        AlarmQueue.head = AlarmQueue.tail = alarm;
        SetTimer(alarm);
    }
}

void OSSetAlarm(OSAlarm *alarm, OSTime tick, OSAlarmHandler handler) {
    int enabled = func_8008B060();
    alarm->period = 0;
    InsertAlarm(alarm, func_8008E868() + tick, handler);
    func_8008B088(enabled);
}

void OSCancelAlarm(OSAlarm *alarm) {
    OSAlarm *next;
    int enabled = func_8008B060();
    if (alarm->handler == 0) {
        func_8008B088(enabled);
        return;
    }
    next = alarm->next;
    if (next == 0) {
        AlarmQueue.tail = alarm->prev;
    } else {
        next->prev = alarm->prev;
    }
    if (alarm->prev) {
        alarm->prev->next = next;
    } else {
        AlarmQueue.head = next;
        if (next) SetTimer(next);
    }
    alarm->handler = 0;
    func_8008B088(enabled);
}

void DecrementerExceptionCallback(uint8_t, OSContext *context) {
    OSAlarm *alarm;
    OSAlarm *next;
    OSAlarmHandler handler;
    OSTime time;
    uint8_t tmp[0x2C8];                          // OSContext exceptionContext
    OSContext *exceptionContext = (OSContext *)tmp;

    time = func_8008E868();
    alarm = AlarmQueue.head;
    if (alarm == 0) {
        func_8008A480(context);
    }
    if (time < alarm->fire) {
        SetTimer(alarm);
        func_8008A480(context);
    }
    next = alarm->next;
    AlarmQueue.head = next;
    if (next == 0) AlarmQueue.tail = 0;
    else next->prev = 0;
    handler = alarm->handler;
    alarm->handler = 0;
    if (0 < alarm->period) InsertAlarm(alarm, 0, handler);
    if (AlarmQueue.head) SetTimer(AlarmQueue.head);
    func_8008D004();
    func_8008A560(exceptionContext);
    func_8008A398(exceptionContext);
    handler(alarm, context);
    func_8008A560(exceptionContext);
    func_8008A398(context);
    func_8008D044();
    func_8008D510();
    func_8008A480(context);
}
}
