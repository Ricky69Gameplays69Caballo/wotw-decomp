// UNVERIFIED draft. Compiler-generated std::string-like constructors with C++ exception frames (the EH bookkeeping is the same as b042's range ctor):
//   func_800AD8E0 = default ctor (0x800AD8E0, 740 B), func_800ADBC4 = ctor from a C string (0x800ADBC4, 748 B).
// String layout: +0 data pointer, +4 end/cursor pointer (points at the terminating NUL), +8..: allocation bookkeeping with the capacity end at +0xC.
#include "H_common.h"
extern "C" {

struct SimpleString { char *data; char *cursor; uint32_t unused; char *capacity_end; };

// allocation helpers: 0x800AD198(size) reserves `size` bytes from the string pool (large blocks come from the heap), 0x800AD25C(string, bytes)
// grows the string's buffer to `bytes`, 0x800ACF24 frees a pool block, 0x800C6FC8 frees a heap block (> 0x80 bytes).

// ---- default constructor: an empty string with an 8 byte buffer
void func_800AD8E0(SimpleString *s) {
    s->data = nullptr; s->cursor = nullptr;                                     // clear both pointers before anything can throw
    char *buffer = reinterpret_cast<char *(*)(int)>(0x800AD198u)(8);            // allocate 8 bytes (may throw: the landing pad frees nothing yet and rethrows)
    s->data = buffer;
    s->capacity_end = buffer + 8;
    s->cursor = buffer;
    *buffer = '\0';
    // EH note: the two nested frames (try regions) restore the exception-context chain (0x80088140 returns the thread's context) on exit; the
    // catch(...) block releases `s->data` (size = capacity_end - data: > 0x80 -> 0x800C6FC8, else 0x800ACF24) and calls the rethrow helper 0x8008820C.
}

// ---- constructor from a NUL terminated string
void func_800ADBC4(SimpleString *s, const char *text) {
    s->data = nullptr; s->cursor = nullptr;
    const int length = reinterpret_cast<int (*)(const char *)>(0x80082B58u)(text);   // strlen
    const char *end = text + length;
    char *buffer = reinterpret_cast<char *(*)(SimpleString *, int)>(0x800AD25Cu)(s, length + 1);   // grow to length + 1
    if (end != text) buffer = reinterpret_cast<char *(*)(char *, const char *, int)>(0x800C9264u)(buffer, text, length) + length;   // memcpy
    s->cursor = buffer;
    *buffer = '\0';
    // EH: same catch(...) landing pad as the range constructor (free the partially built buffer and rethrow)
}
}
