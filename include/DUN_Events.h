#pragma once
#include "types.h"

typedef void (*eventHandlerCallback_t)(u32, u32, u32);

struct EventHandler {
    int type;
    eventHandlerCallback_t handler;
};

struct DelayedEvent {
    u32 frame;
    u32 event;
    u32 argument1;
    u32 argument2;
};

class CEventManager {
public:
    CEventManager();

    void ResetClockAndQueues();
    void ResetAll();
    void ResetEventHandlers();
    void ClearDelayedQueue();
    void AttachEventHandler(u32 type, eventHandlerCallback_t handler);
    void PostEvent(u32 param_1, u32 param_2, u32 param_3);
    void AddDelayedEventToQueue(u32 param_1, u32 param_2, u32 param_3, u32 param_4);
    void PostEventFrameDelayed(u32 param_1, u32 param_2, u32 param_3, u32 param_4);
    void InformNewGameFrame();

private:
    u32 mCounter;
    u32 mHandlerSlots[20];
    EventHandler mHandlers[20];
    u32 mDelayedFree[10];
    DelayedEvent mDelayedEvents[10];
};

typedef char EventHandlerSizeCheck[(sizeof(EventHandler) == 8) ? 1 : -1];
typedef char DelayedEventSizeCheck[(sizeof(DelayedEvent) == 16) ? 1 : -1];
// Verified allocation: li r3, 0x1bc at 0x8002946c, followed by constructor call.
typedef char EventManagerSizeCheck[(sizeof(CEventManager) == 0x1bc) ? 1 : -1];
