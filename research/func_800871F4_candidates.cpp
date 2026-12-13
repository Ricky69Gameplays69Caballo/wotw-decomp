typedef unsigned int u32;
typedef unsigned long long u64;

extern "C" u64 func_800871F4(u32 high, u32 low, u32 shift) {
    if (shift == 0) {
        return ((u64)high << 32) | low;
    }
    if (shift < 32) {
        u32 resultHigh = high >> shift;
        u32 resultLow = (low >> shift) | (high << (32 - shift));
        return ((u64)resultHigh << 32) | resultLow;
    }
    if (shift == 32) {
        return high;
    }
    if (shift < 64) {
        return high >> (shift - 32);
    }
    return 0;
}
