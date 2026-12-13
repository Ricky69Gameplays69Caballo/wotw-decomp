#pragma once
#include "types.h"
#include "DUN_Events.h"

// Layout recovered from accesses in GTJE5L rev 0's event-manager routines.
// These definitions are for isolated research, not the production class yet.
typedef void (*ResearchEventCallback)(u32 event, u32 argument1, u32 argument2);

struct ResearchEventHandler {
    u32 mask;
    ResearchEventCallback callback;
};

struct ResearchDelayedEvent {
    u32 frame;
    u32 event;
    u32 argument1;
    u32 argument2;
};

struct ResearchEventManager {
    u32 frame;                              // 0x000
    u32 handlerUsed[20];                     // 0x004; zero means unused
    ResearchEventHandler handlers[20];       // 0x054
    u32 delayedFree[10];                     // 0x0f4; nonzero means free
    ResearchDelayedEvent delayed[10];        // 0x11c; stride 0x10
};

STATIC_ASSERT(sizeof(ResearchEventCallback) == 4, callback_pointer_size);
STATIC_ASSERT(sizeof(ResearchEventHandler) == 8, research_event_handler_size);
STATIC_ASSERT(sizeof(ResearchDelayedEvent) == 16, research_delayed_event_size);
STATIC_ASSERT(__builtin_offsetof(ResearchEventManager, handlers) == 0x54, handlers_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEventManager, delayedFree) == 0xf4, free_flags_offset);
STATIC_ASSERT(__builtin_offsetof(ResearchEventManager, delayed) == 0x11c, delayed_events_offset);
// Allocation size is also confirmed at 0x8002946c in the original executable.
STATIC_ASSERT(sizeof(ResearchEventManager) == 0x1bc, event_manager_accessed_extent);
STATIC_ASSERT(sizeof(ResearchEventManager) == sizeof(CEventManager), production_event_layout_size);
