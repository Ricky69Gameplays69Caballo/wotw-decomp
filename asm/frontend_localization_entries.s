# Original DOL localization entries, indexed for differential recovery.
.section .text

.global func_80010040
func_80010040:
/* 80010040 8000D040  3D 20 80 11 */ .4byte 0x3d208011 # lis r9, -0x7fef
/* 80010044 8000D044  3D 60 80 1A */ .4byte 0x3d60801a # lis r11, -0x7fe6
/* 80010048 8000D048  98 69 D1 38 */ .4byte 0x9869d138 # stb r3, -0x2ec8(r9)
/* 8001004C 8000D04C  98 6B 5C 04 */ .4byte 0x986b5c04 # stb r3, 0x5c04(r11)
/* 80010050 8000D050  4E 80 00 20 */ .4byte 0x4e800020 # blr 

.global func_80010054
func_80010054:
/* 80010054 8000D054  3D 20 80 11 */ .4byte 0x3d208011 # lis r9, -0x7fef
/* 80010058 8000D058  88 69 D1 38 */ .4byte 0x8869d138 # lbz r3, -0x2ec8(r9)
/* 8001005C 8000D05C  20 63 00 05 */ .4byte 0x20630005 # subfic r3, r3, 5
/* 80010060 8000D060  38 60 00 00 */ .4byte 0x38600000 # li r3, 0
/* 80010064 8000D064  7C 63 19 14 */ .4byte 0x7c631914 # adde r3, r3, r3
/* 80010068 8000D068  4E 80 00 20 */ .4byte 0x4e800020 # blr 

.global func_8001006C
func_8001006C:
/* 8001006C 8000D06C  3D 20 80 11 */ .4byte 0x3d208011 # lis r9, -0x7fef
/* 80010070 8000D070  88 69 D1 38 */ .4byte 0x8869d138 # lbz r3, -0x2ec8(r9)
/* 80010074 8000D074  4E 80 00 20 */ .4byte 0x4e800020 # blr 

.global func_80010078
func_80010078:
/* 80010078 8000D078  94 21 FF F8 */ .4byte 0x9421fff8 # stwu r1, -8(r1)
/* 8001007C 8000D07C  7C 08 02 A6 */ .4byte 0x7c0802a6 # mflr r0
/* 80010080 8000D080  90 01 00 0C */ .4byte 0x9001000c # stw r0, 0xc(r1)
/* 80010084 8000D084  38 60 00 00 */ .4byte 0x38600000 # li r3, 0
/* 80010088 8000D088  4B FF FF B9 */ .4byte 0x4bffffb9 # bl 0x80010040
/* 8001008C 8000D08C  80 01 00 0C */ .4byte 0x8001000c # lwz r0, 0xc(r1)
/* 80010090 8000D090  7C 08 03 A6 */ .4byte 0x7c0803a6 # mtlr r0
/* 80010094 8000D094  38 21 00 08 */ .4byte 0x38210008 # addi r1, r1, 8
/* 80010098 8000D098  4E 80 00 20 */ .4byte 0x4e800020 # blr 

