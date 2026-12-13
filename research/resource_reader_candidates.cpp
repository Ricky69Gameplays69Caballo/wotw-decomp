#include "types.h"

extern "C" void func_800AE230(void *bad, void (*read_callback)(void *, int), void *mode);
extern "C" void func_800B2958(void *gds, void (*read_callback)(void *, int), int, int);

// The BAD parser entry uses the shared parser with its optional mode cleared.
extern "C" void PSR_ReadBAD(void *bad, void (*read_callback)(void *, int)) {
    func_800AE230(bad, read_callback, 0);
}

// GDS parsing uses the shared reader with both optional flags disabled.
extern "C" void PSR_ReadGDS(void *gds, void (*read_callback)(void *, int)) {
    func_800B2958(gds, read_callback, 0, 0);
}

// This entry forwards a caller-selected record mode with its optional flag off.
extern "C" void func_800B26C4(void *gds, void (*read_callback)(void *, int), int mode) {
    func_800B2958(gds, read_callback, mode, 0);
}
