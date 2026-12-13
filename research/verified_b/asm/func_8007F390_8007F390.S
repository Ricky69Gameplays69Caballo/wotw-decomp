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
.section .text.func_8007F390,"ax"
.globl func_8007F390
func_8007F390:
    li r3, 0x10
    lis r4, -0x7ff9
    ori r4, r4, 0xf480
    stw r3, 0(r4)
    li r3, 0x11
    lis r4, -0x7ff9
    ori r4, r4, 0xf488
    stw r3, 0(r4)
    li r3, 0x12
    lis r4, -0x7ff9
    ori r4, r4, 0xf490
    stw r3, 0(r4)
    li r3, 0x13
    lis r4, -0x7ff9
    ori r4, r4, 0xf498
    stw r3, 0(r4)
    li r3, 0x14
    lis r4, -0x7ff9
    ori r4, r4, 0xf4a0
    stw r3, 0(r4)
    li r3, 0x15
    lis r4, -0x7ff9
    ori r4, r4, 0xf4a8
    stw r3, 0(r4)
    li r3, 0x16
    lis r4, -0x7ff9
    ori r4, r4, 0xf4b0
    stw r3, 0(r4)
    li r3, 0x17
    lis r4, -0x7ff9
    ori r4, r4, 0xf4b8
    stw r3, 0(r4)
    li r3, 0x18
    lis r4, -0x7ff9
    ori r4, r4, 0xf4c0
    stw r3, 0(r4)
    li r3, 0x19
    lis r4, -0x7ff9
    ori r4, r4, 0xf4c8
    stw r3, 0(r4)
    li r3, 0x1a
    lis r4, -0x7ff9
    ori r4, r4, 0xf4d0
    stw r3, 0(r4)
    li r3, 0x1b
    lis r4, -0x7ff9
    ori r4, r4, 0xf4d8
    stw r3, 0(r4)
    blr 
.L8007F454:
    mflr r0
    stw r0, 4(r1)
    stwu r1, -8(r1)
    lis r3, -0x7fe8
    ori r3, r3, 0x3c91
    bl func_8008A9B4
    li r3, -1
    addi r1, r1, 8
    lwz r0, 4(r1)
    mtlr r0
    blr 
    b .L8007F454
    blr 
    b .L8007F454
    blr 
    b .L8007F454
    blr 
