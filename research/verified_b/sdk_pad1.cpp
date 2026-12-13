// Dolphin SDK Pad.c, SI-callback half (0x80099038..0x80099AD4): UpdateOrigin, PADOriginCallback,
// PADOriginUpdateCallback, PADProbeCallback, PADTypeAndStatusCallback, PADReceiveCheckCallback, PADReset and
// PADRecalibrate. Globals: Type[4] 0x801EF720, Origin[4] (12 bytes) 0x801EF730, CmdProbeDevice[4] 0x801EF760; SDA
// ResettingChan -0x7DAC, AnalogMode -0x7DA4, Spec -0x7DA0, XPatchBits -0x7DA8, CmdReadOrigin -0x7D98, CmdCalibrate
// -0x7D94, EnabledBits -0x77C4, ResettingBits -0x77C0, RecalibrateBits -0x77BC, WaitingBits -0x77B8, CheckingBits
// -0x77B4, PendingBits -0x77B0, BarrelBits -0x77AC.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define ResettingChan SDA(0x7DAC)
#define AnalogMode SDA(0x7DA4)
#define Spec SDA(0x7DA0)
#define XPatchBits SDA(0x7DA8)
#define EnabledBits SDA(0x77C4)
#define ResettingBits SDA(0x77C0)
#define RecalibrateBits SDA(0x77BC)
#define WaitingBits SDA(0x77B8)
#define CheckingBits SDA(0x77B4)
#define PendingBits SDA(0x77B0)
#define BarrelBits SDA(0x77AC)
#define TYPE 0x801EF720u
#define ORIGIN 0x801EF730u
#define PROBE 0x801EF760u
#define CMD_READ_ORIGIN (0x802613A0u - 0x7D98)
#define CMD_CALIBRATE (0x802613A0u - 0x7D94)
#define CB_ORIGIN 0x800991DCu
#define CB_ORIGIN_UPDATE 0x800992A0u
#define CB_PROBE 0x8009936Cu
#define CB_TYPE_STATUS 0x80099444u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int level);                    // OSRestoreInterrupts
void func_8008CC34(int chan, uint32_t id);       // OSSetWirelessID
void *func_80082874(uint32_t dst, int c, uint32_t n);   // memset
int func_80091AD8(int chan, uint32_t cmd);       // SISetCommand
uint32_t func_80091B68(uint32_t mask);           // SIEnablePolling
uint32_t func_80091C04(uint32_t mask);           // SIDisablePolling
int func_80091D44(int chan, void *data);         // SIGetResponse
int func_80091E94(int chan, uint32_t out, uint32_t outBytes, uint32_t in, uint32_t inBytes, uint32_t cb,
                  int64_t delay);                // SITransfer
uint32_t func_80092298(int chan);                // SIGetType
uint32_t func_8009245C(int chan, uint32_t cb);   // SIGetTypeAsync

static inline void DoReset(void) {
    uint32_t bits = ResettingBits;
    ResettingChan = bits ? (uint32_t)__builtin_clz(bits) : 32;
    uint32_t chan = ResettingChan;
    if (chan != 32) {
        ResettingBits = bits & ~(0x80000000u >> chan);
        func_80082874(ORIGIN + chan * 12, 0, 12);
        func_8009245C(ResettingChan, CB_TYPE_STATUS);
    }
}

static inline void PADEnable(int chan) {
    uint32_t data[2];
    EnabledBits |= 0x80000000u >> chan;
    func_80091D44(chan, data);
    func_80091AD8(chan, AnalogMode | 0x400000);
    func_80091B68(EnabledBits);
}

static inline void PADDisable(int chan, uint32_t bit) {
    int level = func_8008B060();
    func_80091C04(bit);
    EnabledBits &= ~bit;
    WaitingBits &= ~bit;
    CheckingBits &= ~bit;
    PendingBits &= ~bit;
    BarrelBits &= ~bit;
    func_8008CC34(chan, 0);
    func_8008B088(level);
}

void func_80099038(int chan) {   // UpdateOrigin
    uint32_t o = ORIGIN + chan * 12;
    uint32_t bit = 0x80000000u >> chan;
    switch (AnalogMode & 0x700) {
    case 0x000:
    case 0x500:
    case 0x600:
    case 0x700:
        B(o + 6) &= 0xF0;
        B(o + 7) &= 0xF0;
        B(o + 8) &= 0xF0;
        B(o + 9) &= 0xF0;
        break;
    case 0x100:
        B(o + 4) &= 0xF0;
        B(o + 5) &= 0xF0;
        B(o + 8) &= 0xF0;
        B(o + 9) &= 0xF0;
        break;
    case 0x200:
        B(o + 4) &= 0xF0;
        B(o + 5) &= 0xF0;
        B(o + 6) &= 0xF0;
        B(o + 7) &= 0xF0;
        break;
    default:
        break;
    }
    B(o + 2) -= 0x80;
    B(o + 3) -= 0x80;
    B(o + 4) -= 0x80;
    B(o + 5) -= 0x80;
    if ((XPatchBits & bit) && (int8_t)B(o + 2) > 0x40 && (func_80092298(chan) & 0xFFFF0000u) == 0x09000000u)
        B(o + 2) = 0;
}

void func_800991DC(int unused, uint32_t error) {   // PADOriginCallback
    if ((error & 0xF) == 0) {
        func_80099038(ResettingChan);
        PADEnable(ResettingChan);
    }
    DoReset();
}

void func_800992A0(int chan, uint32_t error) {   // PADOriginUpdateCallback
    uint32_t bit = 0x80000000u >> chan;
    if (!(EnabledBits & bit))
        return;
    if ((error & 0xF) == 0)
        func_80099038(chan);
    if (error & 8)
        PADDisable(chan, bit);
}

void func_8009936C(int unused, uint32_t error) {   // PADProbeCallback
    if ((error & 0xF) == 0) {
        PADEnable(ResettingChan);
        WaitingBits |= 0x80000000u >> ResettingChan;
    }
    DoReset();
}

void func_80099444(int unused, uint32_t type) {   // PADTypeAndStatusCallback
    int chan = ResettingChan;
    uint32_t bit = 0x80000000u >> chan;
    uint32_t recal = RecalibrateBits;
    RecalibrateBits = recal & ~bit;
    recal &= bit;
    int ret = 1;
    if (type & 0xF) {
        DoReset();
        return;
    }
    type &= ~0xFFu;
    W(TYPE + chan * 4) = type;
    if ((type & 0x18000000u) != 0x08000000u || !(type & 0x01000000u)) {
        DoReset();
        return;
    }
    if (Spec < 2) {
        PADEnable(chan);
        DoReset();
        return;
    }
    if (!(type & 0x80000000u) || (type & 0x04000000u)) {
        if (recal)
            ret = func_80091E94(chan, CMD_CALIBRATE, 3, ORIGIN + chan * 12, 10, CB_ORIGIN, 0);
        else
            ret = func_80091E94(chan, CMD_READ_ORIGIN, 1, ORIGIN + chan * 12, 10, CB_ORIGIN, 0);
    } else if ((type & 0x00100000u) && !(type & 0x00080000u) && !(type & 0x00040000u)) {
        if (type & 0x40000000u)
            ret = func_80091E94(chan, CMD_READ_ORIGIN, 1, ORIGIN + chan * 12, 10, CB_ORIGIN, 0);
        else
            ret = func_80091E94(chan, PROBE + chan * 4, 3, ORIGIN + chan * 12, 8, CB_PROBE, 0);
    }
    if (!ret) {
        PendingBits |= bit;
        DoReset();
    }
}

void func_80099770(int chan, uint32_t error) {   // PADReceiveCheckCallback
    uint32_t bit = 0x80000000u >> chan;
    if (!(EnabledBits & bit))
        return;
    WaitingBits &= ~bit;
    CheckingBits &= ~bit;
    uint32_t type = error & ~0xFFu;
    if (!(error & 0xF) && (type & 0x80000000u) && (type & 0x00100000u) && (type & 0x40000000u) &&
        !(type & 0x04000000u) && !(type & 0x00080000u) && !(type & 0x00040000u))
        func_80091E94(chan, CMD_READ_ORIGIN, 1, ORIGIN + chan * 12, 10, CB_ORIGIN_UPDATE, 0);
    else
        PADDisable(chan, bit);
}

static inline int resetCommon(uint32_t mask, int recal) {
    int level = func_8008B060();
    mask |= PendingBits;
    mask &= ~(WaitingBits | CheckingBits);
    ResettingBits |= mask;
    uint32_t enabled = EnabledBits;
    EnabledBits = enabled & ~mask;
    BarrelBits &= ~mask;
    PendingBits = 0;
    uint32_t disable = ResettingBits & enabled;
    if (recal)
        RecalibrateBits |= mask;
    func_80091C04(disable);
    if (ResettingChan == 32)
        DoReset();
    func_8008B088(level);
    return 1;
}

int func_800998B0(uint32_t mask) {   // PADReset
    int level = func_8008B060();
    mask |= PendingBits;
    mask &= ~(WaitingBits | CheckingBits);
    ResettingBits |= mask;
    uint32_t enabled = EnabledBits;
    EnabledBits = enabled & ~mask;
    BarrelBits &= ~mask;
    PendingBits = 0;
    uint32_t disable = ResettingBits & enabled;
    if (Spec == 4)
        RecalibrateBits |= mask;
    func_80091C04(disable);
    if (ResettingChan == 32)
        DoReset();
    func_8008B088(level);
    return 1;
}

int func_800999C0(uint32_t mask) {   // PADRecalibrate
    return resetCommon(mask, !(B(0x800030E3u) & 0x40));
}
}
