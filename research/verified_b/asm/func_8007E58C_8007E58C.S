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
.section .text.func_8007E58C,"ax"
.globl func_8007E58C
func_8007E58C:
    mflr r31
    stw r31, 0xde8(0)
    rfi 
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    lis r31, -0x7fe2
    ori r31, r31, 0x4b20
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
    mfcr r5
    stw r5, 0x360(r31)
    mfmsr r5
    stw r5, 0x368(r31)
    bl func_8007E290
    bl func_8007E0D0
    mfmsr r9
    xori r0, r9, 0x10
    mtmsr r0
    sync 
    lwz r4, 0xdf8(0)
    lwz r5, 0xdec(0)
    lwz r6, 0xdf4(0)
    lwz r7, 0xdf0(0)
    lwz r8, 0xde8(0)
    srwi r8, r8, 8
    mtmsr r9
    sync 
    lis r2, -0x7fd9
    ori r2, r2, 0x13a0
    lis r13, -0x7fda
    ori r13, r13, 0x13a0
    stw r4, 0xf8(r31)
    stw r5, 0x358(r31)
    stw r6, 0x370(r31)
    ori r7, r7, 0x600
    xori r7, r7, 0x600
    stw r7, 0x378(r31)
    stw r8, 0x580(r31)
    lis r4, -0x3400
    lhz r5, 0x4010(r4)
    stw r5, 0x6c8(r31)
    li r5, 0xff
    sth r5, 0x4010(r4)
    li r4, 0
    mtspr 0x3f5, r4
    cmpwi r8, 0xd
    bne .L8007E71C
    lwz r4, 0x6f0(r31)
    cmpwi r4, 0
    beq .L8007E6EC
    li r4, 0
    stw r4, 0x6f0(r31)
    lwz r4, 0x6f4(r31)
    stw r4, 0x450(r31)
    b func_8007DCB4
.L8007E6EC:
    lwz r4, 0x6c0(r31)
    cmpwi r4, 0
    beq .L8007E844
    lwz r4, 0x6c4(r31)
    add r5, r31, r4
    lwz r7, 0(r5)
    ori r7, r7, 0x600
    xori r7, r7, 0x600
    stw r7, 0(r5)
    li r4, 0
    stw r4, 0x6c0(r31)
    b .L8007E844
.L8007E71C:
    bl func_80080620
    lwz r8, 0x580(r31)
    cmpwi r8, 7
    bne .L8007E7EC
    lwz r4, 0x370(r31)
    lwz r3, 0(r4)
    cmpwi r3, 0x5f
    bgt .L8007E83C
    cmpwi r3, 0x50
    bge .L8007E83C
    cmpwi r3, 1
    bne .L8007E780
    li r5, 0x1e
    stw r5, 0x580(r31)
    addi r4, r4, 4
    stw r4, 0x370(r31)
    lis r3, -0x7fe8
    ori r3, r3, 0x3b65
    lwz r4, 0x6d0(r31)
    cmpwi r4, 0
    bne .L8007E778
    bl func_8008A9B4
    b .L8007E77C
.L8007E778:
    bl func_8007DE68
.L8007E77C:
    b .L8007E83C
.L8007E780:
    cmpwi r3, 4
    beq func_8007DE3C
    cmpwi r3, 3
    beq func_8007DD8C
    cmpwi r3, 2
    bne .L8007E7C0
    addi r4, r4, 4
    stw r4, 0x370(r31)
    lwz r0, 0x69c(r31)
    mtlr r0
    blrl 
    cmpwi r3, 0
    beq func_8007DCB4
    li r4, 1
    stw r4, 0x6bc(r31)
    b .L8007E844
.L8007E7C0:
    cmpwi r3, 0x10
    blt .L8007E83C
    cmpwi r3, 0x16
    ble .L8007E7E4
    lwz r4, 0x6cc(r31)
    cmpwi r4, 4
    bne .L8007E83C
    cmpwi r3, 0x1b
    bgt .L8007E83C
.L8007E7E4:
    andi. r3, r3, 0xf
    b func_8007F190
.L8007E7EC:
    cmpwi r8, 3
    bne .L8007E83C
    lwz r5, 0x440(r31)
    rlwinm. r5, r5, 0xa, 0x1f, 0x1f
    beq .L8007E83C
    bl func_8007EDF0
    cmpwi r3, 0
    beq .L8007E834
    lwz r3, 0x378(r31)
    ori r3, r3, 0x400
    stw r3, 0x378(r31)
    lwz r3, 0x450(r31)
    stw r3, 0x6f4(r31)
    li r3, 0
    stw r3, 0x450(r31)
    li r3, 1
    stw r3, 0x6f0(r31)
    b func_8007DCB4
.L8007E834:
    li r5, 0x1f
    stw r5, 0x580(r31)
.L8007E83C:
    li r4, 0
    stw r4, 0x6bc(r31)
.L8007E844:
    lis r5, -0x7fe8
    ori r5, r5, 0x3a30
    li r4, 1
    stw r4, 0(r5)
    lwz r4, 0x6bc(r31)
    cmpwi r4, 0
    bne func_8007D560
    lis r3, -0x7fe8
    ori r3, r3, 0x3b10
    li r4, 8
    lwz r0, 0x6a4(r31)
    mtlr r0
    blrl 
    b func_8007D560
    mflr r0
