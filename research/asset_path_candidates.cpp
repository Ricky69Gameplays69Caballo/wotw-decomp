// Behavioral reconstruction of func_8000C1DC (0x8000c1dc..0x8000c314).
// Valid inputs are NUL-terminated ASCII game paths containing a period;
// callers supply a separate output buffer with enough room for the input.
// The original searches for the FIRST period, even if it is in a directory.

static bool equals(const char* a, const char* b) {
    while (*a && *a == *b) { ++a; ++b; }
    return *a == *b;
}

extern "C" void func_8000C1DC(const char* input, char* output) {
    unsigned length = 0;
    do { output[length] = input[length]; } while (input[length++]);
    for (unsigned i = 0; i + 1 < length; ++i) {
        if (output[i] >= 'a' && output[i] <= 'z') { output[i] -= 32; }
    }
    char* extension = output;
    while (*extension && *extension != '.') { ++extension; }
    ++extension; // The original assumes a period exists.
    const char* from[] = {"PS2", "PSD", "PSH", "PSK", "BAD"};
    const char* to[] = {"GMF", "GCD", "GCH", "GCK", "GAD"};
    for (unsigned i = 0; i < 5; ++i) {
        if (equals(extension, from[i])) {
            for (unsigned j = 0; j < 4; ++j) { extension[j] = to[i][j]; }
            break;
        }
    }
    for (unsigned i = 0; i + 1 < length; ++i) {
        if (output[i] == '\\') { output[i] = '/'; }
    }
}
