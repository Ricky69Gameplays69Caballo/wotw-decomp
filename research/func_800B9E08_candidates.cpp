typedef unsigned int u32;

extern "C" void OSReport(const char *, u32, u32);

extern "C" void func_800B9E08(u32 messageIndex) {
    const volatile u32 *messageArguments = (const volatile u32 *)0x801888F4;
    const volatile u32 *messageCodes = (const volatile u32 *)0x80188884;
    OSReport((const char *)0x800F8444,
             messageArguments[messageIndex], messageCodes[messageIndex]);
}
