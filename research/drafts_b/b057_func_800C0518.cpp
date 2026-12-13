// UNVERIFIED draft. func_800C0518 (0x800C0518, first 0x88 bytes of the listed 1752-byte span): audio-engine initialisation sequence.
#include "H_common.h"
extern "C" {

void func_800C0518(void) {
    reinterpret_cast<void (*)(void *, int)>(0x8009B824u)(reinterpret_cast<void *>(0x802613A0u - 0x7628u), 2);   // OSInitMessageQueue-style: init the engine's 2-slot queue object in sdata
    reinterpret_cast<void (*)(void)>(0x8009B524u)();                      // AXInit
    reinterpret_cast<void (*)(int)>(0x8009AE84u)(0);                      // AXSetMode(0)
    reinterpret_cast<void (*)(void)>(0x800CA01Cu)();                      // sound-bank manager init
    reinterpret_cast<void (*)(void)>(0x800CDB90u)();                      // voice pool init
    reinterpret_cast<void (*)(void)>(0x800CFD24u)();                      // mixer init
    reinterpret_cast<void (*)(int)>(0x800CDC5Cu)(S32(0x802613A0u - 0x7C80u) != 0 ? 1 : 0);   // output mode: 0 = mono, 1 = stereo/surround according to the user's sound setting
    reinterpret_cast<void (*)(int)>(0x8009AC54u)(0);                      // AXSetCompressor(0)
    reinterpret_cast<void (*)(float)>(0x800D0764u)(*reinterpret_cast<volatile float *>(0x80090000u - 0x71C0u));    // master volume default
    reinterpret_cast<void (*)(float)>(0x800D076Cu)(*reinterpret_cast<volatile float *>(0x802613A0u - 0x7C60u));    // music volume from the saved setting
    reinterpret_cast<void (*)(const char *)>(0x800CB93Cu)(reinterpret_cast<const char *>(0x800C0000u - 0x0u + 0x0u) /* placeholder: 0x800C... + 0x5A0 string base */);   // log banner (string at 0x8009F5A0)
}
}
