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
.section .text.func_800ADFB8,"ax"
.globl func_800ADFB8
func_800ADFB8:
    stwu r1, -0x80(r1)
    mflr r0
    stmw r25, 0x64(r1)
    stw r0, 0x84(r1)
    mr r29, r3
    mr r26, r4
    stb r5, 8(r1)
    mr r28, r26
    bl func_80088140
    lwz r10, 4(r29)
    mr r31, r3
    lwz r0, 0xc(r29)
    mr r9, r31
    addi r11, r10, 1
    cmplw r11, r0
    bge .L800AE030
    li r9, 0
    addi r3, r28, 1
    stb r9, 1(r10)
    lwz r0, 4(r29)
    subf. r5, r28, r0
    beq .L800AE018
    mr r4, r28
    bl func_800C9264
.L800AE018:
    lbz r0, 8(r1)
    stb r0, 0(r28)
    lwz r9, 4(r29)
    addi r9, r9, 1
    stw r9, 4(r29)
    b .L800AE18C
.L800AE030:
    lwz r9, 0(r29)
    li r0, 1
    stw r0, 0x5c(r1)
    subf r11, r9, r10
    addi r0, r1, 0x5c
    addi r9, r1, 0x58
    stw r11, 0x58(r1)
    cmplwi r11, 1
    bge .L800AE058
    mr r9, r0
.L800AE058:
    lwz r0, 0(r9)
    add r0, r11, r0
    addic. r25, r0, 1
    beq .L800AE090
    cmplwi r25, 0x80
    ble .L800AE080
    mr r3, r25
    bl func_800C6F38
    mr r27, r3
    b .L800AE094
.L800AE080:
    mr r3, r25
    bl func_800AD198
    mr r27, r3
    b .L800AE094
.L800AE090:
    li r27, 0
.L800AE094:
    lwz r4, 0(r29)
    cmpw r26, r4
    beq .L800AE0B8
    subf r30, r4, r26
    mr r3, r27
    mr r5, r30
    bl func_800C9264
    add r3, r3, r30
    b .L800AE0BC
.L800AE0B8:
    mr r3, r27
.L800AE0BC:
    lwz r0, 4(r31)
    addi r7, r1, 0x10
    lwz r8, 0(r1)
    li r10, 0
    stw r0, 0x10(r1)
    lis r9, -0x7ff5
    stw r10, 4(r7)
    addi r9, r9, -0x1f00
    stw r7, 8(r7)
    mr r11, r31
    mr r0, r31
    stw r9, 0x1c(r1)
    stw r8, 0x20(r1)
    stw r1, 0x24(r1)
    mr r28, r3
    addi r11, r1, 8
    addi r9, r31, 4
    stw r7, 0(r9)
    cmpwi r3, 0
    lwz r9, 4(r31)
    lwz r0, 0(r9)
    stw r0, 4(r31)
    beq .L800AE120
    lbz r0, 0(r11)
    stb r0, 0(r3)
.L800AE120:
    lwz r30, 4(r29)
    addi r3, r3, 1
    cmpw r30, r26
    beq .L800AE148
    subf r30, r26, r30
    mr r4, r26
    mr r5, r30
    bl func_800C9264
    add r30, r3, r30
    b .L800AE14C
.L800AE148:
    mr r30, r3
.L800AE14C:
    li r0, 0
    stb r0, 0(r30)
    lwz r3, 0(r29)
    lwz r0, 0xc(r29)
    cmpwi r3, 0
    subf r4, r3, r0
    beq .L800AE17C
    cmplwi r4, 0x80
    ble .L800AE178
    bl func_800C6FC8
    b .L800AE17C
.L800AE178:
    bl func_800ACF24
.L800AE17C:
    add r0, r27, r25
    stw r30, 4(r29)
    stw r0, 0xc(r29)
    stw r27, 0(r29)
.L800AE18C:
    mr r3, r28
    lwz r0, 0x84(r1)
    mtlr r0
    lmw r25, 0x64(r1)
    addi r1, r1, 0x80
    blr 
