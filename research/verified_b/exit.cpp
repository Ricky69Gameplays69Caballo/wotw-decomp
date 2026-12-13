// MSL exit(): runs the registered atexit handlers (newest first, block by block), then the optional terminate hook and __exit_process.
#include <stdint.h>
extern "C" {

struct AtExitBlock { AtExitBlock *next; int32_t count; void (*handlers[1])(void); };   // handlers[count]
struct MslGlobals { uint8_t pad[0x3C]; void (*terminate_hook)(void); uint8_t pad2[0x148 - 0x40]; AtExitBlock *atexit_chain; };

void func_800871EC(int status);                                  // __exit_process / __kill_critical_regions tail

void exit(int status) {
    MslGlobals *g = *reinterpret_cast<MslGlobals **>(0x802613A0u - 0x7ED4u);
    for (AtExitBlock *b = g->atexit_chain; b != 0; b = b->next)
        for (int32_t i = b->count - 1; i >= 0; --i)
            b->handlers[i]();
    if (g->terminate_hook != 0) g->terminate_hook();
    func_800871EC(status);
    for (;;) {}                                                  // __exit_process does not return
}
}
