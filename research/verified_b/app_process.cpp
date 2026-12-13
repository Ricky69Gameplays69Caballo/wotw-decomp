// APP_Process (0x8000D8D4, APP_Process__Fv): the per-frame application state machine. The requested mode
// B(0x80194BB8) becomes the current mode B(0x80194BB9):
//   0 boot: reads the pads, runs the loading-screen object and, once it reports done, enters the front end (1);
//   1 waits for the loader, 2 front-end setup steps (substate B(FE+0x433), one per frame), 3 front end running,
//   4 leaving the front end, 5 game setup steps (fonts, technical data, arena, sounds, the players of every team with
//   their colours and duplicate-character flags, arena object, music), 6 game start, 7 game running (pause aware),
//   8 game end back to the front end.
// Every frame first services the memory card and sound, and ends by updating the HUD.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define M(off) (MGR + (off))
#define FE W(M(0x518))
#define APP 0x80194BB8u
#define TEAMS B(FE + 0x5BC)
#define TEAM_SIZE(t) B(FE + 0x563 + (t) * 0x17)
#define TEAM_CHAR(t, j) B(FE + 0x56B + (j) + (t) * 0x17)
#define TEAM(i) (M(0x2D520) + (i) * 0x38)
#define PLAYER(p) (M(0x520) + (p) * 0xB400)
#define PAUSED() ((W(M(0x500)) & 0x00FFFF00u) != 0)

extern "C" {
void func_80008BA0(uint32_t card);
void func_80009234(uint32_t sound);
void func_8000371C(uint32_t music);
void func_80029F08(void);
void func_80006450(uint32_t pads);
uint8_t func_800064C4(uint32_t pads, int n);
int func_8000A468(uint32_t loader);
void func_80015800(uint32_t fe);
void *func_80082874(void *p, int c, uint32_t n);                       // memset
void func_8002A090(uint32_t cam, uint32_t *at, uint32_t *zero, uint32_t *from);
void func_8000A3E4(uint32_t loader);
int func_8000A470(uint32_t loader);
void func_80009190(uint32_t p, int v);
void func_800034E0(uint32_t music);
void func_8000F3DC(void);                                              // APP_ResetMemHeap
void func_800156E4(uint32_t fe, int step);
void func_80014544(uint32_t fe, int a, int b);
void func_80006650(uint32_t pads, int v);
void func_8007ADF8(uint32_t bank);
void func_8007AEE0(uint32_t bank, int v);
void func_8007AD0C(uint32_t bank, float a, float b);
void func_8007B054(uint32_t bank);
void func_80009E54(uint32_t hud);
void func_80014540(uint32_t fe);
void func_800B879C(int a, uint32_t b, float x, float y, float z);
void func_800B6AA4(int v);
void func_80029EE8(void);
void func_800091B8(uint32_t p);
void func_80007634(uint32_t p);
int func_80014FC4(uint32_t fe);
void func_8007AE9C(uint32_t bank);
void func_8007AC50(uint32_t bank);
void func_8001599C(uint32_t fe);
void func_80003604(uint32_t music, int a, int b, int c);
void func_8000C440(uint32_t dst, const char *name);                    // APP_LoadGDS
void func_8000AB50(uint32_t fonts);                                     // CFonts::Initialise
void func_8000FFA0(int arena);                                         // APP_LoadAndParseTechnicalData
void func_8002F694(uint32_t entities, int arena);
void func_8007B0A4(uint32_t bank, int arena, int n, volatile uint8_t *chars);
int func_800825F8(char *buf, const char *fmt, ...);                    // sprintf
void func_80079644(void);
uint32_t func_800701D0(int arena);
void func_8006C2DC(void);
void func_8003CE3C(uint32_t p);
uint32_t func_80029518(int c);
void func_8003EB3C(uint32_t player, int team, int member, int index, int a, int b, int c, int colour,
                   uint32_t kind, int d, uint32_t duplicate);
void func_80047EA8(uint32_t team, int t, int n, int flag, uint32_t *members);
void func_8003CF44(uint32_t p);
void func_8000C6A4(uint32_t wide);                                     // APP_WidescreenMode
void func_80009E28(uint32_t hud, int v);
void func_8002A218(uint32_t cam);
void func_8007B7F4(void *buf, uint32_t bank, int music);
void func_8007C2F0(void *buf);
void func_80055F30(uint32_t sfx);
void func_8002FA08(uint32_t entities);
void func_80048060(uint32_t team);
void func_80048D3C(uint32_t team);
void func_8005F4D8(uint32_t effects);
void func_8007ABD0(uint32_t bank);
void func_80046B74(void);
void func_8007AC10(uint32_t bank);
void func_80046C2C(void);
void func_8006255C(uint32_t effects);
void func_80060864(uint32_t effects);
void func_8000D748(void);
void func_8002FC74(uint32_t entities);
void func_80048BF0(uint32_t team);
int func_8000D814(int v);
void func_800474FC(uint32_t p);
void func_800556EC(uint32_t sfx);
void func_8002BFE8(uint32_t cam);
void func_8007B378(uint32_t bank);
void func_8002FC54(uint32_t entities);
void func_8007AA58(uint32_t bank);
void func_8003FB4C(uint32_t player);
void func_800466EC(uint32_t p);
void func_8005FA00(uint32_t effects);
void func_80009E7C(uint32_t hud);
}

typedef void (*VFn)(uint32_t self);
typedef void (*VFn1)(uint32_t self, int a);

static inline void vcall(uint32_t obj, int slot) {
    uint32_t vt = W(obj);
    ((VFn)W(vt + slot + 4))(obj + SH(vt + slot));
}

struct Frame {                  // mirrors sp+0x18 .. sp+0xC0 of the original
    uint32_t zero[3];           // 0x18 (also a sprintf buffer)
    uint32_t pad0;
    uint32_t from[3];           // 0x28
    uint32_t pad1;
    uint32_t at[3];             // 0x38
    uint32_t pad2;
    char name[0x28];            // 0x48
    uint32_t dup[12];           // 0x70 duplicate-character flags [team][member] (also the music buffer)
    uint32_t members[3];        // 0xA0
    uint32_t pad3;
    uint8_t chars[4];           // 0xB0
    uint8_t colours[4];         // 0xB4
    uint32_t kind;              // 0xB8
};

static void camera_home(Frame &f) {
    func_80082874(f.zero, 0, 0xC);
    for (int k = 0; k < 3; k++)
        f.from[k] = W(0x800F0EDCu + k * 4);
    for (int k = 0; k < 3; k++)
        f.at[k] = W(0x800F0EE8u + k * 4);
    func_8002A090(W(M(0x2D878)) + 0x2AC, f.at, f.zero, f.from);
}

static void set_fe_step(int sub, int next) {
    B(FE + 0x433) = sub;
    B(FE + 0x434) = next;
}

// Game setup substate 0xB: create the players of every team.
static void create_players(Frame &f) {
    volatile uint8_t *bytes = (volatile uint8_t *)&f;
    volatile uint8_t *colours = bytes + __builtin_offsetof(Frame, colours);
    f.kind = 2;
    func_8003CE3C(M(0x2D600));
    B(M(0x2D874)) = 0;
    B(M(0x2D875)) = TEAMS;
    if (B(FE + 0x5BE) == 0) {
        for (uint8_t i = 0; i <= 3; i++)
            colours[i] = B(0x801A5C15u);
        f.kind = func_80029518(B(FE + 0x56B));
    } else {
        uint8_t k = 0;
        for (uint8_t t = 0; t < B(M(0x2D875)); t++) {
            uint32_t scheme = B(0x801A5C15u);
            for (uint8_t j = 0; j < TEAM_SIZE(t); j++) {
                uint32_t c = B(FE + 0x564 + j + t * 0x17);
                colours[k] = B(0x800FCC7Au + scheme + c * 3);
                k++;
            }
        }
    }
    for (uint8_t a = 0; a <= 3; a++)
        for (uint8_t b = 0; b <= 2; b++)
            f.dup[a * 3 + b] = 0;
    for (uint8_t a = 0; (int)a < TEAMS - 1; a++)
        for (uint8_t b = a + 1; b < TEAMS; b++)
            for (uint8_t j = 0; j < TEAM_SIZE(a); j++)
                for (uint8_t k = 0; k < TEAM_SIZE(b); k++)
                    if (TEAM_CHAR(a, j) == TEAM_CHAR(b, k))
                        f.dup[b * 3 + k] = 1;
    B(M(0x2D874)) = 0;
    for (uint8_t t = 0; t < TEAMS; t++)
        B(M(0x2D874)) = B(M(0x2D874)) + TEAM_SIZE(t);
    uint8_t p = 0;
    for (uint8_t t = 0; t < TEAMS;) {
        uint32_t rec = FE + 0x560 + t * 0x17;
        uint8_t first = p, n = 0;
        for (uint8_t j = 0; j < B(rec + 3); j++, n++, p++)
            func_8003EB3C(PLAYER(p), t, j, p, B(rec + 0xB + j), B(rec + 0xE + j), B(rec + j), colours[p],
                          f.kind, B(rec + 8 + j), f.dup[t * 3 + j]);
        for (uint8_t a = 0; a <= 2; a++)
            f.members[a] = 0;
        for (uint8_t a = 0; a < n; a++)
            f.members[a] = PLAYER(a + first);
        int shared = n;
        if (W(FE + 0x5CC) != 0 || B(FE + 0x5BF) == 2)
            shared = 1;
        uint32_t team = TEAM(t);
        func_80047EA8(team, t, n, shared, f.members);
        t++;
        func_8003CF44(M(0x2D600));
    }
}

static void start_music(Frame &f) {
    void *buf = f.dup;
    switch (B(FE + 0x5BD)) {
    case 6: case 3: case 7:
        func_8007B7F4(buf, W(M(0x2D894)), 1); func_8007C2F0(buf); break;
    case 9:
        func_8007B7F4(buf, W(M(0x2D894)), 0xF); func_8007C2F0(buf); break;
    case 1: case 2:
        func_8007B7F4(buf, W(M(0x2D894)), 0); func_8007C2F0(buf);
        func_8007B7F4(buf, W(M(0x2D894)), 1); func_8007C2F0(buf); break;
    case 0xB:
        func_8007B7F4(buf, W(M(0x2D894)), 6); func_8007C2F0(buf); break;
    case 8:
        func_8007B7F4(buf, W(M(0x2D894)), 1); func_8007C2F0(buf);
        func_8007B7F4(buf, W(M(0x2D894)), 2); func_8007C2F0(buf); break;
    case 5: case 0xA:
        func_8007B7F4(buf, W(M(0x2D894)), 0); func_8007C2F0(buf); break;
    case 4:
        func_8007B7F4(buf, W(M(0x2D894)), 0x10); func_8007C2F0(buf); break;
    default:
        break;
    }
}

static void release_arena_object(int keep) {
    uint32_t o = W(M(0x2D880));
    if (o != 0) {
        uint32_t vt = W(o);
        ((VFn1)W(vt + 0xC))(o + SH(vt + 8), 3);
        W(M(0x2D880)) = keep;
    }
}

extern "C" void APP_Process__Fv(void) {
    Frame f;
    volatile uint8_t *bytes = (volatile uint8_t *)&f;
    func_80008BA0(W(0x800FC1F0u));
    func_80009234(W(0x800FC218u));
    func_8000371C(W(M(0x2D884)));
    if (!PAUSED())
        func_80029F08();
    if (B(APP) != B(APP + 1))
        B(APP + 1) = B(APP);
    int mode = B(APP + 1);
    switch (mode) {
    case 0: {
        func_80006450(W(M(0x4FC)));
        B(0x800FCC8Du) = func_800064C4(W(M(0x4FC)), 6);
        uint32_t loader = W(M(0x2D898));
        uint32_t vt = W(loader + 8);
        ((VFn)W(vt + 0x1C))(loader + SH(vt + 0x18));
        int done = func_8000A468(W(M(0x2D898)));
        if (done != 0) {
            B(APP) = 1;
            B(APP + 1) = 1;
            func_80015800(FE);
            B(FE + 0x433) = mode;
            B(FE + 0x434) = func_8000A468(W(M(0x2D898)));
            camera_home(f);
        } else {
            B(APP) = 2;
            set_fe_step(done, 6);
        }
        break;
    }
    case 1:
        func_8000A3E4(W(M(0x2D898)));
        if (func_8000A470(W(M(0x2D898))) != 0) {
            B(APP) = 2;
            B(APP + 1) = 2;
            set_fe_step(0, 6);
        }
        break;
    case 2: {
        uint32_t fe = FE;
        switch (B(fe + 0x433)) {
        case 0:
            W(M(0x2D8B0)) = 0;
            W(M(0x2D8AC)) = 0;
            func_80009190(M(0x500), 0);
            func_800034E0(W(M(0x2D884)));
            func_8000F3DC();
            release_arena_object(0);
            func_80015800(FE);
            break;
        case 1:
            func_8000C440(M(0x90), (const char *)0x800F0E90u);
            func_8000AB50(W(M(0x514)));
            break;
        case 2:
            func_800156E4(fe, 0);
            break;
        case 3:
            func_800156E4(FE, 1);
            break;
        case 4:
            func_800156E4(FE, 2);
            func_80014544(FE, B(APP + 4), B(0x800FCC8Du));
            func_80006650(W(M(0x4FC)), 1);
            break;
        case 5:
            func_8007ADF8(W(M(0x2D894)));
            func_8007AEE0(W(M(0x2D894)), 1);
            func_8007AD0C(W(M(0x2D894)), F(0x801A5C0Cu), F(0x801A5C08u));
            func_8007B054(W(M(0x2D894)));
            B(APP) = 3;
            func_80009E54(W(M(0x2D890)));
            func_80014540(FE);
            func_800B879C(1, W(0x801A5BF4u), F(0x800F0F58u), F(0x800F0F5Cu), F(0x800F0F60u));
            func_800B6AA4(0);
            func_80029EE8();
            break;
        }
        B(FE + 0x433) = B(FE + 0x433) + 1;
        break;
    }
    case 3: {
        func_80006450(W(M(0x4FC)));
        func_800091B8(M(0x500));
        W(0x801736D0u) = 0;
        if (PAUSED())
            break;
        W(0x801736D0u) = 1;
        func_80007634(W(M(0x510)));
        int leave = func_80014FC4(FE);
        func_8007AE9C(W(M(0x2D894)));
        if (leave == 0)
            break;
        func_8007AC50(W(M(0x2D894)));
        func_8001599C(FE);
        func_80003604(W(M(0x2D884)), 0x100, 0, 0);
        B(APP + 3) = 0;
        B(APP) = 4;
        B(APP + 1) = 4;
        set_fe_step(0, 2);
        break;
    }
    case 4:
        if (B(APP + 3) == 0) {
            B(APP) = 5;
            set_fe_step(0, 0xE);
        } else {
            B(APP) = 2;
            set_fe_step(0, 6);
        }
        break;
    case 5: {
        int sub = B(FE + 0x433);
        switch (sub) {
        case 0:
            func_8000F3DC();
            release_arena_object(sub);
            func_80015800(FE);
            break;
        case 1: {
            if (B(FE + 0x5BF) == 2) {
                B(FE + 0x583) = sub;
                B(FE + 0x57A) = 2;
            }
            func_80006650(W(M(0x4FC)), 0);
            uint32_t fe = FE;
            uint8_t kind = B(fe + 0x5BE);
            volatile uint8_t *chars = bytes + __builtin_offsetof(Frame, chars);
            int n;
            if ((uint32_t)(kind - 2) <= 1) {
                chars[0] = B(fe + 0x56B);
                chars[1] = B(FE + 0x56C);
                chars[2] = B(FE + 0x582);
                chars[3] = B(FE + 0x583);
                n = 4;
            } else if ((uint8_t)(kind - 4) <= 1) {
                int count = 0, k = 0;
                for (int t = 0; t < TEAMS; t++)
                    for (int j = 0; j < TEAM_SIZE(t); j++, count++)
                        chars[k++] = TEAM_CHAR(t, j);
                n = (uint8_t)count;
            } else if (B(fe + 0x5BF) == 2) {
                chars[0] = B(fe + 0x56B);
                chars[1] = B(FE + 0x582);
                chars[2] = B(FE + 0x583);
                n = 3;
            } else {
                chars[0] = B(fe + 0x56B);
                chars[1] = B(FE + 0x582);
                n = 2;
            }
            func_8007B0A4(W(M(0x2D894)), B(FE + 0x5BD), n, chars);
            break;
        }
        case 2:
            func_8000C440(M(0x90), (const char *)0x800F0E90u);
            func_8000AB50(W(M(0x514)));
            break;
        case 3:
            func_8000FFA0(B(FE + 0x5BD));
            break;
        case 4:
            func_8002F694(W(M(0x2D87C)), B(FE + 0x5BD));
            break;
        case 5:
            func_8000C440(M(0xC0), (const char *)0x800F0EF4u);
            break;
        case 6:
            func_8000C440(M(0xF0), (const char *)0x800F0F08u);
            break;
        case 7: {
            uint8_t k = 0;
            for (uint8_t t = 0; t < TEAMS; t++)
                for (uint8_t j = 0; j < TEAM_SIZE(t); j++) {
                    func_800825F8(f.name, (const char *)0x800F0F1Cu, (const char *)(0x800FCA74u + TEAM_CHAR(t, j) * 0xE));
                    func_8000C440(M(0x120) + k * 0x30, f.name);
                    k++;
                }
            break;
        }
        case 8:
            func_80079644();
            func_800825F8((char *)f.zero, (const char *)0x800F0F30u, (const char *)(0x800FCB0Eu + B(FE + 0x5BD) * 0xE));
            func_8000C440(M(0x1E0), (const char *)f.zero);
            break;
        case 9:
            func_8000C440(M(0x210), (const char *)0x800F0F3Cu);
            break;
        case 0xA: {
            func_800825F8((char *)f.zero, (const char *)0x800F0F4Cu, (const char *)(0x800FCBC4u + B(FE + 0x5BD) * 0xE));
            func_8000C440(M(0x240), (const char *)f.zero);
            uint32_t arena = func_800701D0(B(FE + 0x5BD));
            W(M(0x2D880)) = arena;
            if (arena != 0) {
                if (B(FE + 0x5BD) == 1)
                    func_8006C2DC();
                vcall(W(M(0x2D880)), 0x10);
            }
            break;
        }
        case 0xB:
            create_players(f);
            break;
        case 0xC:
            func_8007AEE0(W(M(0x2D894)), 0);
            break;
        case 0xD:
            func_8000C6A4(W(0x801A5BF4u));
            func_800B6AA4(1);
            func_80009E28(W(M(0x2D890)), 1);
            func_8002A218(W(M(0x2D878)));
            start_music(f);
            B(APP) = 6;
            break;
        }
        B(FE + 0x433) = B(FE + 0x433) + 1;
        break;
    }
    case 6: {
        W(M(0x2D89C)) = 1;
        W(M(0x2D8D0)) = 0;
        W(M(0x2D8D4)) = 0;
        W(M(0x2D8A4)) = 0;
        uint8_t arena = B(FE + 0x5BD);
        if (arena == 2 || arena == 5)
            W(M(0x2D8CC)) = 0;
        else
            W(M(0x2D8CC)) = 1;
        if (B(M(0x2D874)) > 2 && W(FE + 0x5CC) == 0)
            W(M(0x2D8CC)) = 0;
        uint32_t hud = W(M(0x2D890));
        W(M(0x2D8AC)) = 0;
        W(M(0x2D8CC)) = 0;
        func_80009E54(hud);
        func_80029EE8();
        func_800034E0(W(M(0x2D884)));
        func_80055F30(W(M(0x2D888)));
        func_8002FA08(W(M(0x2D87C)));
        if (W(M(0x2D880)) != 0)
            vcall(W(M(0x2D880)), 0x18);
        func_8002A218(W(M(0x2D878)));
        for (uint8_t i = 0; i < B(M(0x2D875)); i++)
            func_80048060(TEAM(i));
        for (uint8_t i = 0; i < B(M(0x2D875)); i++)
            func_80048D3C(TEAM(i));
        func_8007B054(W(M(0x2D894)));
        func_8005F4D8(W(M(0x2D88C)));
        B(APP) = 7;
        break;
    }
    case 7: {
        func_80006450(W(M(0x4FC)));
        func_800091B8(M(0x500));
        if (PAUSED()) {
            func_8007ABD0(W(M(0x2D894)));
            func_80046B74();
            W(0x800FCC90u) = 1;
            break;
        }
        if (W(0x800FCC90u) != 0) {
            if (W(M(0x2D8AC)) == 0) {
                func_8007AC10(W(M(0x2D894)));
                func_80046C2C();
            }
            W(0x800FCC90u) = 0;
        }
        if (W(M(0x2D8AC)) != 0 || W(M(0x2D8A8)) != 0)
            func_8006255C(W(M(0x2D88C)));
        func_80060864(W(M(0x2D88C)));
        if (W(M(0x2D8A8)) == 0)
            func_8000D748();
        if (W(M(0x2D8AC)) == 0 || W(M(0x2D8B0)) != 0) {
            func_80007634(W(M(0x510)));
            func_8002FC74(W(M(0x2D87C)));
            if (W(M(0x2D880)) != 0 && W(M(0x2D8C0)) == 0)
                vcall(W(M(0x2D880)), 0x28);
            for (uint8_t i = 0; i < B(M(0x2D875)); i++)
                func_80048BF0(TEAM(i));
            if (W(M(0x2D8A4)) != 0 && func_8000D814(0x10) != 0)
                for (uint8_t p = 0; p < B(M(0x2D874)); p++)
                    if (B(M(0xB90C) + p * 0xB400) != 0)
                        func_800474FC(PLAYER(p) + 0x87BC);
            func_800556EC(W(M(0x2D888)));
            func_8002BFE8(W(M(0x2D878)));
        }
        func_8007B378(W(M(0x2D894)));
        break;
    }
    case 8: {
        func_8002FC54(W(M(0x2D87C)));
        if (W(M(0x2D880)) != 0) {
            vcall(W(M(0x2D880)), 0x18);
            vcall(W(M(0x2D880)), 0x20);
        }
        func_8007AA58(W(M(0x2D894)));
        for (uint8_t p = 0; p < B(M(0x2D874)); p++) {
            func_8003FB4C(PLAYER(p));
            func_800466EC(PLAYER(p) + 0x87F0);
        }
        func_8005FA00(W(M(0x2D88C)));
        func_80055F30(W(M(0x2D888)));
        func_8007AC50(W(M(0x2D894)));
        func_8001599C(FE);
        B(APP + 3) = 1;
        B(APP) = 2;
        B(APP + 1) = 2;
        set_fe_step(0, 6);
        camera_home(f);
        break;
    }
    }
    func_80009E7C(W(M(0x2D890)));
}
