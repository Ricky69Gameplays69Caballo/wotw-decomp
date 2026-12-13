typedef unsigned int u32;
extern "C" int func_8008F98C(int, int);
extern "C" int func_80090314(int, int, void *);
extern "C" int EXISelect(int, u32, u32);
extern "C" int func_8008EFEC(int, void *, int, int, int);
extern "C" int func_8008F3D4(int);
extern "C" int EXIDeselect(int);
extern "C" int EXIUnlock(int);
extern "C" int func_8008FA98(int);

extern "C" __attribute__((section(".text.func_800908D4")))
int func_800908D4(int channel, u32 device_id, u32 *out) {
    int failed = 0;
    if (channel != 2 && device_id == 0 && func_8008F98C(channel, 0) == 0)
        return 0;
    if (func_80090314(channel, (int)device_id, (void *)0) != 0) {
        if (EXISelect(channel, device_id, 0) == 0) {
            failed = 1;
            EXIUnlock(channel);
        } else {
            u32 command = 0x20011300u;
            if (func_8008EFEC(channel, &command, 4, 1, 0) == 0) failed = 1;
            if (func_8008F3D4(channel) == 0) failed = 1;
            if (func_8008EFEC(channel, out, 4, 0, 0) == 0) failed = 1;
            if (func_8008F3D4(channel) == 0) failed = 1;
            if (EXIDeselect(channel) == 0) failed = 1;
            EXIUnlock(channel);
        }
    } else {
        failed = 1;
    }
    if (channel != 2 && device_id == 0)
        func_8008FA98(channel);
    if (failed)
        return 0;
    return out[0] != 0xFFFFFFFFu;
}
