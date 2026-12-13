typedef unsigned int u32;

extern "C" __attribute__((section(".text.__cvt_fp2unsigned")))
u32 __cvt_fp2unsigned(double value) {
    const double unsigned_midpoint = 2147483648.0;
    if (value < unsigned_midpoint)
        return (u32)value;
    return ((u32)(value - unsigned_midpoint)) | 0x80000000u;
}
