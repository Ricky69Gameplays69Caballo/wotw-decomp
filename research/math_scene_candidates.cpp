#include <stdint.h>

extern "C" uint32_t func_8009E36C(void);
extern "C" void func_800A087C(void *, uint32_t, uint32_t);

// 0x800A0ED4: forward the generated display state and caller parameters to
// the scene/display update routine.
extern "C" void func_800A0ED4(void *display, uint32_t update_flags) {
    uint32_t generated_state = func_8009E36C();
    func_800A087C(display, generated_state, update_flags);
}
