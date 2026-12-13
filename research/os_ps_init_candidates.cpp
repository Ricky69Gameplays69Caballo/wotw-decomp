typedef unsigned int u32;

extern "C" u32 PPCMfhid2(void);
extern "C" void PPCMthid2(u32 value);
extern "C" void ICFlashInvalidate(void);

extern "C" __attribute__((section(".text.__OSPSInit")))
void __OSPSInit(void) {
    PPCMthid2(PPCMfhid2() | 0xA0000000u);
    ICFlashInvalidate();
    __asm__ volatile ("sync" ::: "memory");
    __asm__ volatile (
        "li 3, 0\n\t"
        "mtspr 0x390, 3\n\t"
        "mtspr 0x391, 3\n\t"
        "mtspr 0x392, 3\n\t"
        "mtspr 0x393, 3\n\t"
        "mtspr 0x394, 3\n\t"
        "mtspr 0x395, 3\n\t"
        "mtspr 0x396, 3\n\t"
        "mtspr 0x397, 3\n\t"
        ::: "r3", "memory");
}

extern "C" __attribute__((section(".text.ps_init_probe")))
void ps_init_probe(volatile u32 *out) {
    __asm__ volatile (
        "mfspr 4, 920\n\tstw 4, 0(3)\n\t"
        "mfspr 4, 912\n\tstw 4, 4(3)\n\t"
        "mfspr 4, 913\n\tstw 4, 8(3)\n\t"
        "mfspr 4, 914\n\tstw 4, 12(3)\n\t"
        "mfspr 4, 915\n\tstw 4, 16(3)\n\t"
        "mfspr 4, 916\n\tstw 4, 20(3)\n\t"
        "mfspr 4, 917\n\tstw 4, 24(3)\n\t"
        "mfspr 4, 918\n\tstw 4, 28(3)\n\t"
        "mfspr 4, 919\n\tstw 4, 32(3)\n\t");
}

extern "C" __attribute__((section(".text.ps_init_seed")))
void ps_init_seed(u32 value) {
    __asm__ volatile ("mtspr 920, 3" ::: "memory");
}
