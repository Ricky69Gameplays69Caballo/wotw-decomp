#include "types.h"

extern "C" {

void func_800CCDA0(void *stream, u32 value);
void func_800CCDF4(void *stream, u32 value);

// Forward a doubled element index to the corresponding stream-halfword setter
// when the wrapper's stream pointer is present.
void func_800C0D28(const u8 *wrapper, u32 index) {
    void *stream = *(void *const *)(wrapper + 4);
    if (stream != 0) {
        func_800CCDA0(stream, index << 1);
    }
}

void func_800C0D58(const u8 *wrapper, u32 index) {
    void *stream = *(void *const *)(wrapper + 4);
    if (stream != 0) {
        func_800CCDF4(stream, index << 1);
    }
}

}
