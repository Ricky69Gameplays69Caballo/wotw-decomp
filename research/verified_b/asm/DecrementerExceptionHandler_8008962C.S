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
.section .text.DecrementerExceptionHandler,"ax"
.globl DecrementerExceptionHandler
DecrementerExceptionHandler:
    stw r0, 0(r4)
    stw r1, 4(r4)
    stw r2, 8(r4)
    stmw r6, 0x18(r4)
    mfspr r0, 0x391
    stw r0, 0x1a8(r4)
    mfspr r0, 0x392
    stw r0, 0x1ac(r4)
    mfspr r0, 0x393
    stw r0, 0x1b0(r4)
    mfspr r0, 0x394
    stw r0, 0x1b4(r4)
    mfspr r0, 0x395
    stw r0, 0x1b8(r4)
    mfspr r0, 0x396
    stw r0, 0x1bc(r4)
    mfspr r0, 0x397
    stw r0, 0x1c0(r4)
    stwu r1, -8(r1)
    b func_800893FC
    mflr r0
    stw r0, 4(r1)
    stwu r1, -0x18(r1)
    stw r31, 0x14(r1)
    stw r30, 0x10(r1)
    cmpwi r3, 0
    beq .L80089700
    lwz r0, -0x79c0(r13)
    cmplwi r0, 0
    mr r31, r0
    beq .L800896B0
    lwz r0, 0x14(r31)
    b .L800896B4
.L800896B0:
    li r0, 0
.L800896B4:
    mr r30, r0
    b .L800896BC
.L800896BC:
    b .L800896C0
.L800896C0:
    b .L800896F8
.L800896C4:
    mr r3, r31
    bl func_80095B28
    cmpwi r3, 0
    bne .L800896DC
    mr r3, r31
    bl func_800892E0
.L800896DC:
    cmplwi r30, 0
    mr r31, r30
    beq .L800896F0
    lwz r0, 0x14(r30)
    b .L800896F4
.L800896F0:
    li r0, 0
.L800896F4:
    mr r30, r0
.L800896F8:
    cmplwi r31, 0
    bne .L800896C4
.L80089700:
    li r3, 1
    lwz r0, 0x1c(r1)
    lwz r31, 0x14(r1)
    lwz r30, 0x10(r1)
    addi r1, r1, 0x18
    mtlr r0
    blr 
