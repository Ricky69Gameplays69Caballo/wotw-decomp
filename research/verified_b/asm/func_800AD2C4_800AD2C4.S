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
.section .text.func_800AD2C4,"ax"
.globl func_800AD2C4
func_800AD2C4:
    stwu r1, -0x1b0(r1)
    mflr r0
    mfcr r12
    stfd f14, 0x120(r1)
    stfd f15, 0x128(r1)
    stfd f16, 0x130(r1)
    stfd f17, 0x138(r1)
    stfd f18, 0x140(r1)
    stfd f19, 0x148(r1)
    stfd f20, 0x150(r1)
    stfd f21, 0x158(r1)
    stfd f22, 0x160(r1)
    stfd f23, 0x168(r1)
    stfd f24, 0x170(r1)
    stfd f25, 0x178(r1)
    stfd f26, 0x180(r1)
    stfd f27, 0x188(r1)
    stfd f28, 0x190(r1)
    stfd f29, 0x198(r1)
    stfd f30, 0x1a0(r1)
    stfd f31, 0x1a8(r1)
    stmw r14, 0xd8(r1)
    stw r0, 0x1b4(r1)
    stw r12, 0xd4(r1)
    mr r31, r1
    stw r3, 0xb0(r31)
    stw r4, 0xb4(r31)
    bl func_80088140
    stw r3, 0xc4(r31)
    addi r10, r31, 8
    lwz r9, 0xb0(r31)
    mr r12, r10
    lwz r7, 0xc4(r31)
    addi r0, r31, 0x10
    addi r4, r9, 8
    addi r6, r31, 0x20
    lwz r8, 4(r7)
    lis r9, -0x7ff5
    addi r9, r9, -0x1e5c
    addi r5, r7, 4
    lwz r11, 4(r8)
    li r3, 0
    stw r10, 0x18(r31)
    stw r9, 0x14(r31)
    stw r11, 0x10(r31)
    li r9, 0
    lwz r10, 0xb0(r31)
    lis r11, -0x7ff5
    stw r0, 4(r8)
    addi r11, r11, -0x2c40
    stw r9, 4(r10)
    stw r9, 0(r10)
    lwz r8, 0xc4(r31)
    lwz r7, 0(r1)
    lwz r9, 4(r8)
    mr r0, r8
    mr r10, r0
    stw r9, 0x20(r31)
    stw r3, 4(r6)
    stw r6, 8(r6)
    stw r11, 0x2c(r31)
    stw r7, 0x30(r31)
    stw r1, 0x34(r31)
    stw r6, 0(r5)
    li r10, 0
    lis r11, -0x7ff5
    lwz r8, 0xc4(r31)
    addi r11, r11, -0x2bfc
    stw r3, 4(r4)
    lwz r7, 0xc4(r31)
    lwz r9, 4(r7)
    lwz r0, 0(r9)
    stwu r0, 4(r8)
    stw r0, 0x50(r31)
    lwz r9, 0(r1)
    stw r10, 0x34(r6)
    stw r6, 0x58(r31)
    stw r11, 0x5c(r31)
    stw r9, 0x60(r31)
    stw r1, 0x64(r31)
    lwz r7, 0xc4(r31)
    addi r0, r31, 0x50
    stw r0, 0(r8)
    li r8, 0
    lwz r10, 0xc4(r31)
    lwz r9, 4(r10)
    lwz r11, 0(r9)
    stwu r11, 4(r7)
    lwz r9, 4(r11)
    lwz r0, 0(r9)
    stw r0, 4(r11)
    lwz r10, 4(r10)
    lis r11, -0x7ff5
    lwz r0, 0(r1)
    addi r9, r31, 0x88
    stw r10, 0x80(r31)
    addi r11, r11, -0x2b9c
    stw r8, 0x84(r31)
    stw r7, 0xc8(r31)
    stw r12, 0x88(r31)
    stw r11, 4(r9)
    stw r0, 8(r9)
    stw r1, 0xc(r9)
    b .L800AD46C
    addi r31, r31, -8
    b .L800AD4F4
.L800AD46C:
    addi r0, r31, 0x80
    lwz r3, 0xb0(r31)
    stw r0, 0(r7)
    lwz r7, 0xb4(r31)
    lwz r11, 0xb4(r31)
    lwz r11, 4(r11)
    stw r11, 0xbc(r31)
    lwz r7, 0(r7)
    subf r9, r7, r11
    stw r7, 0xb8(r31)
    stw r9, 0xc0(r31)
    addi r4, r9, 1
    bl func_800AD25C
    lwz r0, 0xbc(r31)
    lwz r7, 0xb8(r31)
    lwz r9, 0xb0(r31)
    cmpw r0, r7
    lwz r3, 0(r9)
    beq .L800AD4CC
    lwz r5, 0xc0(r31)
    mr r4, r7
    bl func_800C9264
    lwz r7, 0xc0(r31)
    add r3, r3, r7
.L800AD4CC:
    lwz r9, 0xb0(r31)
    li r0, 0
    stw r3, 4(r9)
    stb r0, 0(r3)
    lwz r10, 0xc4(r31)
    lwz r9, 4(r10)
    lwz r0, 0(r9)
    lwz r3, 0xb0(r31)
    stw r0, 4(r10)
    b .L800AD588
.L800AD4F4:
    lwz r11, 0xc4(r31)
    li r10, 0
    lwz r7, 0(r1)
    addi r8, r31, 8
    lwz r0, 4(r11)
    addi r9, r31, 0xa0
    lis r11, -0x7ff5
    stw r10, 0x9c(r31)
    stw r0, 0x98(r31)
    addi r11, r11, -0x2ad0
    stw r8, 0xa0(r31)
    stw r11, 4(r9)
    stw r7, 8(r9)
    stw r1, 0xc(r9)
    b .L800AD538
    addi r31, r31, -8
    b .L800AD584
.L800AD538:
    lwz r7, 0xc8(r31)
    addi r0, r31, 0x98
    lwz r9, 0xb0(r31)
    stw r0, 0(r7)
    lwz r3, 0(r9)
    lwz r0, 0xc(r9)
    cmpwi r3, 0
    subf r4, r3, r0
    beq .L800AD570
    cmplwi r4, 0x80
    ble .L800AD56C
    bl func_800C6FC8
    b .L800AD570
.L800AD56C:
    bl func_800ACF24
.L800AD570:
    lwz r7, 0xc4(r31)
    lwz r9, 4(r7)
    lwz r0, 0(r9)
    stw r0, 4(r7)
    bl func_8008820C
.L800AD584:
    bl func_80088114
.L800AD588:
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
