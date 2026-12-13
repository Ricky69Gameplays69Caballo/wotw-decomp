typedef unsigned int u32;
extern "C" int func_80090524(int channel, int device, u32 *device_id);
extern "C" int func_800908D4(int channel, int device, u32 *device_id);

extern "C" __attribute__((section(".text.func_80090A60")))
void func_80090A60(int channel, int device) {
    u32 device_id = 0;
    if (func_80090524(channel, device, &device_id) == 0)
        return;

    switch (device_id) {
    case 0x01020000u: case 0x00000004u:
    case 0x80000010u: case 0x80000008u: case 0x80000004u: case 0xFFFFFFFFu:
    case 0x80000020u: case 0x00000020u: case 0x00000010u: case 0x00000008u:
    case 0x01010000u: case 0x02020000u: case 0x03010000u:
    case 0x04020100u: case 0x04020300u: case 0x04020200u: case 0x04040404u:
    case 0x04130000u: case 0x04120000u: case 0x04060000u: case 0x04220000u:
        return;
    default:
        break;
    }

    if (func_800908D4(channel, device, &device_id) != 0) {
        *(volatile u32 *)0x80259A70u = (u32)channel;
        *(volatile u32 *)0x80259A74u = (u32)device;
        *(volatile u32 *)0x80259A78u = 0xA5FF005Au;
        *(volatile u32 *)0x80259A7Cu = 0xA5FF005Au;
    }
}
