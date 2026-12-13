// Front-end memory-card check flow (0x8001FACC): refresh the card state, then for each of the four slots probe,
// read and validate until one reports state 4 (a usable save); otherwise finish the scan and pick the message.
#include <stdint.h>

extern "C" {
void func_8001FD74(void *self);
void func_8001FE7C(void *self, int slot);
void func_80020130(void *self, int slot);
int func_80020978(void *self, int slot);
void func_8001FB50(void *self);
void func_8001FC18(void *self);

int func_8001FACC(void *self) {
    func_8001FD74(self);
    for (int slot = 0; slot <= 3; slot++) {
        func_8001FE7C(self, slot);
        func_80020130(self, slot);
        if (func_80020978(self, slot) == 4)
            return 4;
    }
    func_8001FB50(self);
    func_8001FC18(self);
    return 0xB;
}
}
