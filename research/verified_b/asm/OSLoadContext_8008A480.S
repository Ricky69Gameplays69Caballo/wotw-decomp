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
.section .text.OSLoadContext,"ax"
.globl OSLoadContext
OSLoadContext:
    lis r4, -0x7ff7
    lwz r6, 0x198(r3)
    addi r5, r4, -0x4fa0
    cmplw r6, r5
    ble .L8008A4A8
    lis r4, -0x7ff7
    addi r0, r4, -0x4f94
    cmplw r6, r0
    bge .L8008A4A8
    stw r5, 0x198(r3)
.L8008A4A8:
    lwz r0, 0(r3)
    lwz r1, 4(r3)
    lwz r2, 8(r3)
    lhz r4, 0x1a2(r3)
    rlwinm. r5, r4, 0, 0x1e, 0x1e
    beq .L8008A4D0
    rlwinm r4, r4, 0, 0x1f, 0x1d
    sth r4, 0x1a2(r3)
    lmw r5, 0x14(r3)
    b .L8008A4D4
.L8008A4D0:
    lmw r13, 0x34(r3)
.L8008A4D4:
    lwz r4, 0x1a8(r3)
    mtspr 0x391, r4
    lwz r4, 0x1ac(r3)
    mtspr 0x392, r4
    lwz r4, 0x1b0(r3)
    mtspr 0x393, r4
    lwz r4, 0x1b4(r3)
    mtspr 0x394, r4
    lwz r4, 0x1b8(r3)
    mtspr 0x395, r4
    lwz r4, 0x1bc(r3)
    mtspr 0x396, r4
    lwz r4, 0x1c0(r3)
    mtspr 0x397, r4
    lwz r4, 0x80(r3)
    mtcrf 0xff, r4
    lwz r4, 0x84(r3)
    mtlr r4
    lwz r4, 0x88(r3)
    mtctr r4
    lwz r4, 0x8c(r3)
    mtxer r4
    mfmsr r4
    rlwinm r4, r4, 0, 0x11, 0xf
    rlwinm r4, r4, 0, 0x1f, 0x1d
    mtmsr r4
    lwz r4, 0x198(r3)
    mtspr 0x1a, r4
    lwz r4, 0x19c(r3)
    mtspr 0x1b, r4
    lwz r4, 0x10(r3)
    lwz r3, 0xc(r3)
    rfi 
    mr r3, r1
