// DI register store trap (0x80080AF8, func_80080AF8): DSI handler used by the debug disc emulation. The faulting
// instruction (at the context's SRR0, +0x198) is a D-form store. When it targets DICR (0xCC00601C) the DI registers are
// snapshotted and the command in DICMDBUF0 is emulated: inquiry, read (through the host file read at 0x800801D8, completion
// 0x800809A4), request error (returns and clears the latched error), seek / stop / audio commands acknowledged at once;
// an unknown command is reported and trapped. Any other address gets the store performed with the trap disabled. Then the
// context resumes past the instruction.
#include <stdint.h>
extern "C" {

void func_800808D8(uint32_t arg);         // complete the DI command (transfer-complete interrupt)
uint32_t func_80080A24(uint8_t *file);    // open / check the emulated file
int func_800801D8(uint32_t dev, uint32_t mar, uint32_t len, void *done, uint8_t *file, int async);
void func_80080960(void);                 // raise the DI error interrupt
void func_8008A9B4(const char *fmt, ...); // OSReport
void func_80080894(void);                 // disable the store trap
void func_800808B4(void);                 // enable the store trap
void func_8008A480(uint8_t *ctx);         // OSLoadContext

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define G(a) (*(uint32_t *)(a))
#define DIERR G(0x801ED400u)

void func_80080AF8(uint32_t exc, uint8_t *ctx, uint32_t dsisr, uint32_t dar) {
    uint32_t instr = *(uint32_t *)W(ctx, 0x198);
    uint32_t *ea = (uint32_t *)((int32_t)(int16_t)instr + W(ctx, ((instr >> 16) & 0x1F) * 4));

    if (dar == 0xCC00601Cu) {
        uint32_t di[10];
        uint8_t *file;
        uint32_t op;
        int i;
        for (i = 0; i < 10; i++) di[i] = *(volatile uint32_t *)(0xCC006000u + i * 4);
        file = (uint8_t *)(G(0x801ED40Cu) + di[3] * 4);
        op = di[2] >> 16;
        switch (op) {
        case 0x1200:
            func_800808D8(di[5]);
            goto done;
        case 0xA800:
            if (di[6] == 0) {
                func_800808D8(0x801ED3E0u);
            } else {
                uint32_t r = func_80080A24(file);
                DIERR = r;
                if (r == 0) {
                    G(0x801ED408u) = di[6];
                    if (func_800801D8(G(0x80183D00u), di[5], di[6], (void *)0x800809A4u, file, 1) == -1) DIERR = 0x31100;
                }
            }
            if (DIERR) func_80080960();
            goto done;
        case 0xE000: {
            uint32_t e = DIERR;
            *(volatile uint32_t *)0xCC006020u = e;
            DIERR = e & 0xFF000000u;
            func_800808D8(0x801ED3E0u);
            goto done;
        }
        case 0xE100:
        case 0xE200:
        case 0xE401:
            if (G(0x801ED3C0u)) break;
            func_800808D8(0x801ED3E0u);
            goto done;
        case 0xAB00:
        case 0xE300:
            func_800808D8(0x801ED3E0u);
            goto done;
        default:
            func_8008A9B4((const char *)0x800F6C88u);
            __asm__ volatile(".long 1");
            DIERR = 0x52000;
            func_80080960();
            goto done;
        }
    }
    func_80080894();
    *ea = W(ctx, ((instr >> 21) & 0x1F) * 4);
    func_800808B4();
done:
    W(ctx, 0x198) += 4;
    func_8008A480(ctx);
}
}
