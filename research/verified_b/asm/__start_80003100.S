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
.section .text.__start,"ax"
.globl __start
__start:
    lis r1, -0x7fd9
    ori r1, r1, 0xafc0
    lis r2, -0x7fd9
    ori r2, r2, 0x13a0
    lis r13, -0x7fda
    ori r13, r13, 0x13a0
    bl func_80003300
    bl func_80003334
    bl func_80003468
    li r0, -1
    stwu r1, -8(r1)
    stw r0, 4(r1)
    stw r0, 0(r1)
    lis r3, -0x7fe7
    ori r3, r3, 0x2480
    li r4, 0
    lis r5, -0x7fdb
    ori r5, r5, 0x9390
    subf r5, r3, r5
    bl func_80082874
    lis r3, -0x7fdb
    ori r3, r3, 0x99a0
    li r4, 0
    lis r5, -0x7fdb
    ori r5, r5, 0x9f74
    subf r5, r3, r5
    bl func_80082874
    li r4, 0
    lis r5, -0x8000
    stw r4, 0x44(r5)
    li r29, 0
    lis r6, -0x8000
    ori r6, r6, 0xf4
    lwz r6, 0(r6)
    cmpwi r6, 0
    beq .L800031A4
    lwz r3, 0xc(r6)
    cmplwi r3, 2
    blt .L800031A4
    bl func_8007D2FC
    li r29, 1
.L800031A4:
    bl func_80003254
    mr r30, r3
    mr r31, r4
    bl func_80092810
    bl func_80088788
    lis r4, -0x8000
    lhz r3, 0x30e6(r4)
    andi. r4, r3, 0x8000
    beq .L800031D4
    andi. r3, r3, 0x7fff
    cmplwi r3, 1
    bne .L800031D8
.L800031D4:
    bl func_800032C0
.L800031D8:
    bl func_80003464
    mr r3, r30
    mr r4, r31
    bl func_80003464
    bl func_8008E8CC
    cmpwi r29, 0
    beq .L80003244
    lis r3, -0x7fe8
    ori r3, r3, 0x3a00
    lis r4, -0x7fe8
    ori r4, r4, 0x3a24
    lwz r4, 0(r4)
    bl func_8008A9B4
    lis r3, -0x7fe8
    ori r3, r3, 0x39e0
    bl func_8008A9B4
    mfmsr r5
    ori r4, r5, 0x8000
    xori r4, r4, 0x8000
    mtmsr r4
    sync 
    ori r5, r5, 0x200
    mtspr 0x1b, r5
    lis r4, -0x8000
    ori r4, r4, 0x3244
    mtspr 0x1a, r4
    rfi 
.L80003244:
    mr r3, r30
    mr r4, r31
    bl func_8000F110
    b func_8008272C
