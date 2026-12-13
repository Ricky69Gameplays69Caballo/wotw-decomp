? StartFeSound__6CAudioi(s32, ?);                   /* extern */
s32 func_8000650C(s32, ?, s32);                     /* extern */
s32 func_800066C8(s32, ?);                          /* extern */
? func_8001083C(void *, ?);                         /* static */
? func_80011730(void *, ?);                         /* static */
? func_80012240(void *);                            /* static */
? func_800122CC(void *);                            /* static */
? func_80012358(void *);                            /* static */
? func_8001288C(void *, u8, ?, ?);                  /* static */
? func_80012988(void *, u8, ?, ?);                  /* static */
? func_80012AD0(void *, ?);                         /* static */
? func_80014408(void *);                            /* static */
? func_8001598C(void *, ?, ? *);                    /* static */
s32 func_80015994(void *);                          /* static */
extern ? g_pGameGlob;
extern ? lbl_801A5B48;

s32 func_80028768(void *arg0) {
    s32 sp30;
    s32 sp2C;
    s32 sp28;
    void *sp24;
    s32 sp20;
    s32 sp1C;
    void *sp18;
    void *sp14;
    void *sp10;
    void *spC;
    void *sp8;
    s32 *var_r20;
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
    void *temp_r11;
    void *temp_r11_2;
    void *temp_r11_3;
    void *temp_r27;
    void *temp_r30_2;
    void *temp_r9;
    void *temp_r9_2;
    void *temp_r9_3;
    void *var_r14;
    void *var_r15;
    void *var_r16;
    void *var_r17;
    void *var_r21;

    func_8001598C(g_pGameGlob.unk0->unk518, 1, &g_pGameGlob);
    func_80014408(arg0);
    if (((s32) arg0->unk2080 == 4) && ((s32) arg0->unk2084 == 4)) {
        arg0->unk3424 = 1;
        if ((func_8000650C((*(void **)0x801A5B44)->unk4FC, 0, 0) != 0) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 0, 1) != 0)) {
            StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
            (*(void **)0x801A5B44)->unk518->unk560 = 0;
            (*(void **)0x801A5B44)->unk518->unk577 = 0;
            return 0x10;
        }
        goto block_6;
    }
    arg0->unk3424 = 0;
block_6:
    var_r31 = 0;
    if ((s32) arg0->unk2084 == 5) {
        if ((s32) arg0->unk2080 == 4) {
            var_r31 = 1;
        } else {
            arg0->unk3424 = 0;
            arg0->unk330C = 1;
        }
    } else if (((s32) arg0->unk2080 != 0) && (func_800066C8(g_pGameGlob.unk0->unk4FC, 0) == 0)) {
        temp_r9 = arg0->unk1C;
        temp_r9->unk34(arg0 + temp_r9->unk30);
    }
    if ((s32) arg0->unk2080 == 5) {
        if ((s32) arg0->unk2084 == 4) {
            var_r31 = 1;
        } else {
            arg0->unk3398 = 1;
            arg0->unk3424 = 0;
        }
    } else if (((s32) arg0->unk2084 != 0) && (func_800066C8(g_pGameGlob.unk0->unk4FC, 1) == 0)) {
        temp_r9_2 = arg0->unk1C;
        temp_r9_2->unk34(arg0 + temp_r9_2->unk30);
    }
    if (var_r31 != 0) {
        arg0->unk3424 = 1;
        if ((s32) arg0->unk2080 == 5) {
            g_pGameGlob.unk0->unk518->unk560 = 0;
            g_pGameGlob.unk5B44->unk518->unk577 = 1;
        } else {
            g_pGameGlob.unk0->unk518->unk560 = 1;
            g_pGameGlob.unk5B44->unk518->unk577 = 0;
        }
        if (func_8000650C(g_pGameGlob.unk0->unk4FC, 0) != 0) {
            StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
            return 0x10;
        }
        goto block_27;
    }
block_27:
    if (func_80015994(g_pGameGlob.unk0->unk518) == 0) {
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
        if (((s32) arg0->unk2080 == 5) && ((var_r31_2 = 0, ((func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, 1) == 0) == 0)) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 0, 1) != 0))) {
            var_r31_2 = 1;
            StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
            arg0->unk2084 = 0;
            arg0->unk2080 = 4;
            arg0->unk26E4 = 0;
            arg0->unk2D48 = 0;
            arg0->unk954 = 1;
            arg0->unk1984 = 0;
            arg0->unk2388 = 0;
            func_8001083C(arg0 + 0x3354, 0x72);
            arg0->unk3424 = 0;
        }
        if (((s32) arg0->unk2084 == 5) && ((var_r31_2 = 1, ((func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, 0) == 0) == 0)) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 0, 0) != 0))) {
            var_r31_2 = 0;
            StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
            arg0->unk2080 = 0;
            arg0->unk2084 = 4;
            arg0->unk2644 = 0;
            arg0->unk2784 = 0;
            arg0->unk64 = 1;
            arg0->unk1244 = 0;
            arg0->unk20CC = 0;
            func_8001083C(arg0 + 0x32C8, 0x71);
            arg0->unk3424 = 0;
        }
        temp_r30 = *(var_r24 + temp_r27);
        switch (temp_r30) {                         /* irregular */
        case 0:
            if (((s32) arg0->unk2080 != 0) || ((s32) arg0->unk2084 != 0) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) == 0)) {
                if ((func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, (s32) var_r31_2) != 0) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 0, (s32) var_r31_2) != 0) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 3, (s32) var_r31_2) != 0) || (func_8000650C((*(void **)0x801A5B44)->unk4FC, 4, (s32) var_r31_2) != 0)) {
                    *(arg0 + 0x2644 + sp30) = 0;
                    *(arg0 + 0x2784 + sp2C) = 0;
                    *(arg0 + 0x64 + sp28) = 1;
                    *(var_r24 + temp_r27) = 1;
                    StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 4);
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
            StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
            return 4;
        case 1:
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 4, (s32) var_r31_2) != 0) {
                func_8001288C(var_r16, temp_r26, 0, 1);
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 3, (s32) var_r31_2) != 0) {
                func_80012988(sp24, temp_r26, 0, 1);
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
                *(temp_r27 + var_r24) = 0;
                *(arg0 + 0x2644 + (var_r22 * 0xA0)) = temp_r30;
                *(arg0 + 0x2784 + sp20) = temp_r30;
                *(arg0 + 0x64 + sp1C) = 0;
                if ((s32) var_r22 == 0) {
                    arg0->unk330C = temp_r30;
                } else {
                    arg0->unk3398 = temp_r30;
                }
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 2);
                func_80012AD0(var_r14, 1);
                if (((s32) lbl_801A5B48.unkA8 != 0) && ((u8) *(&lbl_801A5B48 + 5 + (*((*(void **)0x801A5B44)->unk518 + 0x56B + var_r18) * 6)) > 1U)) {
                    var_r21->unk44 = 1;
                    *(var_r24 + temp_r27) = 2;
                } else {
                    var_r21->unk44 = 0;
                    *var_r20 = 1;
                    *(var_r24 + temp_r27) = 3;
                }
            }
            goto block_108;
        case 2:
            var_r21->unk724 = 1;
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 3, (s32) var_r31_2) != 0) {
                func_80012240(var_r21);
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 4, (s32) var_r31_2) != 0) {
                func_800122CC(arg0 + (var_r19 + 0x1200));
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
                *(var_r19 + sp8) = 0;
                temp_r30_2 = arg0 + (var_r19 + 0x1200);
                temp_r11 = (var_r19 + arg0)->unk1270;
                temp_r11->unk24(temp_r30_2 + temp_r11->unk20);
                func_80012358(temp_r30_2);
                *(temp_r27 + var_r24) = 1;
                func_80012AD0(sp18, 0);
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
                func_80012358(arg0 + (var_r19 + 0x1200));
                (var_r19 + arg0 + 0x1200)->unk724 = 0;
                *var_r20 = 1;
                *(temp_r27 + var_r24) = 3;
            }
            goto block_108;
        case 3:
            M2C_ERROR(/* unknown instruction: mfcr $r30 */);
            if ((s32) var_r22 == 0) {
                arg0->unk330C = 1;
            } else {
                arg0->unk3398 = 1;
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 3, (s32) var_r31_2) != 0) {
                temp_r11_2 = (*(void **)0x801A5B44)->unk518 + 0x564;
                temp_r9_4 = *(temp_r11_2 + var_r18);
                if ((s32) temp_r9_4 != 0) {
                    *(temp_r11_2 + var_r18) = temp_r9_4 - 1;
                    StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0);
                }
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 4, (s32) var_r31_2) != 0) {
                temp_r11_3 = (*(void **)0x801A5B44)->unk518 + 0x564;
                temp_r9_5 = *(temp_r11_3 + var_r18);
                if (temp_r9_5 <= 4U) {
                    *(temp_r11_3 + var_r18) = temp_r9_5 + 1;
                    StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0);
                }
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
                if (((s32) lbl_801A5B48.unkA8 != 0) && ((u8) *(&lbl_801A5B48 + 5 + (*((*(void **)0x801A5B44)->unk518 + 0x56B + var_r18) * 6)) > 1U)) {
                    *var_r20 = 0;
                    *(var_r24 + temp_r27) = 2;
                } else {
                    *var_r20 = 0;
                    *(var_r24 + temp_r27) = 1;
                    func_80012AD0(sp14, 0);
                }
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 1, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 0x13);
                temp_cr0_eq_2 = (s32) var_r31_2 == (s32) var_r22;
                if (temp_cr0_eq_2 == 0) {
                    func_80011730(var_r15, 3);
                } else {
                    M2C_ERROR(/* unknown instruction: mtcrf 0x80, $r30 */);
                    if (temp_cr0_eq_2 != 0) {
                        func_80011730(arg0 + 0x2088, 1);
                    } else {
                        func_80011730(sp10, 2);
                    }
                }
                *(var_r24 + temp_r27) = 4;
            }
            goto block_108;
        case 4:
            M2C_ERROR(/* unknown instruction: mfcr $r30 */);
            if ((s32) var_r22 == 0) {
                arg0->unk330C = (s32) var_r22;
            } else {
                arg0->unk3398 = 0;
            }
            M2C_ERROR(/* unknown instruction: mtcrf 0x1, $r30 */);
            temp_r11_4 = ((u32) M2C_ERROR(/* unknown instruction: mfcr $r11 */) >> 1U) & 1;
            if ((s32) *(temp_r27 + (temp_r11_4 * 4)) == 0) {
                *(var_r24 + temp_r27) = 5;
                if (temp_r11_4 == 0) {
                    arg0->unk330C = 1;
                    func_8001083C(arg0 + 0x32C8, 0x73);
                } else {
                    arg0->unk3398 = 1;
                    func_8001083C(arg0 + 0x3354, 0x73);
                }
            }
            if (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) != 0) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
                func_80011730(var_r17, 0);
                *(var_r24 + temp_r27) = 3;
            }
            goto block_108;
        case 5:
            if (((s32) *(temp_r27 + (((0 - var_r31_2) + var_r31_2 + M2C_CARRY) * 4)) == 0) && (func_8000650C((*(void **)0x801A5B44)->unk4FC, 2, (s32) var_r31_2) != 0)) {
                StartFeSound__6CAudioi((*(void **)0x801A5B44)->unk2D894, 1);
                func_80011730(spC, 0);
                *(temp_r27 + var_r24) = 3;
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
