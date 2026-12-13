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
.section .text.func_8007EDF0,"ax"
.globl func_8007EDF0
func_8007EDF0:
    mflr r30
    lbz r3, 0x4e4(r31)
    cmpwi r3, 0
    beq .L8007F17C
    xori r3, r3, 0xff
    lwz r4, 0x370(r31)
    lwz r4, 0(r4)
    srwi r5, r4, 0x1a
    rlwinm r6, r4, 0x1f, 0x16, 0x1f
    lwz r11, 0x438(r31)
    lwz r8, 0x450(r31)
    rlwinm r8, r8, 0, 0, 0x1c
    subf r7, r8, r11
    rlwinm. r9, r4, 0x10, 0x1b, 0x1f
    bne .L8007EE34
    li r9, 0
    b .L8007EE3C
.L8007EE34:
    slwi r9, r9, 3
    lwzx r9, r9, r31
.L8007EE3C:
    rlwinm r10, r4, 0x15, 0x1b, 0x1f
    slwi r10, r10, 3
    lwzx r10, r10, r31
    cmpwi r5, 4
    beq .L8007EF70
    cmpwi r5, 0x1f
    beq .L8007EFB8
    extsh r8, r4
    add r8, r8, r9
    cmpwi r5, 0x22
    beq .L8007F140
    cmpwi r5, 0x23
    beq .L8007F140
    cmpwi r5, 0x26
    beq .L8007F140
    cmpwi r5, 0x27
    beq .L8007F140
    cmpwi r5, 0x2a
    beq .L8007F148
    cmpwi r5, 0x2b
    beq .L8007F148
    cmpwi r5, 0x28
    beq .L8007F148
    cmpwi r5, 0x29
    beq .L8007F148
    cmpwi r5, 0x2c
    beq .L8007F148
    cmpwi r5, 0x2d
    beq .L8007F148
    cmpwi r5, 0x20
    beq .L8007F150
    cmpwi r5, 0x21
    beq .L8007F150
    cmpwi r5, 0x24
    beq .L8007F150
    cmpwi r5, 0x25
    beq .L8007F150
    cmpwi r5, 0x30
    beq .L8007F150
    cmpwi r5, 0x31
    beq .L8007F150
    cmpwi r5, 0x34
    beq .L8007F150
    cmpwi r5, 0x35
    beq .L8007F150
    cmpwi r5, 0x32
    beq .L8007F158
    cmpwi r5, 0x33
    beq .L8007F158
    cmpwi r5, 0x36
    beq .L8007F158
    cmpwi r5, 0x37
    beq .L8007F158
    cmpwi r5, 0x2e
    beq .L8007F114
    cmpwi r5, 0x2f
    beq .L8007F114
    slwi r8, r4, 0x14
    srawi r8, r8, 0x14
    add r8, r8, r9
    rlwinm r9, r4, 0x14, 0x1d, 0x1f
    slwi r9, r9, 3
    addi r9, r9, 0x208
    lwzx r9, r9, r31
    rlwinm r10, r9, 0x10, 0x1d, 0x1f
    bl func_8007EDB8
    cmpwi r5, 0x38
    beq .L8007F15C
    cmpwi r5, 0x39
    beq .L8007F15C
    clrlwi r11, r9, 0x1d
    bl func_8007EDB8
    cmpwi r5, 0x3c
    beq .L8007F15C
    cmpwi r5, 0x3d
    beq .L8007F15C
    b .L8007F17C
.L8007EF70:
    add r8, r9, r10
    rlwinm r9, r4, 0x14, 0x1d, 0x1f
    slwi r9, r9, 3
    addi r9, r9, 0x208
    lwzx r9, r9, r31
    rlwinm r10, r9, 0x10, 0x1d, 0x1f
    bl func_8007EDB8
    cmpwi r6, 6
    beq .L8007F15C
    cmpwi r6, 0x26
    beq .L8007F15C
    clrlwi r11, r9, 0x1d
    bl func_8007EDB8
    cmpwi r6, 7
    beq .L8007F15C
    cmpwi r6, 0x27
    beq .L8007F15C
    b .L8007F17C
.L8007EFB8:
    add r8, r9, r10
    cmpwi r6, 0x77
    beq .L8007F140
    cmpwi r6, 0x57
    beq .L8007F140
    cmpwi r6, 0xf7
    beq .L8007F140
    cmpwi r6, 0xd7
    beq .L8007F140
    cmpwi r6, 0x177
    beq .L8007F148
    cmpwi r6, 0x157
    beq .L8007F148
    cmpwi r6, 0x137
    beq .L8007F148
    cmpwi r6, 0x117
    beq .L8007F148
    cmpwi r6, 0x1b7
    beq .L8007F148
    cmpwi r6, 0x197
    beq .L8007F148
    cmpwi r6, 0x316
    beq .L8007F148
    cmpwi r6, 0x396
    beq .L8007F148
    cmpwi r6, 0x37
    beq .L8007F150
    cmpwi r6, 0x17
    beq .L8007F150
    cmpwi r6, 0xb7
    beq .L8007F150
    cmpwi r6, 0x97
    beq .L8007F150
    cmpwi r6, 0x216
    beq .L8007F150
    cmpwi r6, 0x296
    beq .L8007F150
    cmpwi r6, 0x237
    beq .L8007F150
    cmpwi r6, 0x217
    beq .L8007F150
    cmpwi r6, 0x2b7
    beq .L8007F150
    cmpwi r6, 0x297
    beq .L8007F150
    cmpwi r6, 0x3d7
    beq .L8007F150
    cmpwi r6, 0x14
    beq .L8007F150
    cmpwi r6, 0x96
    beq .L8007F150
    cmpwi r6, 0x277
    beq .L8007F158
    cmpwi r6, 0x257
    beq .L8007F158
    cmpwi r6, 0x2f7
    beq .L8007F158
    cmpwi r6, 0x2d7
    beq .L8007F158
    cmpwi r6, 0x215
    beq .L8007F0DC
    cmpwi r6, 0x295
    beq .L8007F0DC
    mr r8, r9
    cmpwi r6, 0x255
    beq .L8007F0CC
    cmpwi r6, 0x2d5
    beq .L8007F0CC
    b .L8007F17C
.L8007F0CC:
    rlwinm. r4, r4, 0x15, 0x1b, 0x1f
    bne .L8007F0E4
    li r4, 0x20
    b .L8007F0E4
.L8007F0DC:
    lwz r4, 0x348(r31)
    clrlwi r5, r4, 0x19
.L8007F0E4:
    subf. r5, r8, r11
    beq .L8007F0F4
    subf r4, r5, r4
    mr r8, r11
.L8007F0F4:
    li r12, 0xff
    cmpwi r4, 8
    bge .L8007F15C
    li r5, 8
    subf r4, r4, r5
    slw r12, r12, r4
    andi. r12, r12, 0xff
    b .L8007F15C
.L8007F114:
    subf. r5, r8, r11
    beq .L8007F158
    mr r8, r11
    rlwinm r6, r4, 0xb, 0x1b, 0x1f
    li r4, 0x20
    subf r4, r6, r4
    slwi r4, r4, 2
    subf r4, r5, r4
    cmpwi r4, 4
    beq .L8007F150
    b .L8007F158
.L8007F140:
    li r12, 0x80
    b .L8007F15C
.L8007F148:
    li r12, 0xc0
    b .L8007F15C
.L8007F150:
    li r12, 0xf0
    b .L8007F15C
.L8007F158:
    li r12, 0xff
.L8007F15C:
    subf r8, r8, r11
    slw r4, r12, r8
    srw r4, r4, r7
    and. r3, r3, r4
    bne .L8007F17C
    li r3, 1
    mtlr r30
    blr 
.L8007F17C:
    li r3, 0
    mtlr r30
    blr 
    .byte 0x00, 0x00, 0x00, 0x00
    .byte 0x00, 0x00, 0x00, 0x00
    cmpwi r3, 7
    bge .L8007F328
    slwi r7, r3, 2
    lis r6, -0x7fe8
    ori r6, r6, 0x3bc0
    lwz r3, 0x18(r31)
    lwz r4, 0x20(r31)
    lwz r5, 0x28(r31)
    lwzx r6, r7, r6
    lis r7, -0x7fe8
    ori r7, r7, 0x3c40
    stb r6, 8(r7)
    li r8, 0x10
    li r6, 2
    sthbrx r8, r6, r7
    stw r3, 0xc(r7)
    stw r4, 0x10(r7)
    stw r5, 0x14(r7)
    mr r3, r7
    li r4, 0x18
    lwz r0, 0x6a4(r31)
    mtlr r0
    blrl 
    li r4, 0
    lis r3, -0x7fe8
    ori r3, r3, 0x3c58
    stw r4, 0(r3)
.L8007F1FC:
    li r3, 0
    stw r3, 0x6b4(r31)
.L8007F204:
    lwz r0, 0x69c(r31)
    mtlr r0
    blrl 
    cmpwi r3, 0
    beq .L8007F204
    stw r3, 0x6b4(r31)
    cmplwi r3, 0x8008
    ble .L8007F22C
    lis r3, 0
    ori r3, r3, 0x8008
.L8007F22C:
    mr r4, r3
    stw r4, 0x6b8(r31)
    addi r3, r31, 0x700
    lwz r0, 0x6a0(r31)
    mtlr r0
    blrl 
    cmpwi r3, 0
    beq .L8007F270
    lis r3, -0x7fe8
    ori r3, r3, 0x3c5c
.L8007F254:
    lwz r4, 0x6d0(r31)
    cmpwi r4, 0
    bne .L8007F268
    bl func_8008A9B4
    b .L8007F1FC
.L8007F268:
    bl func_8007DE68
    b .L8007F1FC
.L8007F270:
    lbz r3, 0x700(r31)
    cmplwi r3, 0x14
    blt .L8007F288
    lis r3, -0x7fe8
    ori r3, r3, 0x3c78
    b .L8007F254
.L8007F288:
    slwi r3, r3, 2
    lis r4, -0x7fe8
    ori r4, r4, 0x3bdc
    lwzx r5, r3, r4
    mtlr r5
    blrl 
    b .L8007F1FC
    li r4, 0
    sth r4, 0x702(r31)
    addi r3, r31, 0x700
    li r4, 8
    lwz r0, 0x6a4(r31)
    mtlr r0
    blrl 
    lwz r3, 0x708(r31)
.L8007F2C4:
    stw r3, 0x18(r31)
    lwz r3, 0x370(r31)
    addi r3, r3, 4
    stw r3, 0x370(r31)
    lis r3, -0x7fe8
    ori r3, r3, 0x3c58
    lwz r3, 0(r3)
    cmpwi r3, 0
    beq func_8007DCB4
    lwz r3, 0x378(r31)
    ori r3, r3, 0x400
    stw r3, 0x378(r31)
    b func_8007DCB4
    li r4, 1
    lis r3, -0x7fe8
    ori r3, r3, 0x3c58
    stw r4, 0(r3)
    b .L8007F1FC
    li r4, 1
    lis r3, -0x7fe8
    ori r3, r3, 0x3c58
    stw r4, 0(r3)
    lis r3, -1
    ori r3, r3, 0xffff
    b .L8007F2C4
.L8007F328:
    mr r30, r3
    lwz r3, 0x18(r31)
    lwz r4, 0x20(r31)
    lwz r5, 0x28(r31)
    lwz r6, 0x30(r31)
    li r7, -1
    li r8, 0
    cmpwi r30, 7
    beq .L8007F378
    cmpwi r30, 0xa
    beq .L8007F368
    cmpwi r30, 0xb
    beq .L8007F370
    li r8, 1
    cmpwi r30, 8
    bne .L8007F370
.L8007F368:
    bl func_800801D8
    b .L8007F37C
.L8007F370:
    bl func_8008005C
    b .L8007F37C
.L8007F378:
    bl func_80080620
.L8007F37C:
    stw r3, 0x18(r31)
    lwz r3, 0x370(r31)
    addi r3, r3, 4
    stw r3, 0x370(r31)
    b func_8007DCB4
