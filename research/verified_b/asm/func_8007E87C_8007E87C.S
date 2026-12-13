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
.section .text.func_8007E87C,"ax"
.globl func_8007E87C
func_8007E87C:
    mflr r0
    stw r0, 4(r1)
    stwu r1, -8(r1)
    lis r5, -0x8000
    stw r4, 0x44(r5)
    li r0, 1
    stw r0, 0x40(r5)
    rlwinm. r4, r3, 0, 0x1d, 0x1d
    beq .L8007E8D0
    lis r6, -0x7ff9
    ori r6, r6, 0xea28
    lis r4, -0x8000
    ori r4, r4, 0x300
    lis r5, 0x6000
    stw r5, 0(r4)
    addi r5, r4, 4
    subf r6, r5, r6
    lis r5, 0x4800
    or r6, r6, r5
    stw r6, 4(r4)
    rlwinm r3, r3, 0, 0x1e, 0x1c
.L8007E8D0:
    lis r5, -0x8000
    ori r5, r5, 0x100
    li r6, 1
.L8007E8DC:
    and. r4, r3, r6
    beq .L8007E904
    lis r7, -0x7ff9
    ori r7, r7, 0xe4a0
    addi r8, r5, -4
    addi r9, r7, 0x54
.L8007E8F4:
    lwzu r4, 4(r7)
    stwu r4, 4(r8)
    cmplw r7, r9
    blt .L8007E8F4
.L8007E904:
    addi r5, r5, 0x100
    rlwinm. r6, r6, 1, 0, 0x1e
    bne .L8007E8DC
    lis r7, -0x7ff9
    ori r7, r7, 0xe4f4
    lis r8, -0x8000
    ori r8, r8, 0x6fc
    addi r9, r7, 0xb0
.L8007E924:
    lwzu r4, 4(r7)
    stwu r4, 4(r8)
    cmplw r7, r9
    blt .L8007E924
    lis r7, -0x8000
    ori r7, r7, 0x4fc
    lis r8, -0x7fe2
    ori r8, r8, 0xd224
    addi r9, r7, 0x104
.L8007E948:
    lwzu r4, 4(r7)
    stwu r4, 4(r8)
    cmplw r7, r9
    blt .L8007E948
    lis r3, 0x3860
    ori r3, r3, 4
    lis r4, -0x7fe2
    ori r4, r4, 0xd224
    addi r5, r4, 0x104
.L8007E96C:
    lwzu r6, 4(r4)
    cmplw r3, r6
    beq .L8007E9A4
    cmplw r4, r5
    blt .L8007E96C
    lis r3, -0x7fe8
    ori r3, r3, 0x3b7c
    lwz r4, 0x6d0(r31)
    cmpwi r4, 0
    bne .L8007E99C
    bl func_8008A9B4
    b func_80088400
.L8007E99C:
    bl func_8007DE68
    b func_80088400
.L8007E9A4:
    addi r4, r4, -4
    lis r6, 0x3860
    ori r6, r6, 6
    stwu r6, 4(r4)
    lis r3, -0x8000
    ori r3, r3, 0x700
    lwz r4, 0x5c(r3)
    lis r5, -0x7ff9
    ori r5, r5, 0xe4f8
    subf r5, r3, r5
    add r4, r4, r5
    stw r4, 0x5c(r3)
    lis r3, -0x8000
    ori r3, r3, 0x100
    li r4, 0x2000
    bl func_80089D20
    lis r3, -0x8000
    ori r3, r3, 0x100
    li r4, 0x2000
    bl func_80089DD8
    li r3, 0
    li r4, 0x2000
    bl func_80089DD8
    addi r1, r1, 8
    lwz r0, 4(r1)
    mtlr r0
    blr 
    mtspr 0x111, r31
    li r31, 4
    mtspr 0x112, r31
    lis r31, -0x7fe2
    ori r31, r31, 0x4b20
    b .L8007EA9C
    mtspr 0x111, r31
    mfspr r31, 0x1a
    mtspr 0x110, r31
    lis r31, -0x7ff9
    ori r31, r31, 0xea44
    mtspr 0x1a, r31
    rfi 
    mfcr r31
    mtspr 0x113, r31
    lis r31, -0x7fe2
    ori r31, r31, 0x4b20
    lwz r31, 0x6ec(r31)
    cmplwi r31, 0
    beq .L8007EA7C
    mfspr r31, 0x113
    mtcrf 0xff, r31
    lis r31, -0x7ff9
    ori r31, r31, 0xd198
    mtspr 0x1a, r31
    mfspr r31, 0x111
    rfi 
.L8007EA7C:
    mfspr r31, 0x113
    mtcrf 0xff, r31
    mfspr r31, 0x110
    mtspr 0x1a, r31
    li r31, 3
    mtspr 0x112, r31
    lis r31, -0x7fe2
    ori r31, r31, 0x4b20
.L8007EA9C:
    stw r0, 0(r31)
    stw r1, 8(r31)
    stw r2, 0x10(r31)
    stw r3, 0x18(r31)
    stw r4, 0x20(r31)
    stw r5, 0x28(r31)
    stw r6, 0x30(r31)
    stw r7, 0x38(r31)
    stw r8, 0x40(r31)
    stw r9, 0x48(r31)
    stw r10, 0x50(r31)
    stw r11, 0x58(r31)
    stw r12, 0x60(r31)
    stw r13, 0x68(r31)
    stw r14, 0x70(r31)
    stw r15, 0x78(r31)
    stw r16, 0x80(r31)
    stw r17, 0x88(r31)
    stw r18, 0x90(r31)
    stw r19, 0x98(r31)
    stw r20, 0xa0(r31)
    stw r21, 0xa8(r31)
    stw r22, 0xb0(r31)
    stw r23, 0xb8(r31)
    stw r24, 0xc0(r31)
    stw r25, 0xc8(r31)
    stw r26, 0xd0(r31)
    stw r27, 0xd8(r31)
    stw r28, 0xe0(r31)
    stw r29, 0xe8(r31)
    stw r30, 0xf0(r31)
    lis r1, -0x7fe2
    ori r1, r1, 0x4b00
    mflr r28
    mfcr r5
    stw r5, 0x360(r31)
    mfmsr r5
    stw r5, 0x368(r31)
    bl func_8007E290
    bl func_8007E0D0
    mfspr r4, 0x111
    mr r5, r28
    mfspr r6, 0x1a
    mfspr r7, 0x1b
    mfspr r8, 0x112
    b func_8007E67C
    lis r3, -0x7fe2
    ori r3, r3, 0x4b20
    lwz r3, 0x6d0(r3)
    blr 
