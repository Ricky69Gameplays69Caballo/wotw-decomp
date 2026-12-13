typedef unsigned int u32; typedef signed int s32; typedef unsigned char u8; typedef float f32;
extern u32 g_pGameGlob; extern u32 lbl_801A5B48;
#define FIELD32(p,o) (*(u32 *)((u8 *)(p)+(o)))
#define STATE_SLOT(p,off) (*(u32 *)((u8 *)(p)+(off)))
#define STATE_BYTE(p,off) (*(u8 *)((u8 *)(p)+(off)+3))
typedef void (*Vfn0)(void *);
#define CALL_V0(v,fn_off,this_off,base) ((Vfn0)FIELD32((v),(fn_off)))((u8 *)(base)+(s16)(*(signed short *)((u8 *)(v)+(this_off))))
typedef signed short s16;
extern "C" {
void StartFeSound__6CAudioi(u32,u32);
s32 func_8000650C(u32,...); s32 func_800066C8(u32,u32);
void func_8001083C(u8 *,u32); void func_80011730(u8 *,u32);
void func_80012240(u8 *); void func_800122CC(u8 *); void func_80012358(u8 *);
void func_8001288C(u8 *,u32,u32,u32); void func_80012988(u8 *,u32,u32,u32);
void func_80012AD0(u8 *,u32); void func_80014408(u8 *);
void func_8001598C(u8 *,u32,void *); s32 func_80015994(u8 *);
}
extern "C" s32 func_80028768(u8 *arg0) {
    s32 sp30;
    s32 sp2C;
    s32 sp28;
    u8 *sp24;
    s32 sp20;
    s32 sp1C;
    u8 *sp18;
    u8 *sp14;
    u8 *sp10;
    u8 *spC;
    u8 *sp8;
    u8 *var_r20;
    s32 temp_cr0_eq;
    s32 temp_cr0_eq_2;
    s32 temp_r11_4;
    s32 temp_r30;
    s32 var_r18;
    s32 var_r19;
    s32 var_r24;
    s32 var_r31;
    u8 temp_r26;
    u8 temp_r9_4;
    u8 temp_r9_5;
    u8 var_r22;
    u8 var_r31_2;
    u8 *temp_r11;
    u8 *temp_r11_2;
    u8 *temp_r11_3;
    u8 *temp_r27;
    u8 *temp_r30_2;
    u8 *temp_r9;
    u8 *temp_r9_2;
    u8 *temp_r9_3;
    u8 *var_r14;
    u8 *var_r15;
    u8 *var_r16;
    u8 *var_r17;
    u8 *var_r21;

    func_8001598C((*(u8 **)(*(u32 *)0x801A5B44 + 0x518)), 1, 0);
    func_80014408(arg0);
    if (((s32) FIELD32(arg0,0x2080) == 4) && ((s32) FIELD32(arg0,0x2084) == 4)) {
        FIELD32(arg0,0x3424) = 1;
        if ((func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, 0) != 0) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, 1) != 0)) {
            StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x560] = 0;
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x577] = 0;
            return 0x10;
        }
        goto block_6;
    }
    FIELD32(arg0,0x3424) = 0;
block_6:
    var_r31 = 0;
    if ((s32) FIELD32(arg0,0x2084) == 5) {
        if ((s32) FIELD32(arg0,0x2080) == 4) {
            var_r31 = 1;
        } else {
            FIELD32(arg0,0x3424) = 0;
            FIELD32(arg0,0x330C) = 1;
        }
    } else if (((s32) FIELD32(arg0,0x2080) != 0) && (func_800066C8((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0) == 0)) {
        temp_r9 = (u8 *)FIELD32(arg0,0x1C);
        CALL_V0(temp_r9,0x34,0x30,arg0);
    }
    if ((s32) FIELD32(arg0,0x2080) == 5) {
        if ((s32) FIELD32(arg0,0x2084) == 4) {
            var_r31 = 1;
        } else {
            FIELD32(arg0,0x3398) = 1;
            FIELD32(arg0,0x3424) = 0;
        }
    } else if (((s32) FIELD32(arg0,0x2084) != 0) && (func_800066C8((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1) == 0)) {
        temp_r9_2 = (u8 *)FIELD32(arg0,0x1C);
        CALL_V0(temp_r9_2,0x34,0x30,arg0);
    }
    if (var_r31 != 0) {
        FIELD32(arg0,0x3424) = 1;
        if ((s32) FIELD32(arg0,0x2080) == 5) {
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x560] = 0;
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x577] = 1;
        } else {
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x560] = 1;
            (*(u8 **)(*(u32 *)0x801A5B44 + 0x518))[0x577] = 0;
        }
        if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, ((s32) FIELD32(arg0,0x2080) == 5 ? 0 : 1)) != 0) {
            StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
            return 0x10;
        }
        goto block_27;
    }
block_27:
    if (func_80015994((*(u8 **)(*(u32 *)0x801A5B44 + 0x518))) == 0) {
        temp_r9_3 = arg0 + 0x20;
        var_r17 = arg0 + 0x2088;
        sp18 = temp_r9_3;
        var_r19 = 0;
        sp14 = temp_r9_3;
        var_r15 = var_r17;
        var_r14 = sp18;
        sp8 = arg0 + 0x1244;
        var_r22 = 0;
        var_r16 = var_r14;
        spC = var_r17;
        sp10 = var_r15;
        temp_r27 = arg0 + 0x2080;
        sp1C = 0;
        sp20 = 0;
        sp24 = var_r16;
        var_r20 = arg0 + 0x20CC;
        sp28 = 0;
        var_r18 = 0;
        sp2C = 0;
        var_r21 = arg0 + 0x1200;
        sp30 = 0;
        var_r24 = 0;
loop_29:
        var_r31_2 = var_r22;
        temp_r26 = var_r31_2;
        if (((s32) FIELD32(arg0,0x2080) == 5) && ((var_r31_2 = 0, ((func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, 1) == 0) == 0)) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, 1) != 0))) {
            var_r31_2 = 1;
            StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
            FIELD32(arg0,0x2084) = 0;
            FIELD32(arg0,0x2080) = 4;
            FIELD32(arg0,0x26E4) = 0;
            FIELD32(arg0,0x2D48) = 0;
            FIELD32(arg0,0x954) = 1;
            FIELD32(arg0,0x1984) = 0;
            FIELD32(arg0,0x2388) = 0;
            func_8001083C(arg0 + 0x3354, 0x72);
            FIELD32(arg0,0x3424) = 0;
        }
        if (((s32) FIELD32(arg0,0x2084) == 5) && ((var_r31_2 = 1, ((func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, 0) == 0) == 0)) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, 0) != 0))) {
            var_r31_2 = 0;
            StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
            FIELD32(arg0,0x2080) = 0;
            FIELD32(arg0,0x2084) = 4;
            FIELD32(arg0,0x2644) = 0;
            FIELD32(arg0,0x2784) = 0;
            FIELD32(arg0,0x64) = 1;
            FIELD32(arg0,0x1244) = 0;
            FIELD32(arg0,0x20CC) = 0;
            func_8001083C(arg0 + 0x32C8, 0x71);
            FIELD32(arg0,0x3424) = 0;
        }
        temp_r30 = STATE_SLOT(arg0,0x2080 + var_r24);
        switch (temp_r30) {                         /* irregular */
        case 0:
            if (((s32) FIELD32(arg0,0x2080) != 0) || ((s32) FIELD32(arg0,0x2084) != 0) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) == 0)) {
                if ((func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, (s32) var_r31_2) != 0) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 0, (s32) var_r31_2) != 0) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 3, (s32) var_r31_2) != 0) || (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 4, (s32) var_r31_2) != 0)) {
                    FIELD32(arg0,0x2644 + sp30) = 0;
                    FIELD32(arg0,0x2784 + sp2C) = 0;
                    FIELD32(arg0,0x64 + sp28) = 1;
                    STATE_BYTE(arg0,0x2080 + var_r24) = 1;
                    StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 4);
                }
            default:
block_108:
                temp_cr0_eq = (s32) var_r22 == 1;
                var_r17 += 0x2BC;
                var_r15 += 0x2BC;
                var_r20 += 0x2BC;
                spC += 0x2BC;
                var_r18 += 0x17;
                var_r19 += 0x740;
                var_r21 += 0x740;
                var_r14 += 0x8F0;
                var_r16 += 0x8F0;
                sp10 += 0x2BC;
                var_r24 += 4;
                var_r22 += 1;
                sp14 += 0x8F0;
                sp18 += 0x8F0;
                sp1C += 0x8F0;
                sp20 += 0x5C4;
                sp24 += 0x8F0;
                sp28 += 0x8F0;
                sp2C += 0x5C4;
                sp30 += 0xA0;
                if (temp_cr0_eq != 0) {
                    goto block_109;
                }
                goto loop_29;
            }
            StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
            return 4;
        case 1:
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 4, (s32) var_r31_2) != 0) {
                func_8001288C(var_r16, temp_r26, 0, 1);
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 3, (s32) var_r31_2) != 0) {
                func_80012988(sp24, temp_r26, 0, 1);
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
                STATE_BYTE(arg0,0x2080 + var_r24) = 0;
                FIELD32(arg0,0x2644 + (var_r22 * 0xA0)) = temp_r30;
                FIELD32(arg0,0x2784 + sp20) = temp_r30;
                *(arg0 + 0x64 + sp1C) = 0;
                if ((s32) var_r22 == 0) {
                    FIELD32(arg0,0x330C) = temp_r30;
                } else {
                    FIELD32(arg0,0x3398) = temp_r30;
                }
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 2);
                func_80012AD0(var_r14, 1);
                if (((s32) (*(u32 *)0x801A5BF0) != 0) && ((u8) (*(u8 *)(0x801A5B4D + (*(u8 *)(*(u32 *)(*(u32 *)0x801A5B44 + 0x518) + 0x56B + var_r18) * 6))) > 1U)) {
                    FIELD32(var_r21,0x44) = 1;
                    STATE_BYTE(arg0,0x2080 + var_r24) = 2;
                } else {
                    FIELD32(var_r21,0x44) = 0;
                    FIELD32(var_r20,0) = 1;
                    STATE_BYTE(arg0,0x2080 + var_r24) = 3;
                }
            }
            goto block_108;
        case 2:
            FIELD32(var_r21,0x724) = 1;
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 3, (s32) var_r31_2) != 0) {
                func_80012240(var_r21);
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 4, (s32) var_r31_2) != 0) {
                func_800122CC(arg0 + (var_r19 + 0x1200));
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
                *(var_r19 + sp8) = 0;
                temp_r30_2 = arg0 + (var_r19 + 0x1200);
                temp_r11 = (u8 *)FIELD32(arg0+var_r19,0x1270);
                CALL_V0(temp_r11,0x24,0x20,temp_r30_2);
                func_80012358(temp_r30_2);
                STATE_BYTE(arg0,0x2080 + var_r24) = 1;
                func_80012AD0(sp18, 0);
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
                func_80012358(arg0 + (var_r19 + 0x1200));
                FIELD32(arg0+var_r19+0x1200,0x724) = 0;
                FIELD32(var_r20,0) = 1;
                STATE_BYTE(arg0,0x2080 + var_r24) = 3;
            }
            goto block_108;
        case 3:
            if ((s32) var_r22 == 0) {
                FIELD32(arg0,0x330C) = 1;
            } else {
                FIELD32(arg0,0x3398) = 1;
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 3, (s32) var_r31_2) != 0) {
                temp_r11_2 = (*(u8 **)(*(u32 *)0x801A5B44 + 0x518)) + 0x564;
                temp_r9_4 = *(temp_r11_2 + var_r18);
                if ((s32) temp_r9_4 != 0) {
                    *(temp_r11_2 + var_r18) = temp_r9_4 - 1;
                    StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0);
                }
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 4, (s32) var_r31_2) != 0) {
                temp_r11_3 = (*(u8 **)(*(u32 *)0x801A5B44 + 0x518)) + 0x564;
                temp_r9_5 = *(temp_r11_3 + var_r18);
                if (temp_r9_5 <= 4U) {
                    *(temp_r11_3 + var_r18) = temp_r9_5 + 1;
                    StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0);
                }
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
                if (((s32) (*(u32 *)0x801A5BF0) != 0) && ((u8) (*(u8 *)(0x801A5B4D + (*(u8 *)(*(u32 *)(*(u32 *)0x801A5B44 + 0x518) + 0x56B + var_r18) * 6))) > 1U)) {
                    FIELD32(var_r20,0) = 0;
                    STATE_BYTE(arg0,0x2080 + var_r24) = 2;
                } else {
                    FIELD32(var_r20,0) = 0;
                    STATE_BYTE(arg0,0x2080 + var_r24) = 1;
                    func_80012AD0(sp14, 0);
                }
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 0x13);
                temp_cr0_eq_2 = (s32) var_r31_2 == (s32) var_r22;
                if (temp_cr0_eq_2 == 0) {
                    func_80011730(var_r15, 3);
                } else {
                    if ((s32) var_r22 == 0) {
                        func_80011730(arg0 + 0x2088, 1);
                    } else {
                        func_80011730(sp10, 2);
                    }
                }
                STATE_BYTE(arg0,0x2080 + var_r24) = 4;
            }
            goto block_108;
        case 4:
            if ((s32) var_r22 == 0) {
                FIELD32(arg0,0x330C) = (s32) var_r22;
            } else {
                FIELD32(arg0,0x3398) = 0;
            }
            temp_r11_4 = ((s32) var_r22 == 0);
            if ((s32) STATE_SLOT(arg0,0x2080 + (temp_r11_4 * 4)) == 0) {
                STATE_BYTE(arg0,0x2080 + var_r24) = 5;
                if (temp_r11_4 == 0) {
                    FIELD32(arg0,0x330C) = 1;
                    func_8001083C(arg0 + 0x32C8, 0x73);
                } else {
                    FIELD32(arg0,0x3398) = 1;
                    func_8001083C(arg0 + 0x3354, 0x73);
                }
            }
            if (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
                func_80011730(var_r17, 0);
                STATE_BYTE(arg0,0x2080 + var_r24) = 3;
            }
            goto block_108;
        case 5:
            if (((s32) STATE_SLOT(arg0,0x2080 + (((0 - var_r31_2) + var_r31_2 + ((var_r31_2)==0)) * 4)) == 0) && (func_8000650C((*(u32 *)(*(u32 *)0x801A5B44 + 0x4FC)), 2, (s32) var_r31_2) != 0)) {
                StartFeSound__6CAudioi((*(u32 *)(*(u32 *)0x801A5B44 + 0x2D894)), 1);
                func_80011730(spC, 0);
                STATE_BYTE(arg0,0x2080 + var_r24) = 3;
                func_8001083C(arg0 + 0x32C8, 0x71);
                func_8001083C(arg0 + 0x3354, 0x72);
            }
            goto block_108;
        }
    } else {
block_109:
        return 0xE;
    }
}

