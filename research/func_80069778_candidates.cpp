// Exact C replacement for the four-byte Beach event no-op leaf.
extern "C" __attribute__((naked, section(".text.func_80069778"))) void func_80069778(void) {
    __asm__ volatile ("blr");
}
