// UNVERIFIED draft. Dolphin OS alarm queue:
//   InsertAlarm (0x80089028), OSSetAlarm (0x80089278), OSCancelAlarm (0x800892E0),
//   DecrementerExceptionCallback (0x800893FC), DecrementerExceptionHandler (0x8008962C), OS cancel-all-by-owner helper (0x8008967C).
#include "H_common.h"
extern "C" {

typedef int64_t OSTime;
struct OSAlarm {                                    // 0x28+ bytes, offsets taken from the code
    void   (*handler)(OSAlarm *, void *);           // +0x00  (NULL = not queued)
    uint32_t tag;                                   // +0x04
    OSTime   fire;                                  // +0x08/+0x0C absolute fire time
    OSAlarm *prev;                                  // +0x10
    OSAlarm *next;                                  // +0x14
    OSTime   period;                                // +0x18/+0x1C (0 = one shot)
    OSTime   start;                                 // +0x20/+0x24 reference time of a periodic alarm
};
struct OSAlarmQueue { OSAlarm *head; OSAlarm *tail; };   // at r13-0x79C0 (head) and r13-0x79BC (tail)

static OSAlarmQueue &queue() { return *reinterpret_cast<OSAlarmQueue *>(0x802613A0u - 0x79C0u); }
static OSTime OSGetTime() { return reinterpret_cast<OSTime (*)(void)>(0x8008E868u)(); }
static void SetDecrementer(int32_t ticks) { reinterpret_cast<void (*)(int32_t)>(0x800883F0u)(ticks); }

// program the decrementer for the earliest alarm: due -> 0, farther than 0x7FFFFFFF ticks -> 0x7FFFFFFF, else the difference
static void arm_for(OSAlarm *head) {
    const OSTime delta = head->fire - OSGetTime();
    if (delta < 0)                  SetDecrementer(0);
    else if (delta < 0x80000000LL)  SetDecrementer(static_cast<int32_t>(delta));
    else                            SetDecrementer(0x7FFFFFFF);
}

// ---- InsertAlarm(alarm = r3, fire time = r5:r6, handler = r7)
// A periodic alarm (period > 0) whose requested fire time is in the past is moved to the next period boundary after now:
//     fire = start + period * ((now - start) / period + 1)         ((now-start)/period via __div2i at 0x8007FF50)
void InsertAlarm(OSAlarm *alarm, OSTime fire, void (*handler)(OSAlarm *, void *)) {
    if (alarm->period > 0) {
        const OSTime now = OSGetTime();
        if (fire < now) {
            const OSTime periods = reinterpret_cast<OSTime (*)(OSTime, OSTime)>(0x8007FF50u)(now - alarm->start, alarm->period);
            fire = alarm->start + alarm->period * (periods + 1);
        }
    }
    alarm->handler = handler;
    alarm->fire = fire;
    for (OSAlarm *it = queue().head; it != nullptr; it = it->next) {
        if (it->fire > fire) {                          // insert before the first alarm that fires later
            alarm->next = it;  alarm->prev = it->prev;  it->prev = alarm;
            if (alarm->prev != nullptr) alarm->prev->next = alarm;
            else { queue().head = alarm; arm_for(alarm); }
            return;
        }
    }
    alarm->next = nullptr;                              // latest alarm: append at the tail
    OSAlarm *tail = queue().tail;
    alarm->prev = tail;
    queue().tail = alarm;
    if (tail != nullptr) tail->next = alarm;
    else { queue().head = alarm; arm_for(alarm); }
}

// ---- OSSetAlarm(alarm = r3, delay = r5:r6, handler = r7)
void OSSetAlarm(OSAlarm *alarm, OSTime delay, void (*handler)(OSAlarm *, void *)) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();            // OSDisableInterrupts
    alarm->period = 0;
    alarm->start = 0;
    InsertAlarm(alarm, OSGetTime() + delay, handler);
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);                         // OSRestoreInterrupts
}

// ---- OSCancelAlarm(alarm)
void OSCancelAlarm(OSAlarm *alarm) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();
    if (alarm->handler != nullptr) {
        OSAlarm *next = alarm->next;
        if (next == nullptr) queue().tail = alarm->prev; else next->prev = alarm->prev;
        if (alarm->prev != nullptr) alarm->prev->next = next;
        else { queue().head = next; if (next != nullptr) arm_for(next); }          // new earliest alarm: re-arm
        alarm->handler = nullptr;
    }
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);
}

// ---- DecrementerExceptionCallback(exception = r3, context = r4)
// Runs from the decrementer interrupt: pops the earliest alarm, re-inserts it if periodic, re-arms the timer for the new head,
// then calls the alarm handler with a fresh scheduler-safe OSContext on the stack (0x2F0-byte frame).
void DecrementerExceptionCallback(uint32_t exception, OSContext *context) {
    (void)exception;
    OSAlarm *alarm = queue().head;
    const OSTime now = OSGetTime();
    if (alarm == nullptr) { reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context); return; }   // OSLoadContext: nothing to do
    if (now < alarm->fire) {                            // early: just re-arm and resume
        arm_for(alarm);
        reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);
        return;
    }
    // unlink the head
    queue().head = alarm->next;
    if (alarm->next == nullptr) queue().tail = nullptr; else alarm->next->prev = nullptr;
    void (*handler)(OSAlarm *, void *) = alarm->handler;
    alarm->handler = nullptr;
    if (alarm->period > 0) InsertAlarm(alarm, 0, handler);   // periodic: InsertAlarm computes the next boundary (fire time 0 < now)
    if (queue().head != nullptr) arm_for(queue().head);       // else: leave the timer
    reinterpret_cast<void (*)(void)>(0x8008D004u)();          // OSDisableScheduler
    OSContext local;
    reinterpret_cast<void (*)(OSContext *)>(0x8008A560u)(&local);       // OSClearContext
    reinterpret_cast<void (*)(OSContext *)>(0x8008A398u)(&local);       // OSSetCurrentContext
    handler(alarm, context);                                            // user callback
    reinterpret_cast<void (*)(OSContext *)>(0x8008A560u)(&local);
    reinterpret_cast<void (*)(OSContext *)>(0x8008A398u)(context);      // restore the interrupted context
    reinterpret_cast<void (*)(void)>(0x8008D044u)();                    // OSEnableScheduler
    reinterpret_cast<void (*)(void)>(0x8008D510u)();                    // __OSReschedule
    reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);      // OSLoadContext (does not return)
}

// ---- DecrementerExceptionHandler (0x8008962C): the low-level entry: stores r0,r1,r2,r6..r31 and GQR1..GQR7 into the interrupted context
// (r4) and continues at DecrementerExceptionCallback with a private stack frame (stwu r1,-8(r1); b 0x800893FC).
void DecrementerExceptionHandler(uint32_t exception, OSContext *context);   // assembly trampoline

// ---- 0x8008967C : cancel every queued alarm that the predicate 0x80095B28 reports as belonging to the caller; returns 1
int func_8008967C(int enable) {
    if (enable != 0) {
        OSAlarm *it = queue().head;
        OSAlarm *next = it ? it->next : nullptr;
        while (it != nullptr) {
            if (reinterpret_cast<int (*)(OSAlarm *)>(0x80095B28u)(it) == 0) OSCancelAlarm(it);
            it = next;
            next = it ? it->next : nullptr;
        }
    }
    return 1;
}
}
