typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void func_80082EA0(u8 *text);

extern "C" char *func_80082EEC(u32 value, char *output, u32 base) {
    u32 signBit = (value >> 31) & 1;
    bool negative = signBit != 0;
    if (negative && base == 10) {
        value = 0 - value;
    }

    const volatile char *digits = (const volatile char *)0x80183D08;
    u32 position = 0;
    do {
        u32 quotient = value / base;
        u32 remainder = value - quotient * base;
        output[position++] = digits[remainder];
        value = quotient;
    } while (value != 0);

    if (negative) {
        output[position++] = '-';
    }
    output[position] = 0;
    func_80082EA0((u8 *)output);
    return output;
}
