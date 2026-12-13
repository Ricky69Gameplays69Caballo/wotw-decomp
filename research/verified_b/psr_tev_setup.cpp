// PSR GX setup helpers. 0x800B5FF4 configures a two-stage TEV pass: two stages, the channel / texture orders, the
// TEV registers 1 and 2 set to yellow (FF FF 00 00) and its complement (00 00 FF FF), stage 0 passing the texture
// colour, stage 1 combining with register colours, and their swap / clamp modes. 0x800B6178 is an empty variadic
// debug print.
#include <stdint.h>
#include <stdarg.h>

extern "C" {
void func_800A8A48(int n);                                      // GXSetNumTevStages
void func_800A875C(int stage, int a, int b, int c, int d);
void func_800A8714(int stage, int a, int b);
void func_800A856C(int id, const uint8_t *colour);              // GXSetTevColor
void func_800A8414(int stage, int a, int b, int c, int d);      // GXSetTevColorIn
void func_800A8458(int stage, int a, int b, int c, int d);      // GXSetTevAlphaIn
void func_800A849C(int stage, int op, int bias, int scale, int clamp, int reg);   // GXSetTevColorOp
void func_800A8504(int stage, int op, int bias, int scale, int clamp, int reg);   // GXSetTevAlphaOp
void func_800A88AC(int stage, int a, int b, int c);             // GXSetTevOrder

void func_800B5FF4(void) {
    union { uint32_t w; uint8_t b[4]; } yellow, blue, arg;
    yellow.w = 0xFF000000u;
    blue.w = 0;
    yellow.b[1] = 0xFF;
    blue.b[3] = 0xFF;
    blue.b[2] = 0xFF;
    func_800A8A48(2);
    func_800A875C(1, 0, 3, 3, 3);
    func_800A875C(2, 2, 2, 2, 3);
    func_800A8714(0, 0, 1);
    func_800A8714(1, 0, 2);
    *(volatile uint32_t *)&arg.w = yellow.w;
    func_800A856C(1, arg.b);
    *(volatile uint32_t *)&arg.w = blue.w;
    func_800A856C(2, arg.b);
    func_800A8414(0, 0xF, 8, 2, 0xF);
    func_800A849C(0, 0, 0, 0, 0, 0);
    func_800A88AC(0, 0, 0, 0xFF);
    func_800A8414(1, 0xF, 8, 4, 0);
    func_800A8458(1, 7, 6, 4, 7);
    func_800A849C(1, 0, 0, 0, 1, 0);
    func_800A8504(1, 0, 0, 0, 1, 0);
    func_800A88AC(1, 0, 1, 0xFF);
}

void func_800B6178(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    va_end(ap);
}
}
