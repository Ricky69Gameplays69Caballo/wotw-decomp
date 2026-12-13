#define r0 0
#define r1 1
#define r2 2
#define r3 3
#define r4 4
#define r5 5
#define r6 6
#define r7 7
#define r8 8
#define r9 9
#define r10 10
#define r11 11
#define r12 12
#define r13 13
#define r14 14
#define r15 15
#define r16 16
#define r17 17
#define r18 18
#define r19 19
#define r20 20
#define r21 21
#define r22 22
#define r23 23
#define r24 24
#define r25 25
#define r26 26
#define r27 27
#define r28 28
#define r29 29
#define r30 30
#define r31 31
#define f0 0
#define f1 1
#define f2 2
#define f3 3
#define f4 4
#define f5 5
#define f6 6
#define f7 7
#define f8 8
#define f9 9
#define f10 10
#define f11 11
#define f12 12
#define f13 13
#define f14 14
#define f15 15
#define f16 16
#define f17 17
#define f18 18
#define f19 19
#define f20 20
#define f21 21
#define f22 22
#define f23 23
#define f24 24
#define f25 25
#define f26 26
#define f27 27
#define f28 28
#define f29 29
#define f30 30
#define f31 31
#define cr0 0
#define cr1 1
#define cr2 2
#define cr3 3
#define cr4 4
#define cr5 5
#define cr6 6
#define cr7 7
.section .text.func_800CD4C4,"ax"
.globl func_800CD4C4
func_800CD4C4:
    stwu r1, -0x90(r1)
    stmw r17, 8(r1)
    stfd f14, 0x58(r1)
    stfd f15, 0x60(r1)
    stfd f16, 0x68(r1)
    stfd f17, 0x70(r1)
    stfd f18, 0x78(r1)
    stfd f19, 0x80(r1)
    stfd f20, 0x88(r1)
    lis r31, -0x7fda
    lfs f6, -0x5280(r31)
    lis r31, -0x7fda
    lfs f9, -0x527c(r31)
    lis r31, -0x7fda
    lfd f5, -0x5278(r31)
    lfs f2, 0xf0(r4)
    lfs f11, 0x11c(r4)
    lfs f8, 0x118(r4)
    fmuls f3, f8, f9
    fsubs f4, f9, f3
    lis r30, 0x4330
    stw r30, 0x50(r1)
    li r5, 0
.L800CD520:
    slwi r31, r5, 3
    add r31, r31, r4
    lfs f19, 0xf4(r31)
    lfs f20, 0xf8(r31)
    slwi r31, r5, 2
    add r31, r31, r4
    lfs f7, 0x10c(r31)
    lwz r27, 0x124(r31)
    lwz r28, 0x130(r31)
    lwz r31, 0x120(r4)
    addi r22, r31, -1
    slwi r22, r22, 2
    add r22, r22, r27
    cmpwi cr7, r31, 0
    mulli r31, r5, 0x28
    addi r29, r4, 0x78
    add r29, r29, r31
    addi r30, r4, 0
    add r30, r30, r31
    lwz r21, 0(r29)
    lwz r20, 4(r29)
    lwz r19, 0x14(r29)
    lwz r18, 0x18(r29)
    lfs f15, 0x10(r29)
    lfs f16, 0x24(r29)
    lwz r26, 8(r29)
    lwz r25, 0x1c(r29)
    lwz r7, 0xc(r29)
    lwz r8, 0x20(r29)
    lwz r12, 0(r30)
    lwz r11, 4(r30)
    lwz r10, 0x14(r30)
    lwz r9, 0x18(r30)
    lfs f17, 0x10(r30)
    lfs f18, 0x24(r30)
    lwz r24, 8(r30)
    lwz r23, 0x1c(r30)
    lwz r17, 0xc(r30)
    lwz r6, 0x20(r30)
    lwz r30, 0(r3)
    xoris r30, r30, 0x8000
    stw r30, 0x54(r1)
    lfd f12, 0x50(r1)
    fsubs f12, f12, f5
    li r31, 0x9f
    mtctr r31
.L800CD5D8:
    fmr f13, f12
    beq cr7, .L800CD5F8
    lfs f13, 0(r28)
    addi r28, r28, 4
    cmpw r28, r22
    stfs f12, -4(r28)
    .long 0x40a20008   /* bne+ 0x800cd5f8 */
    mr r28, r27
.L800CD5F8:
    fmadds f8, f19, f15, f13
    lwzu r29, 4(r3)
    fmadds f9, f20, f16, f13
    stfsx f8, r7, r21
    addi r21, r21, 4
    stfsx f9, r8, r19
    lfsx f14, r7, r20
    addi r20, r20, 4
    lfsx f16, r8, r18
    cmpw r21, r26
    cmpw cr1, r20, r26
    addi r19, r19, 4
    addi r18, r18, 4
    fmr f15, f14
    cmpw cr5, r19, r25
    fadds f14, f14, f16
    cmpw cr6, r18, r25
    .long 0x40a20008   /* bne+ 0x800cd644 */
    li r21, 0
.L800CD644:
    xoris r29, r29, 0x8000
    fmadds f9, f2, f17, f14
    .long 0x40a60008   /* bne+ cr1, 0x800cd654 */
    li r20, 0
.L800CD654:
    stw r29, 0x54(r1)
    .long 0x40b60008   /* bne+ cr5, 0x800cd660 */
    li r19, 0
.L800CD660:
    stfsx f9, r17, r12
    fnmsubs f14, f2, f9, f17
    addi r12, r12, 4
    .long 0x40ba0008   /* bne+ cr6, 0x800cd674 */
    li r18, 0
.L800CD674:
    lfsx f17, r17, r11
    cmpw cr5, r12, r24
    addi r11, r11, 4
    cmpw cr6, r11, r24
    .long 0x40b60008   /* bne+ cr5, 0x800cd68c */
    li r12, 0
.L800CD68C:
    .long 0x40ba0008   /* bne+ cr6, 0x800cd694 */
    li r11, 0
.L800CD694:
    fmuls f14, f14, f6
    lfd f10, 0x50(r1)
    fmadds f14, f11, f7, f14
    fmadds f9, f2, f18, f14
    fmr f7, f14
    stfsx f9, r6, r10
    fnmsubs f14, f2, f9, f18
    fmuls f8, f4, f12
    lfsx f18, r6, r9
    addi r10, r10, 4
    addi r9, r9, 4
    fmadds f14, f3, f14, f8
    cmpw cr5, r10, r23
    cmpw cr6, r9, r23
    fctiwz f14, f14
    .long 0x40b60008   /* bne+ cr5, 0x800cd6d8 */
    li r10, 0
.L800CD6D8:
    .long 0x40ba0008   /* bne+ cr6, 0x800cd6e0 */
    li r9, 0
.L800CD6E0:
    li r31, -4
    fsubs f12, f10, f5
    stfiwx f14, r3, r31
    bdnz .L800CD5D8
    fmr f13, f12
    beq cr7, .L800CD710
    lfs f13, 0(r28)
    addi r28, r28, 4
    cmpw r28, r22
    stfs f12, -4(r28)
    .long 0x40a20008   /* bne+ 0x800cd710 */
    mr r28, r27
.L800CD710:
    fmadds f8, f19, f15, f13
    fmadds f9, f20, f16, f13
    stfsx f8, r7, r21
    addi r21, r21, 4
    stfsx f9, r8, r19
    lfsx f14, r7, r20
    addi r20, r20, 4
    lfsx f16, r8, r18
    cmpw r21, r26
    cmpw cr1, r20, r26
    addi r19, r19, 4
    addi r18, r18, 4
    fmr f15, f14
    cmpw cr5, r19, r25
    fadds f14, f14, f16
    cmpw cr6, r18, r25
    .long 0x40a20008   /* bne+ 0x800cd758 */
    li r21, 0
.L800CD758:
    fmadds f9, f2, f17, f14
    .long 0x40a60008   /* bne+ cr1, 0x800cd764 */
    li r20, 0
.L800CD764:
    .long 0x40b60008   /* bne+ cr5, 0x800cd76c */
    li r19, 0
.L800CD76C:
    stfsx f9, r17, r12
    fnmsubs f14, f2, f9, f17
    addi r12, r12, 4
    .long 0x40ba0008   /* bne+ cr6, 0x800cd780 */
    li r18, 0
.L800CD780:
    lfsx f17, r17, r11
    cmpw cr5, r12, r24
    addi r11, r11, 4
    cmpw cr6, r11, r24
    .long 0x40b60008   /* bne+ cr5, 0x800cd798 */
    li r12, 0
.L800CD798:
    .long 0x40ba0008   /* bne+ cr6, 0x800cd7a0 */
    li r11, 0
.L800CD7A0:
    fmuls f14, f14, f6
    fmadds f14, f11, f7, f14
    mulli r31, r5, 0x28
    fmadds f9, f2, f18, f14
    fmr f7, f14
    addi r29, r4, 0x78
    add r29, r29, r31
    stfsx f9, r6, r10
    fnmsubs f14, f2, f9, f18
    fmuls f8, f4, f12
    lfsx f18, r6, r9
    addi r10, r10, 4
    addi r9, r9, 4
    fmadds f14, f3, f14, f8
    cmpw cr5, r10, r23
    cmpw cr6, r9, r23
    fctiwz f14, f14
    .long 0x40b60008   /* bne+ cr5, 0x800cd7ec */
    li r10, 0
.L800CD7EC:
    .long 0x40ba0008   /* bne+ cr6, 0x800cd7f4 */
    li r9, 0
.L800CD7F4:
    addi r30, r4, 0
    add r30, r30, r31
    stfiwx f14, 0, r3
    stw r21, 0(r29)
    stw r20, 4(r29)
    stw r19, 0x14(r29)
    stw r18, 0x18(r29)
    addi r3, r3, 4
    stfs f15, 0x10(r29)
    stfs f16, 0x24(r29)
    slwi r31, r5, 2
    add r31, r31, r4
    addi r5, r5, 1
    stw r12, 0(r30)
    stw r11, 4(r30)
    stw r10, 0x14(r30)
    stw r9, 0x18(r30)
    cmpwi r5, 3
    stfs f17, 0x10(r30)
    stfs f18, 0x24(r30)
    stfs f7, 0x10c(r31)
    stw r28, 0x130(r31)
    bne .L800CD520
    lfd f14, 0x58(r1)
    lfd f15, 0x60(r1)
    lfd f16, 0x68(r1)
    lfd f17, 0x70(r1)
    lfd f18, 0x78(r1)
    lfd f19, 0x80(r1)
    lfd f20, 0x88(r1)
    lmw r17, 8(r1)
    addi r1, r1, 0x90
    blr 
