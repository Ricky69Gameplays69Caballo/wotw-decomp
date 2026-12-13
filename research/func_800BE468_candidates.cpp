#include "types.h"

extern "C" {
s32 func_800BF4F8(s32 query);

// Report whether the lookup returned a live record, preserving the -1
// sentinel's truthy behavior from the underlying accessor.
s32 func_800BE468(s32 query) {
    return func_800BF4F8(query) != 0;
}
}
