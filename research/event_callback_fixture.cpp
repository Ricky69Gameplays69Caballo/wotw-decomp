// Harness-only callbacks. Both machines execute the same compiled code.
// The selected target is an original or candidate event-manager function.
#include "event_layout.h"

struct CallbackOperation {
    u32 mode;
    u32 slot;
    u32 event;
    u32 argument1;
    u32 argument2;
    u32 value;
    u32 target;
    u32 remaining;
};
STATIC_ASSERT(sizeof(CallbackOperation) == 32, callback_operation_size);

#ifdef WOTW_NATIVE_CORE
extern "C" u8 native_event_memory[4096];
extern "C" u8 native_callback_config[256];
extern "C" void native_record_callback(u32, u32, u32, u32);
#endif

static void RunCallback(u32 index) {
#ifdef WOTW_NATIVE_CORE
    ResearchEventManager* manager = (ResearchEventManager*)(native_event_memory + 0x100);
    CallbackOperation* operation = &((CallbackOperation*)native_callback_config)[index];
#else
    ResearchEventManager* manager = (ResearchEventManager*)0x81200100;
    CallbackOperation* operation = &((CallbackOperation*)0x81201000)[index];
#endif
    if (operation->remaining == 0) {
        return;
    }
    --operation->remaining;
    switch (operation->mode) {
    case 1: // remove a handler during dispatch
        manager->handlerUsed[operation->slot] = 0;
        break;
    case 2: // change a later handler's mask
        manager->handlers[operation->slot].mask = operation->value;
        break;
    case 3: // adjust the frame during delayed dispatch
        manager->frame = operation->value;
        break;
    case 4: { // recursively post an event through the implementation under test
        typedef void (*PostFunction)(ResearchEventManager*, u32, u32, u32);
        ((PostFunction)operation->target)(manager, operation->event,
                                        operation->argument1, operation->argument2);
        break;
    }
    case 5: { // queue an event during callback dispatch
        typedef void (*QueueFunction)(ResearchEventManager*, u32, u32, u32, u32);
        ((QueueFunction)operation->target)(manager, operation->event,
                                         operation->argument1, operation->argument2,
                                         operation->value);
        break;
    }
    case 6: { // reset during callback dispatch
        typedef void (*ResetFunction)(ResearchEventManager*);
        ((ResetFunction)operation->target)(manager);
        break;
    }
    case 7: { // register another handler during dispatch
        typedef void (*AttachFunction)(ResearchEventManager*, u32, ResearchEventCallback);
        ((AttachFunction)operation->target)(manager, operation->value,
                                           (ResearchEventCallback)operation->argument1);
        break;
    }
    }
}

#ifdef WOTW_NATIVE_CORE
#define FIXTURE_RECORD(N, E, A, B) native_record_callback(N, E, A, B)
#else
#define FIXTURE_RECORD(N, E, A, B) ((void)0)
#endif
#define FIXTURE_CALLBACK(N) \
    extern "C" __attribute__((noinline)) void fixture_callback##N(u32 e, u32 a, u32 b) { \
        FIXTURE_RECORD(N, e, a, b); RunCallback(N); }

FIXTURE_CALLBACK(0)
FIXTURE_CALLBACK(1)
FIXTURE_CALLBACK(2)
FIXTURE_CALLBACK(3)
FIXTURE_CALLBACK(4)
FIXTURE_CALLBACK(5)
FIXTURE_CALLBACK(6)
FIXTURE_CALLBACK(7)
