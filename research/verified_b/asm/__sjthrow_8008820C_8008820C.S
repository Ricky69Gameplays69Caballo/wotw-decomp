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
.section .text.__sjthrow_8008820C,"ax"
.globl __sjthrow_8008820C
__sjthrow_8008820C:
    stwu r1, -0x738(r1)
    mflr r0
    mfcr r12
    stfd f14, 0x6a8(r1)
    stfd f15, 0x6b0(r1)
    stfd f16, 0x6b8(r1)
    stfd f17, 0x6c0(r1)
    stfd f18, 0x6c8(r1)
    stfd f19, 0x6d0(r1)
    stfd f20, 0x6d8(r1)
    stfd f21, 0x6e0(r1)
    stfd f22, 0x6e8(r1)
    stfd f23, 0x6f0(r1)
    stfd f24, 0x6f8(r1)
    stfd f25, 0x700(r1)
    stfd f26, 0x708(r1)
    stfd f27, 0x710(r1)
    stfd f28, 0x718(r1)
    stfd f29, 0x720(r1)
    stfd f30, 0x728(r1)
    stfd f31, 0x730(r1)
    stmw r14, 0x660(r1)
    stw r0, 0x73c(r1)
    stw r12, 0x65c(r1)
    mr r31, r1
    lis r9, -0x7fe8
    lwz r0, 0x43a4(r9)
    mtlr r0
    blrl 
    stw r3, 0x648(r31)
    addi r7, r3, 4
    stw r7, 0x64c(r31)
    lwz r9, 4(r3)
    addi r8, r9, 4
    stw r8, 0x650(r31)
    lwz r0, 4(r9)
    cmpwi r0, 0
    beq .L80088368
    addi r9, r31, 8
    li r0, 0
    stw r9, 0x654(r31)
    stw r0, 4(r9)
    lis r9, -0x7ff7
    lwz r7, 0x648(r31)
    addi r9, r9, -0x7d10
    lwz r10, 0x654(r31)
    lwz r0, 4(r7)
    lwz r8, 0x654(r31)
    addi r11, r10, 8
    stw r0, 8(r31)
    li r10, 0
    stw r8, 8(r8)
    stw r9, 4(r11)
    lwz r0, 0(r1)
    stw r1, 0xc(r11)
    stw r0, 8(r11)
    b .L800882F8
    li r10, 1
    addi r31, r31, -8
.L800882F8:
    cmpwi r10, 0
    bne .L80088364
    lwz r10, 0x654(r31)
    lwz r9, 0x64c(r31)
    stw r10, 0(r9)
    lwz r11, 0x650(r31)
    lwz r0, 0(r11)
    cmpwi r0, 0
    beq .L80088350
.L8008831C:
    lwz r7, 0x650(r31)
    li r4, 2
    lwz r9, 0(r7)
    lwz r11, 4(r9)
    lwz r3, 8(r9)
    mtlr r11
    lwz r0, 0(r9)
    stw r0, 0(r7)
    blrl 
    lwz r7, 0x650(r31)
    lwz r0, 0(r7)
    cmpwi r0, 0
    bne .L8008831C
.L80088350:
    lwz r8, 0x654(r31)
    lwz r9, 0x64c(r31)
    lwz r0, 0(r8)
    stw r0, 0(r9)
    b .L80088368
.L80088364:
    bl func_80088114
.L80088368:
    lwz r7, 0x648(r31)
    lwz r0, 8(r7)
    cmpwi r0, 0
    beq .L8008838C
    lwz r8, 0x64c(r31)
    lwz r9, 0(r8)
    lwz r0, 0(r9)
    cmpwi r0, 0
    bne .L80088390
.L8008838C:
    bl func_80088114
.L80088390:
    lwz r7, 0x64c(r31)
    lwz r9, 0(r7)
    lwz r0, 0(r9)
    addi r11, r9, 8
    stw r0, 0(r7)
    lwz r8, 4(r11)
    lwz r31, 8(r9)
    lwz r1, 0xc(r11)
    mtctr r8
    lwz r0, 8(r11)
    stw r0, 0(r1)
    bctr 
