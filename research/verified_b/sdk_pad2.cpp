// Dolphin SDK Pad.c, public half (0x80099AD4..0x8009A0A8): PADInit, PADRead, PADControlAllMotors and
// PADControlMotor. PADStatus is 12 bytes {button u16 +0, sticks / triggers / analogs +2..+9, err s8 +0xA}. Globals
// as in sdk_pad1.cpp plus Initialized -0x77C8, __PADSpec -0x779C, __PADFixBits -0x7918, MakeStatus -0x7D9C, the
// version string pointer -0x7DB0, the reset-function record 0x80186E88 and the SRAM wireless-id halfword 0x800030E0.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define ResettingChan SDA(0x7DAC)
#define AnalogMode SDA(0x7DA4)
#define Spec SDA(0x7DA0)
#define EnabledBits SDA(0x77C4)
#define ResettingBits SDA(0x77C0)
#define RecalibrateBits SDA(0x77BC)
#define WaitingBits SDA(0x77B8)
#define CheckingBits SDA(0x77B4)
#define PendingBits SDA(0x77B0)
#define BarrelBits SDA(0x77AC)
#define Initialized SDA(0x77C8)
#define ORIGIN 0x801EF730u
#define PROBE 0x801EF760u
#define CMD_READ_ORIGIN (0x802613A0u - 0x7D98)
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

typedef void (*MakeStatusFn)(int chan, uint32_t status, uint32_t *data);

extern "C" {
int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int level);                    // OSRestoreInterrupts
void func_8008CC34(int chan, uint32_t id);       // OSSetWirelessID
void *func_80082874(uint32_t dst, int c, uint32_t n);   // memset
void func_80088F94(uint32_t version);            // OSRegisterVersion
uint64_t func_8008E848(void);                    // OSGetTime
void func_8008BBBC(uint32_t info);               // OSRegisterResetFunction
int func_80090EC8(int chan);                     // SIIsChanBusy
int func_80091AD8(int chan, uint32_t cmd);       // SISetCommand
void func_80091AEC(void);                        // SITransferCommands
uint32_t func_80091A5C(int chan);                // SIGetStatus
uint32_t func_80091C04(uint32_t mask);           // SIDisablePolling
int func_80091D44(int chan, uint32_t *data);     // SIGetResponse
int func_80091E94(int chan, uint32_t out, uint32_t outBytes, uint32_t in, uint32_t inBytes, uint32_t cb,
                  int64_t delay);                // SITransfer
uint32_t func_80092298(int chan);                // SIGetType
uint32_t func_8009245C(int chan, uint32_t cb);   // SIGetTypeAsync
void func_800927EC(void);                        // SIRefreshSamplingRate
int func_800998B0(uint32_t mask);                // PADReset
void func_8009A0A8(uint32_t spec);               // PADSetSpec

int func_80099AD4(void) {   // PADInit
    if (Initialized)
        return 1;
    func_80088F94(SDA(0x7DB0));
    if (SDA(0x779C))
        func_8009A0A8(SDA(0x779C));
    Initialized = 1;
    if (SDA(0x7918)) {
        uint64_t t = func_8008E848();
        uint32_t id = (uint32_t)(t & 0xFFFF) + (uint32_t)((t >> 16) & 0xFFFF) + (uint32_t)((t >> 32) & 0xFFFF) +
                      (uint32_t)((t >> 48) & 0xFFFF);
        RecalibrateBits = 0xF0000000u;
        H(0x800030E0u) = (uint16_t)(id & 0x3FFF);
    }
    for (int i = 0; i < 4; i++)
        W(PROBE + i * 4) = (0x4D000000u + (uint32_t)i * 0x400000u) | ((H(0x800030E0u) << 8) & 0x3FFF00);
    func_800927EC();
    func_8008BBBC(0x80186E88u);
    return func_800998B0(0xF0000000u);
}

static inline void clear(uint32_t st, int8_t err) {
    B(st + 0xA) = (uint8_t)err;
    func_80082874(st, 0, 10);
}

uint32_t func_80099C24(uint32_t st) {   // PADRead
    int level = func_8008B060();
    uint32_t motor = 0;
    for (int chan = 0; chan < 4; chan++, st += 12) {
        uint32_t bit = 0x80000000u >> chan;
        uint32_t data[2];
        if (PendingBits & bit) {
            func_800998B0(0);
            clear(st, -2);
            continue;
        }
        if ((ResettingBits & bit) || (int)ResettingChan == chan) {
            clear(st, -2);
            continue;
        }
        if (!(EnabledBits & bit)) {
            clear(st, -1);
            continue;
        }
        if (func_80090EC8(chan)) {
            clear(st, -3);
            continue;
        }
        if (func_80091A5C(chan) & 8) {
            func_80091D44(chan, data);
            if (WaitingBits & bit) {
                clear(st, 0);
                if (!(CheckingBits & bit)) {
                    CheckingBits |= bit;
                    func_8009245C(chan, 0x80099770u);
                }
                continue;
            }
            int lv = func_8008B060();
            func_80091C04(bit);
            EnabledBits &= ~bit;
            WaitingBits &= ~bit;
            CheckingBits &= ~bit;
            PendingBits &= ~bit;
            BarrelBits &= ~bit;
            func_8008CC34(chan, 0);
            func_8008B088(lv);
            clear(st, -1);
            continue;
        }
        if (!(func_80092298(chan) & 0x20000000u))
            motor |= bit;
        if (!func_80091D44(chan, data)) {
            clear(st, -3);
            continue;
        }
        if (data[0] & 0x80000000u) {
            clear(st, -3);
            continue;
        }
        ((MakeStatusFn)SDA(0x7D9C))(chan, st, data);
        if (H(st) & 0x2000) {
            clear(st, -3);
            func_80091E94(chan, CMD_READ_ORIGIN, 1, ORIGIN + chan * 12, 10, 0x800992A0u, 0);
            continue;
        }
        B(st + 0xA) = 0;
        H(st) &= ~0x80;
    }
    func_8008B088(level);
    return motor;
}

void func_80099F24(uint32_t cmds) {   // PADControlAllMotors
    int level = func_8008B060();
    int commit = 0;
    uint32_t noMotor = B(0x800030E3u) & 0x20;
    for (int chan = 0; chan < 4; chan++, cmds += 4) {
        if ((EnabledBits & (0x80000000u >> chan)) && !(func_80092298(chan) & 0x20000000u)) {
            uint32_t cmd = W(cmds);
            if (Spec < 2 && cmd == 2)
                cmd = 0;
            if (noMotor)
                cmd = 0;
            func_80091AD8(chan, AnalogMode | 0x400000 | (cmd & 3));
            commit = 1;
        }
    }
    if (commit)
        func_80091AEC();
    func_8008B088(level);
}

void func_80099FF0(int chan, uint32_t cmd) {   // PADControlMotor
    int level = func_8008B060();
    if ((EnabledBits & (0x80000000u >> chan)) && !(func_80092298(chan) & 0x20000000u)) {
        if (Spec < 2 && cmd == 2)
            cmd = 0;
        if (B(0x800030E3u) & 0x20)
            cmd = 0;
        func_80091AD8(chan, AnalogMode | 0x400000 | (cmd & 3));
        func_80091AEC();
    }
    func_8008B088(level);
}
}
