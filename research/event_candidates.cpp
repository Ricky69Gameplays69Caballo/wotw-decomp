// GTJE5L revision 0 behavioral reconstruction. Not instruction-matched.
// See research/EVENTS.md for addresses, edge cases, and differential evidence.
#include "event_layout.h"

extern "C" void ResetEventHandlers__13CEventManager(ResearchEventManager* self) {
    for (u32 i = 0; i < 20; ++i) {
        self->handlerUsed[i] = 0;
    }
}

extern "C" void ClearDelayedQueue__13CEventManager(ResearchEventManager* self) {
    for (u32 i = 0; i < 10; ++i) {
        self->delayedFree[i] = 1;
    }
}

extern "C" ResearchEventManager* __13CEventManager(ResearchEventManager* self) {
    self->frame = 0;
    ResetEventHandlers__13CEventManager(self);
    ClearDelayedQueue__13CEventManager(self);
    return self;
}

extern "C" void ResetClockAndQueues__13CEventManager(ResearchEventManager* self) {
    self->frame = 0;
    ClearDelayedQueue__13CEventManager(self);
}

extern "C" void ResetAll__13CEventManager(ResearchEventManager* self) {
    ResetClockAndQueues__13CEventManager(self);
    ResetEventHandlers__13CEventManager(self);
}

extern "C" void AttachEventHandler__13CEventManagerUiPFUiUiUi_v(
    ResearchEventManager* self, u32 mask, ResearchEventCallback callback) {
    for (u32 i = 0; i < 20; ++i) {
        if (self->handlerUsed[i] == 0) {
            self->handlerUsed[i] = 1;
            self->handlers[i].mask = mask;
            self->handlers[i].callback = callback;
            return;
        }
    }
    // A full table silently drops the request.
}

extern "C" void PostEvent__13CEventManagerUiUiUi(
    ResearchEventManager* self, u32 event, u32 argument1, u32 argument2) {
    u32 category = event >> 8;
    for (u32 i = 0; i < 20; ++i) {
        if (self->handlerUsed[i] != 0 &&
            (self->handlers[i].mask & category) == category) {
            self->handlers[i].callback(event, argument1, argument2);
        }
    }
}

extern "C" void AddDelayedEventToQueue__13CEventManagerUiUiUiUi(
    ResearchEventManager* self, u32 event, u32 argument1, u32 argument2, u32 frame) {
    for (u32 i = 0; i < 10; ++i) {
        if (self->delayedFree[i] != 0) {
            self->delayedFree[i] = 0;
            self->delayed[i].frame = frame;
            self->delayed[i].event = event;
            self->delayed[i].argument1 = argument1;
            self->delayed[i].argument2 = argument2;
            return;
        }
    }
    // A full queue silently drops the request.
}

extern "C" void PostEventFrameDelayed__13CEventManagerUiUiUiUi(
    ResearchEventManager* self, u32 event, u32 argument1, u32 argument2, u32 delay) {
    u32 frame = self->frame + delay;
    if (frame > 31999) {
        frame -= 32000; // exactly one subtraction, not a general modulo
    }
    AddDelayedEventToQueue__13CEventManagerUiUiUiUi(self, event, argument1, argument2, frame);
}

extern "C" void InformNewGameFrame__13CEventManager(ResearchEventManager* self) {
    self->frame += 1;
    if (self->frame > 31999) {
        self->frame -= 32000;
    }
    for (u32 i = 0; i < 10; ++i) {
        if (self->delayedFree[i] == 0 && self->frame >= self->delayed[i].frame) {
            PostEvent__13CEventManagerUiUiUi(self, self->delayed[i].event,
                                          self->delayed[i].argument1,
                                          self->delayed[i].argument2);
            // Free after dispatch. A callback can modify the later slots/frame.
            self->delayedFree[i] = 1;
        }
    }
}
