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
.section .text.asm_region_8007F4B8,"ax"
.globl asm_region_8007F4B8
asm_region_8007F4B8:
    b func_8007F454
    blr 
    b func_8007F454
    blr 
    b func_8007F454
    blr 
    b func_8007F454
    blr 
    b func_8007F454
    blr 
    mflr r0
    stw r0, 4(r1)
    stwu r1, -0x10(r1)
    stw r31, 8(r1)
    stw r30, 0xc(r1)
    addi r31, r4, 0
    addi r30, r3, 0
    bl func_8008B060
    lis r0, -0x7fe8
    ori r0, r0, 0x3ce8
    lis r4, -0x7fe8
    ori r4, r4, 0x3ce4
    stw r0, 0(r4)
    stw r4, 0(r30)
    addi r30, r3, 0
    lis r3, -0x7fe8
    ori r3, r3, 0x3ce0
    stw r31, 0(r3)
    lis r3, 1
    ori r3, r3, 0x8000
    bl func_8008B428
    li r0, 0
    lis r3, -0x3400
    stw r0, 0x6828(r3)
.L8007F540:
    bl func_8007FAB4
.L8007F544:
    bl func_8007FB1C
    cmpwi r3, 0
    beq .L8007F544
.L8007F550:
    bl func_8007FAE0
    bl func_8007FB1C
    cmpwi r3, 0xff
    beq .L8007F550
    bl func_8007FAE0
    li r3, 0
    bl func_8007FB5C
    li r3, 0
    bl func_8007FB5C
    li r3, 4
    bl func_8007FB5C
    li r3, 0x80
    bl func_8007FB5C
    li r3, 0
    bl func_8007FB5C
    bl func_8007FAE0
.L8007F590:
    bl func_8007FB1C
    cmpwi r3, 0
    beq .L8007F590
.L8007F59C:
    bl func_8007FAE0
    bl func_8007FB1C
    cmpwi r3, 0xff
    beq .L8007F59C
    bl func_8007FAE0
    bl func_8007FB90
    mr r5, r3
    bl func_8007FB90
    mr r6, r3
    li r3, 0xf
    mtctr r3
.L8007F5C8:
    bdnz .L8007F5C8
    bl func_8007FACC
    lis r4, 0x534e
    ori r4, r4, 0x444c
    subf r5, r4, r5
    cmpwi r5, 0
    bne .L8007F540
    lis r3, -0x7fe2
    ori r3, r3, 0xd360
    stw r6, 0(r3)
    li r5, 1
    slw r5, r5, r6
    stw r5, 4(r3)
    li r5, -1
    subfic r4, r6, 0x20
    srw r5, r5, r4
    rlwinm r4, r5, 0, 0, 0x1d
    stw r5, 8(r3)
    stw r4, 0xc(r3)
    mr r3, r30
    bl func_8008B088
    lwz r31, 8(r1)
    lwz r30, 0xc(r1)
    lwz r0, 0x14(r1)
    addi r1, r1, 0x10
    mtlr r0
    blr 
    mflr r0
    stw r0, 4(r1)
    stwu r1, -8(r1)
    lis r3, 1
    ori r3, r3, 0x8000
    bl func_8008B428
    li r3, 0x40
    bl func_8008B428
    lis r4, -0x7ff9
    ori r4, r4, 0xfa60
    li r3, 0x19
    bl func_8008B0AC
    li r3, 0x40
    bl func_8008B4B0
    lwz r0, 0xc(r1)
    addi r1, r1, 8
    mtlr r0
    blr 
