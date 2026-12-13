#include "types.h"

// TODO: There's probably more files for COL_ such as COL_Plane and (maybe) COL_Line

extern void *(*gs_pCOL_MallocFUNC)(unsigned int, unsigned int);

#if 0
void COL_RegisterMallocFunc(void *(*fn)(unsigned int, unsigned int)) {
	gs_pCOL_MallocFUNC = fn;
}
#else
dontmangle __ASM void COL_RegisterMallocFunc__FPFUiUi_Pv() {
	asm volatile(
		"lis 9, gs_pCOL_MallocFUNC@ha\t\n"
		"stw 3, gs_pCOL_MallocFUNC@l(9)\t\n"
	);
}
#endif

