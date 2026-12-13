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
.section .text.func_8007F8C0,"ax"
.globl func_8007F8C0
func_8007F8C0:
    mflr r0
    stw r0, 4(r1)
    stwu r1, -0x18(r1)
    stw r31, 8(r1)
    stw r30, 0xc(r1)
    stw r29, 0x10(r1)
    stw r28, 0x14(r1)
    mr r31, r4
    mr r30, r3
    bl func_80089D20
    bl func_8007FAB4
.L8007F8EC:
    bl func_8007FB1C
    cmpwi r3, 0
    beq .L8007F8EC
.L8007F8F8:
    bl func_8007FAE0
    bl func_8007FB1C
    cmpwi r3, 0xff
    beq .L8007F8F8
    bl func_8007FAE0
    li r3, 3
    bl func_8007FB5C
    srwi r3, r31, 8
    bl func_8007FB5C
    mr r3, r31
    bl func_8007FB5C
    srwi r28, r31, 9
    cmpwi r28, 0
    bne .L8007F93C
    andi. r28, r31, 0x1ff
    beq .L8007FA24
    b .L8007F994
.L8007F93C:
    bl func_8007FAE0
.L8007F940:
    bl func_8007FB1C
    cmpwi r3, 0
    beq .L8007F940
.L8007F94C:
    bl func_8007FAE0
    bl func_8007FB1C
    cmpwi r3, 0xff
    beq .L8007F94C
    bl func_8007FAE0
    lis r29, -0x3400
    stw r30, 0x682c(r29)
    li r5, 0x200
    stw r5, 0x6830(r29)
    li r3, 7
    stw r3, 0x6834(r29)
    bl func_8007FB08
    add r30, r30, r5
    addi r28, r28, -1
    cmpwi r28, 0
    bne .L8007F93C
    andi. r28, r31, 0x1ff
    beq .L8007FA24
.L8007F994:
    bl func_8007FAE0
.L8007F998:
    bl func_8007FB1C
    cmpwi r3, 0
    beq .L8007F998
.L8007F9A4:
    bl func_8007FAE0
    bl func_8007FB1C
    cmpwi r3, 0xff
    beq .L8007F9A4
    bl func_8007FAE0
    andi. r29, r31, 0x1e0
    beq .L8007F9E0
    lis r28, -0x3400
    stw r30, 0x682c(r28)
    stw r29, 0x6830(r28)
    li r3, 7
    stw r3, 0x6834(r28)
    add r30, r30, r29
    andi. r29, r29, 0x1f
    bl func_8007FB08
.L8007F9E0:
    andi. r28, r31, 0x1c
    beq .L8007FA04
    li r29, 0
.L8007F9EC:
    lwzx r3, r30, r29
    bl func_8007FBCC
    addi r29, r29, 4
    cmpw r29, r28
    blt .L8007F9EC
    add r30, r30, r29
.L8007FA04:
    andi. r28, r31, 3
    beq .L8007FA24
    li r29, 0
.L8007FA10:
    lbzx r3, r30, r29
    bl func_8007FB5C
    addi r29, r29, 1
    cmpw r29, r28
    blt .L8007FA10
.L8007FA24:
    li r3, 0xf
    mtctr r3
.L8007FA2C:
    bdnz .L8007FA2C
    bl func_8007FACC
    li r3, 0
    lwz r31, 8(r1)
    lwz r30, 0xc(r1)
    lwz r29, 0x10(r1)
    lwz r28, 0x14(r1)
    lwz r0, 0x1c(r1)
    addi r1, r1, 0x18
    mtlr r0
    blr 
    blr 
    blr 
    mflr r0
    stw r0, 4(r1)
    stwu r1, -8(r1)
    li r0, 0x1000
    lis r5, -0x3400
    stw r0, 0x3000(r5)
    lis r5, -0x7fe8
    ori r5, r5, 0x3ce0
    lwz r5, 0(r5)
    cmpwi r5, 0
    beq .L8007FAA4
    mtlr r5
    lis r5, -0x7fe8
    ori r5, r5, 0x3ce8
    li r0, 1
    stb r0, 0(r5)
    blrl 
.L8007FAA4:
    lwz r0, 0xc(r1)
    addi r1, r1, 8
    mtlr r0
    blr 
