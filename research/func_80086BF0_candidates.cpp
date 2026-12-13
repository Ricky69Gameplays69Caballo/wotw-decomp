typedef unsigned int u32;
typedef unsigned long long u64;

extern "C" __attribute__((section(".text.func_80086BF0")))
u64 func_80086BF0(u32 high, u32 low, u32 shift) {
    if (shift == 0) {
        return ((u64)high << 32) | low;
    }
    if (shift < 32) {
        return ((u64)((high << shift) | (low >> (32 - shift))) << 32)
             | (u32)(low << shift);
    }
    if (shift == 32) {
        return (u64)low << 32;
    }
    if (shift < 64) {
        return (u64)(low << (shift - 32)) << 32;
    }
    return 0;
}

extern "C" __attribute__((section(".text.func_80086C30")))
u64 func_80086C30(u32 high, u32 low, u32 shift) {
    const int signedHigh = (int)high;
    if (shift == 0) {
        return ((u64)high << 32) | low;
    }
    if (shift < 32) {
        return ((u64)(u32)(signedHigh >> shift) << 32)
             | ((u32)(low >> shift) | (u32)(high << (32 - shift)));
    }
    if (shift == 32) {
        return ((u64)(signedHigh < 0 ? 0xFFFFFFFFu : 0u) << 32) | high;
    }
    if (shift < 64) {
        return ((u64)(signedHigh < 0 ? 0xFFFFFFFFu : 0u) << 32)
             | (u32)(signedHigh >> (shift - 32));
    }
    return signedHigh < 0 ? ~(u64)0 : 0;
}
