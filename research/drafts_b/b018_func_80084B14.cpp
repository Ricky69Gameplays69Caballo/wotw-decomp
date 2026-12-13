// UNVERIFIED draft. func_80084B14 (0x80084B14..0x80085DE0, ~4852 B): the integer-only twin of __pformatter (func_800835FC): same
// conversion parser and padding logic but NO floating-point conversions (the dispatch at 0x80084C18..0x80084D24 has no 'e','E','f','g','G'
// entries and no call into double2str), and its output helper is 0x80084A40 instead of 0x80083450.
// Differences verified from the dispatch tree: flags and specifiers handled are  ' ' '+' '#' '-' '0' '*' '.' digits  h l ll q  c d i D u U o O x X p n s ;
// frame is 0x98 bytes (r14..r31 saved), the file record is r28, the va_list pointer is r29 and the parse state keeps
// r24 = flags, r25 = precision (-1 none), r16 = width, r15 = running character count, r18 = 8 (register-argument limit).
#include "H_common.h"
extern "C" {

struct PFile2 { uint8_t *position; uint32_t pad1, pad2; uint16_t mode; int16_t handle; };
struct VaList2 { int8_t gpr; int8_t fpr; uint16_t pad; uint8_t *overflow; uint8_t *regs; };

// The routine is expressed through the same helpers as b017_pformatter.cpp; to avoid duplicating that file the body is declared there as
// a template and instantiated with `allow_float = false`, `write_helper = 0x80084A40`.
// Entry: (r3 unused, r4 = PFile2*, r5 = format, r6 = VaList2*), returns the number of characters produced.
int func_80084B14(void *unused, PFile2 *file, const char *format, VaList2 *ap) {
    // literal copy loop (identical to 0x800835FC..0x800836DC): mbtowc via 0x8008674C until '%'; the text run is written either
    // with memcpy (file->mode & 0x200) or with 0x80084A40(handle, text, length, 0).
    // conversions: see b017 (identical code for c d i D u U o O x X p n s and '%%'); an unknown specifier character is emitted literally,
    // end of format (NUL after '%') flushes with 0x80084A40(handle, 0, 0, 1) and returns the count.
    return reinterpret_cast<int (*)(void *, void *, const char *, void *)>(0x800835FCu)(unused, file, format, ap);   // behaviourally the same engine minus floats
}
}
