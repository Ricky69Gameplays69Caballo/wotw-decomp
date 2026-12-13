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
.section .text.func_800ADBC4,"ax"
.globl func_800ADBC4
func_800ADBC4:
    stwu r1, -0x190(r1)
    mflr r0
    mfcr r12
    stfd f14, 0x100(r1)
    stfd f15, 0x108(r1)
    stfd f16, 0x110(r1)
    stfd f17, 0x118(r1)
    stfd f18, 0x120(r1)
    stfd f19, 0x128(r1)
    stfd f20, 0x130(r1)
    stfd f21, 0x138(r1)
    stfd f22, 0x140(r1)
    stfd f23, 0x148(r1)
    stfd f24, 0x150(r1)
    stfd f25, 0x158(r1)
    stfd f26, 0x160(r1)
    stfd f27, 0x168(r1)
    stfd f28, 0x170(r1)
    stfd f29, 0x178(r1)
    stfd f30, 0x180(r1)
    stfd f31, 0x188(r1)
    stmw r14, 0xb8(r1)
    stw r0, 0x194(r1)
    stw r12, 0xb4(r1)
    mr r31, r1
    stw r3, 0x98(r31)
    stw r4, 0x9c(r31)
    bl func_80088140
    stw r3, 0xa8(r31)
    li r0, 0
    lwz r8, 0x98(r31)
    addi r7, r31, 8
    lwz r9, 0xa8(r31)
    li r3, 0
    stw r0, 4(r8)
    addi r4, r8, 8
    stw r0, 0(r8)
    addi r5, r9, 4
    lis r9, -0x7ff5
    lwz r8, 0(r1)
    lwz r11, 0xa8(r31)
    addi r9, r9, -0x236c
    mr r6, r7
    lwz r0, 4(r11)
    mr r10, r11
    stw r9, 0x14(r31)
    mr r9, r10
    stw r0, 8(r31)
    stw r8, 0x18(r31)
    stw r3, 0xc(r31)
    stw r7, 0x10(r31)
    stw r1, 0x1c(r31)
    stw r6, 0(r5)
    lis r11, -0x7ff5
    addi r11, r11, -0x2328
    li r10, 0
    lwz r7, 0xa8(r31)
    stw r3, 4(r4)
    lwz r8, 0xa8(r31)
    lwz r9, 4(r8)
    lwz r0, 0(r9)
    stwu r0, 4(r7)
    stw r0, 0x38(r31)
    lwz r9, 0(r1)
    stw r10, 0x3c(r31)
    stw r11, 0x44(r31)
    stw r9, 0x48(r31)
    stw r6, 0x40(r31)
    stw r1, 0x4c(r31)
    addi r0, r31, 0x38
    lwz r8, 0xa8(r31)
    stw r0, 0(r7)
    lwz r11, 0xa8(r31)
    lwz r9, 4(r11)
    lwz r0, 0(r9)
    stwu r0, 4(r8)
    stw r0, 0x68(r31)
    li r10, 0
    lis r11, -0x7ff5
    lwz r0, 0(r1)
    addi r9, r31, 0x70
    stw r10, 0x6c(r31)
    addi r11, r11, -0x22d8
    stw r6, 0x70(r31)
    stw r8, 0xac(r31)
    stw r11, 4(r9)
    stw r0, 8(r9)
    stw r1, 0xc(r9)
    b .L800ADD30
    addi r31, r31, -8
    b .L800ADDB4
.L800ADD30:
    addi r0, r31, 0x68
    lwz r3, 0x9c(r31)
    stw r0, 0(r8)
    bl func_80082B58
    lwz r0, 0x9c(r31)
    add r3, r0, r3
    subf r8, r0, r3
    stw r3, 0xa0(r31)
    lwz r3, 0x98(r31)
    addi r4, r8, 1
    stw r8, 0xa4(r31)
    bl func_800AD25C
    lwz r0, 0xa0(r31)
    lwz r8, 0x9c(r31)
    lwz r9, 0x98(r31)
    cmpw r0, r8
    lwz r3, 0(r9)
    beq .L800ADD8C
    lwz r5, 0xa4(r31)
    mr r4, r8
    bl func_800C9264
    lwz r8, 0xa4(r31)
    add r3, r3, r8
.L800ADD8C:
    lwz r9, 0x98(r31)
    li r0, 0
    stw r3, 4(r9)
    stb r0, 0(r3)
    lwz r11, 0xa8(r31)
    lwz r9, 4(r11)
    lwz r0, 0(r9)
    lwz r3, 0x98(r31)
    stw r0, 4(r11)
    b .L800ADE48
.L800ADDB4:
    lwz r8, 0xa8(r31)
    li r10, 0
    lwz r7, 0(r1)
    lis r11, -0x7ff5
    lwz r0, 4(r8)
    addi r9, r31, 0x88
    addi r8, r31, 8
    stw r10, 0x84(r31)
    stw r0, 0x80(r31)
    addi r11, r11, -0x2210
    stw r8, 0x88(r31)
    stw r11, 4(r9)
    stw r7, 8(r9)
    stw r1, 0xc(r9)
    b .L800ADDF8
    addi r31, r31, -8
    b .L800ADE44
.L800ADDF8:
    lwz r9, 0xac(r31)
    addi r0, r31, 0x80
    lwz r11, 0x98(r31)
    stw r0, 0(r9)
    lwz r3, 0(r11)
    lwz r0, 0xc(r11)
    cmpwi r3, 0
    subf r4, r3, r0
    beq .L800ADE30
    cmplwi r4, 0x80
    ble .L800ADE2C
    bl func_800C6FC8
    b .L800ADE30
.L800ADE2C:
    bl func_800ACF24
.L800ADE30:
    lwz r8, 0xa8(r31)
    lwz r9, 4(r8)
    lwz r0, 0(r9)
    stw r0, 4(r8)
    bl func_8008820C
.L800ADE44:
    bl func_80088114
.L800ADE48:
    lwz r11, 0(r1)
    lwz r0, 4(r11)
    lwz r12, -0xdc(r11)
    mtlr r0
    lmw r14, -0xd8(r11)
    lfd f14, -0x90(r11)
    lfd f15, -0x88(r11)
    lfd f16, -0x80(r11)
    lfd f17, -0x78(r11)
    lfd f18, -0x70(r11)
    lfd f19, -0x68(r11)
    lfd f20, -0x60(r11)
    lfd f21, -0x58(r11)
    lfd f22, -0x50(r11)
    lfd f23, -0x48(r11)
    lfd f24, -0x40(r11)
    lfd f25, -0x38(r11)
    lfd f26, -0x30(r11)
    lfd f27, -0x28(r11)
    lfd f28, -0x20(r11)
    lfd f29, -0x18(r11)
    lfd f30, -0x10(r11)
    lfd f31, -8(r11)
    mtcrf 0x38, r12
    mr r1, r11
    blr 
