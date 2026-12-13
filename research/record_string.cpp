typedef signed char s8;

// 0x800A0F1C: compare a record's fixed 32-byte name field with a terminated name.
extern "C" int func_800A0F1C(const void *record, const char *name) {
    const s8 *field = (const s8 *)record + 8;
    const s8 *candidate = (const s8 *)name;
    for (int i = 0; i < 32; ++i) {
        s8 left = field[i];
        s8 right = candidate[i];
        if (left != right)
            return 0;
        if (right == 0)
            return 1;
    }
    return candidate[32] == 0;
}
