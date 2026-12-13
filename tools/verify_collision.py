"""Differential Unicorn verification for collision, vector-math, MISC, and CEnvironment primitives."""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
import random
import struct
import subprocess
from pathlib import Path

from unicorn import UcError
from unicorn.ppc_const import (
    UC_PPC_REG_0,
    UC_PPC_REG_1,
    UC_PPC_REG_3,
    UC_PPC_REG_CR,
    UC_PPC_REG_CTR,
    UC_PPC_REG_FPSCR,
    UC_PPC_REG_FPR1,
    UC_PPC_REG_LR,
    UC_PPC_REG_MSR,
    UC_PPC_REG_PC,
    UC_PPC_REG_XER,
)
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, begin_report, compile_cpp

FUNCTIONS = {
    "MATHS_VectorMagnitude__FP5Vec3F": (0x800037C0, "fpr"),
    "MATHS_VectorNormalise__FP5Vec3F": (0x800037F8, None),
    "func_80003858": (0x80003858, "fpr"),
    "MATHS_VectorCrossProduct__FP5Vec3FN20": (0x800038C0, None),
    "MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0": (0x80003918, None),
    "MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F": (0x80003A0C, None),
    "MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F": (0x80003AEC, None),
    "MATHS_SetMatrixToFace2FromX__FP10PSR_MATRIXP5Vec3F": (0x80003C20, None),
    "MATHS_SetMatrixToFace2FromY__FP10PSR_MATRIXP5Vec3F": (0x80003D54, None),
    "MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix": (0x80003E88, None),
    "MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20": (0x80003F00, None),
    "MATHS_NormaliseMatrix__FP10PSR_MATRIX": (0x800041C4, None),
    "MATHS_GetXZAngleOfVec__FP5Vec3F": (0x80004294, "fpr"),
    "MATHS_XZAngleToNormalisedVec__FP5Vec3Ff": (0x80004398, None),
    "MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0": (0x80004404, "fpr"),
    "func_8000445C": (0x8000445C, "fpr"),
    "__ml__10CRotMatrixT0": (0x800044A4, None),
    "Load__10CRotMatrixfffffffff": (0x8000458C, None),
    "SetRotation__10CRotMatrixG5Vec3Ff": (0x800045B8, None),
    "COL_RegisterMallocFunc__FPFUiUi_Pv": (0x80004D18, None),
    "COL_GetClosestPointOnLine__FP5Vec3FN30": (0x80004D24, "fpr"),
    "COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1": (0x80004E78, "gpr"),
    "COL_PointIn2DTriangle__FP5Vec2FT0": (0x80004F70, "gpr"),
    "COL_PointInTriangle__FP7COL_TRIP5Vec3F": (0x80005094, "gpr"),
    "COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf": (0x800051EC, "gpr"),
    "COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21": (0x80005328, "gpr"),
    "COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1": (0x800053F8, "gpr"),
    "COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb": (0x80005704, "gpr"),
    "COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI": (0x80006124, "gpr"),
    "MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf": (0x80079828, "gpr"),
    "MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf": (0x80079900, "gpr"),
    "func_8002C1A0": (0x8002C1A0, None),
    "IsSphereInCrusha__12CEnvironmentP10COL_SPHERE": (0x8002C234, "gpr"),
    "DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f": (0x8002C2D0, "gpr"),
    "ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3": (0x8002C414, "gpr"),
    "ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2": (0x80030578, None),
    "DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc": (0x8002C69C, "gpr"),
    "ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3": (0x8002C854, "gpr"),
    "DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F": (0x8002EBF4, "gpr"),
    "ProjectileObjectHitsOtherObject__12CEnvironmentUc": (0x80031410, "gpr"),
    "ENV_SetPlayersCurrentSurfaceType__FUcUc": (0x800340F0, None),
    "ENV_GetCurrentSurfaceType__FUc": (0x80034100, "gpr"),
    "ENV_GetCurrentSurfaceForce__FP5Vec3FUc": (0x80034110, None),
    "MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW": (0x80079B08, None),
    "MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff": (0x80079674, None),
    "MISC_RenderShadow__FP13SIMPLE_SHADOW": (0x80079B5C, None),
    "func_80079E4C": (0x80079E4C, None),
    "func_8007A04C": (0x8007A04C, None),
    "func_8007A3D8": (0x8007A3D8, None),
    "func_8007A5A8": (0x8007A5A8, "fpr"),
    "func_8007A30C": (0x8007A30C, None),
    "ENV_DoPlayerCollisionTest__12CEnvironmentP10COL_SPHEREP5Vec3FT1T2T2UcT2b": (0x8002CB30, "gpr"),
    "ResetLabLift__12CWeakTerrainff": (0x80034184, None),
    "CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2": (0x800341C8, None),
    "GetCostumeCharacter__12CWeakTerrainUcUc": (0x80034344, "gpr"),
    "CreateWeakTerrainFallingObject__12CWeakTerrainUc": (0x800346EC, None),
    "ResetWeakTerrain__12CWeakTerrain": (0x80034758, None),
    "ProcessWeakTerrain__12CWeakTerrain": (0x80034D3C, None),
    "LoadWeakTerrainGFX__12CWeakTerrainUc": (0x8003445C, None),
    "WeakenTerrainPiece__12CWeakTerrainUcUcUc": (0x800347E0, None),
    "RenderWeakTerrain__12CWeakTerrain": (0x80034F1C, None),
}

SCRATCH_BASE = 0x81200000
SCRATCH_SIZE = 0x4000
ENV_BASE = 0x81300000
ENV_SIZE = 0x60000
GLOB_BASE = 0x81380000
GLOB_SIZE = 0x30000
GS_MALLOC_ADDR = 0x800FC1A0
G_PGAMEGLOB_ADDR = 0x801A5B44
LBL_801A5C28_ADDR = 0x801A5C28
LBL_801A5C2C_ADDR = 0x801A5C2C


def f32_bits(val: float) -> int:
    return struct.unpack(">I", struct.pack(">f", float(val)))[0]


def bits_to_f32(bits: int) -> float:
    return struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]


def f32_to_ppc_fpr_u64(val: float) -> int:
    # Single-precision values in PowerPC FPRs are stored as IEEE-754 double precision.
    f32_val = bits_to_f32(f32_bits(val))
    return struct.unpack(">Q", struct.pack(">d", f32_val))[0]


def pack_vec3(x: float, y: float, z: float) -> bytes:
    return struct.pack(">3f", float(x), float(y), float(z))


def pack_vec2(x: float, y: float) -> bytes:
    return struct.pack(">2f", float(x), float(y))


def pack_plane(a: float, b: float, c: float, d: float) -> bytes:
    return struct.pack(">4f", float(a), float(b), float(c), float(d))


def pack_sphere(radius: float, x: float, y: float, z: float, unk0=1, unk1=0, unk2=2, unk3=0) -> bytes:
    return struct.pack(">4B4f", unk0 & 0xFF, unk1 & 0xFF, unk2 & 0xFF, unk3 & 0xFF,
                       float(radius), float(x), float(y), float(z))


def pack_psr_matrix(m) -> bytes:
    flat = []
    for row in m:
        for val in row:
            flat.append(float(val))
    return struct.pack(">16f", *flat)


def pack_crot_matrix(m) -> bytes:
    flat = []
    for row in m:
        for val in row:
            flat.append(float(val))
    return struct.pack(">9f", *flat)


def make_col_tri(v0, v1, v2, hit_flag=0, surface_type=0, event_id=0, unk43=0, force_normal=None) -> bytes:
    if force_normal is not None:
        nx, ny, nz = force_normal
    else:
        ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
        vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        length = math.sqrt(nx * nx + ny * ny + nz * nz)
        if length > 1e-8:
            nx, ny, nz = nx / length, ny / length, nz / length
        else:
            nx, ny, nz = 0.0, 1.0, 0.0
    nx, ny, nz = bits_to_f32(f32_bits(nx)), bits_to_f32(f32_bits(ny)), bits_to_f32(f32_bits(nz))
    d = -(nx * v0[0] + ny * v0[1] + nz * v0[2])
    return struct.pack(
        ">4f3f3f3f3f4B",
        nx, ny, nz, d,
        v0[0], v0[1], v0[2],
        v1[0], v1[1], v1[2],
        v2[0], v2[1], v2[2],
        nx, ny, nz,
        hit_flag & 0xFF, surface_type & 0xFF, event_id & 0xFF, unk43 & 0xFF,
    )


class CollisionMachine(PowerPCMachine):
    def __init__(self, dol, elf=None, use_original_symbols=False):
        super().__init__(dol, FUNCTIONS, elf, use_original_symbols=use_original_symbols)
        self.cpu.mem_map(0xCC000000, 0x10000)
        # Stub func_80090C8C (EXI UART OSReport) with blr to prevent infinite hardware polling in emulator
        self.cpu.mem_write(0x80090C8C, bytes.fromhex("4e800020"))
        # Initialize lbl_801AB988 geometry table pointer so shadow initialisation does not read NULL
        self.cpu.mem_write(0x801AB988, struct.pack(">I", 0x813B0000))
        self.cpu.mem_write(0x813B0000, struct.pack(">I", 0x813B0100))
        # Stub audio and render helper functions for isolated hardware-free differential testing
        self.cpu.mem_write(0x8007B7F4, bytes.fromhex("4e800020")) # StartLevelSound
        self.cpu.mem_write(0x8007B844, bytes.fromhex("4e800020")) # StartGenericSound
        self.cpu.mem_write(0x8007C2F0, bytes.fromhex("4e800020")) # musunk_FUN_8007c2f0
        self.cpu.mem_write(0x8004DFCC, bytes.fromhex("4e800020")) # CreateEffect
        self.cpu.mem_write(0x8005FB44, bytes.fromhex("4e800020")) # StartBouncingText
        self.cpu.mem_write(0x8002E3D8, bytes.fromhex("4e800020")) # CreateCostumeToken
        self.cpu.mem_write(0x80047590, bytes.fromhex("4e800020")) # DamagePlayer
        self.cpu.mem_write(0x800B8B68, bytes.fromhex("386000014e800020")) # PSR_ClipAndAddObjectToRenderList (return 1)
        self.cpu.mem_write(0x800B6D8C, bytes.fromhex("4e800020")) # PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver

    def call_ext(self, name, *args, fargs=(), stack_words=(), instruction_budget=250000):
        if len(args) > 8:
            raise ValueError("Up to 8 GPR arguments supported in r3..r10")
        for i in range(32):
            self.cpu.reg_write(UC_PPC_REG_0 + i, 0)
        self.cpu.reg_write(UC_PPC_REG_1, STACK)
        self.cpu.reg_write(UC_PPC_REG_0 + 2, 0x802713A0)
        self.cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
        self.cpu.reg_write(UC_PPC_REG_LR, STOP)
        self.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        for register in (UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR):
            self.cpu.reg_write(register, 0)
        for i, value in enumerate(args):
            self.cpu.reg_write(UC_PPC_REG_3 + i, value & 0xFFFFFFFF)
        for i, fval in enumerate(fargs):
            self.cpu.reg_write(UC_PPC_REG_FPR1 + i, f32_to_ppc_fpr_u64(fval))
        for i, word in enumerate(stack_words):
            self.cpu.mem_write(STACK + 8 + i * 4, struct.pack(">I", word & 0xFFFFFFFF))
        try:
            self.cpu.emu_start(self.symbols[name], STOP, count=instruction_budget)
        except UcError as e:
            pc = self.cpu.reg_read(UC_PPC_REG_PC)
            lr = self.cpu.reg_read(UC_PPC_REG_LR)
            r1 = self.cpu.reg_read(UC_PPC_REG_1)
            r3 = self.cpu.reg_read(UC_PPC_REG_3)
            r4 = self.cpu.reg_read(UC_PPC_REG_0 + 4)
            print(f"UcError in {name}: PC={pc:#x}, LR={lr:#x}, r1={r1:#x}, r3={r3:#x}, r4={r4:#x}: {e}")
            raise
        if self.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            pc = self.cpu.reg_read(UC_PPC_REG_PC)
            lr = self.cpu.reg_read(UC_PPC_REG_LR)
            raise RuntimeError(f"{name}: instruction budget exhausted at PC={pc:#x}, LR={lr:#x}")
        kind = self.functions[name][1]
        if kind == "fpr":
            return self.cpu.reg_read(UC_PPC_REG_FPR1)
        if kind == "gpr":
            return self.cpu.reg_read(UC_PPC_REG_3)
        return None


class DifferentialHarness:
    def __init__(self, original: CollisionMachine, candidate: CollisionMachine):
        self.original = original
        self.candidate = candidate
        self.counts = {name: 0 for name in FUNCTIONS}
        self.categories = []
        self.rng = random.Random(0x434F4C30)

    def write_both(self, addr: int, data: bytes):
        self.original.cpu.mem_write(addr, data)
        self.candidate.cpu.mem_write(addr, data)

    def reset_scratch(self, size=0x1000):
        noise = self.rng.randbytes(size)
        self.write_both(SCRATCH_BASE, noise)

    def compare(self, name: str, *args, fargs=(), stack_words=(), mem_ranges=((SCRATCH_BASE, 0x400),)):
        exp = self.original.call_ext(name, *args, fargs=fargs, stack_words=stack_words)
        act = self.candidate.call_ext(name, *args, fargs=fargs, stack_words=stack_words)
        if exp != act:
            raise AssertionError(
                f"{name}{args} fargs={fargs}: return mismatch expected={exp!r} ({exp:#x if isinstance(exp, int) else exp}) "
                f"actual={act!r} ({act:#x if isinstance(act, int) else act})"
            )
        for base, length in mem_ranges:
            m_exp = bytes(self.original.cpu.mem_read(base, length))
            m_act = bytes(self.candidate.cpu.mem_read(base, length))
            if m_exp != m_act:
                for off in range(0, length, 4):
                    if m_exp[off:off + 4] != m_act[off:off + 4]:
                        w_exp = struct.unpack(">I", m_exp[off:off + 4])[0]
                        w_act = struct.unpack(">I", m_act[off:off + 4])[0]
                        raise AssertionError(
                            f"{name}{args}: memory mismatch at {base + off:#x}: "
                            f"expected={w_exp:#010x} ({bits_to_f32(w_exp)!r}), "
                            f"actual={w_act:#010x} ({bits_to_f32(w_act)!r})"
                        )
        self.counts[name] += 1
        return exp


def test_vector_math(h: DifferentialHarness):
    h.categories.append("DUN_VectorMath: magnitude, normalise, cross product, distance, squared distance, aliasing")
    special_vecs = [
        (0.0, 0.0, 0.0),
        (-0.0, 0.0, -0.0),
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
        (-3.0, 4.0, 12.0),
        (1e-4, -1e-4, 2e-4),
        (1e-3, 0.0, 0.0),
        (123.456, -789.012, 34.567),
        (0.57735026, 0.57735026, 0.57735026),
    ]
    for _ in range(150):
        special_vecs.append((
            h.rng.uniform(-500.0, 500.0),
            h.rng.uniform(-500.0, 500.0),
            h.rng.uniform(-500.0, 500.0),
        ))

    v_addr = SCRATCH_BASE + 0x40
    v2_addr = SCRATCH_BASE + 0x80
    out_addr = SCRATCH_BASE + 0xC0

    for vx, vy, vz in special_vecs:
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(vx, vy, vz))
        h.compare("MATHS_VectorMagnitude__FP5Vec3F", v_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(vx, vy, vz))
        h.compare("MATHS_VectorNormalise__FP5Vec3F", v_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(vx, vy, vz))
        h.compare("func_80003858", v_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

    for i in range(len(special_vecs)):
        a = special_vecs[i]
        b = special_vecs[(i * 7 + 3) % len(special_vecs)]
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(*a))
        h.write_both(v2_addr, pack_vec3(*b))
        h.compare("MATHS_VectorCrossProduct__FP5Vec3FN20", out_addr, v_addr, v2_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

        # Output aliasing: out == a, out == b, a == b
        h.write_both(v_addr, pack_vec3(*a))
        h.write_both(v2_addr, pack_vec3(*b))
        h.compare("MATHS_VectorCrossProduct__FP5Vec3FN20", v_addr, v_addr, v2_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

        h.write_both(v_addr, pack_vec3(*a))
        h.write_both(v2_addr, pack_vec3(*b))
        h.compare("MATHS_VectorCrossProduct__FP5Vec3FN20", v2_addr, v_addr, v2_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

        h.write_both(v_addr, pack_vec3(*a))
        h.write_both(v2_addr, pack_vec3(*b))
        h.compare("MATHS_DistanceBetweenTwoPoints__FP5Vec3FT0", v_addr, v2_addr, mem_ranges=((SCRATCH_BASE, 0x100),))
        h.compare("func_8000445C", v_addr, v2_addr, mem_ranges=((SCRATCH_BASE, 0x100),))


def test_matrix_and_angle_transforms(h: DifferentialHarness):
    h.categories.append("DUN_VectorMath: VectorTransform, SetMatrixToFace(2,X,Y), SetPSRMtxFromCRotMtx, PS2_SFX_MulMatrix, NormaliseMatrix, GetXZAngleOfVec, XZAngleToNormalisedVec")

    out_addr = SCRATCH_BASE + 0x40
    mtx_addr = SCRATCH_BASE + 0x80
    mtx2_addr = SCRATCH_BASE + 0xC0
    v_addr = SCRATCH_BASE + 0x100
    rot_addr = SCRATCH_BASE + 0x120

    # 1. MATHS_VectorTransform
    id_mtx = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]
    test_vecs = [
        (0.0, 0.0, 0.0),
        (1.0, 2.0, 3.0),
        (-5.0, 10.0, -15.0),
        (123.45, -67.89, 0.123),
    ]
    for tv in test_vecs:
        h.reset_scratch(0x200)
        h.write_both(mtx_addr, pack_psr_matrix(id_mtx))
        h.write_both(v_addr, pack_vec3(*tv))
        h.compare("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", out_addr, mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        # in-place aliasing (out == in)
        h.compare("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", v_addr, mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    st_mtx = [
        [2.0, 0.0, 0.0, 0.0],
        [0.0, 3.0, 0.0, 0.0],
        [0.0, 0.0, 4.0, 0.0],
        [10.0, 20.0, 30.0, 1.0],
    ]
    for tv in test_vecs:
        h.reset_scratch(0x200)
        h.write_both(mtx_addr, pack_psr_matrix(st_mtx))
        h.write_both(v_addr, pack_vec3(*tv))
        h.compare("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", out_addr, mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    persp_mtx = [
        [1.0, 0.0, 0.0, 0.1],
        [0.0, 1.0, 0.0, -0.2],
        [0.0, 0.0, 1.0, 0.05],
        [2.0, -3.0, 5.0, 2.0],
    ]
    w_zero_mtx = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [2.0, -3.0, 5.0, 0.0],
    ]
    for m in (persp_mtx, w_zero_mtx):
        for tv in test_vecs:
            h.reset_scratch(0x200)
            h.write_both(mtx_addr, pack_psr_matrix(m))
            h.write_both(v_addr, pack_vec3(*tv))
            h.compare("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", out_addr, mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    for _ in range(30):
        rand_m = [[h.rng.uniform(-10.0, 10.0) for _ in range(4)] for _ in range(4)]
        rand_v = (h.rng.uniform(-50.0, 50.0), h.rng.uniform(-50.0, 50.0), h.rng.uniform(-50.0, 50.0))
        h.reset_scratch(0x200)
        h.write_both(mtx_addr, pack_psr_matrix(rand_m))
        h.write_both(v_addr, pack_vec3(*rand_v))
        h.compare("MATHS_VectorTransform__FP5Vec3FP10PSR_MATRIXT0", out_addr, mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 2. MATHS_SetMatrixToFace
    face_vecs = [
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
        (0.0, 0.0, -1.0),
        (-1.0, 0.0, 0.0),
        (2.0, 3.0, 4.0),
        (-10.0, 5.0, -2.0),
        (0.1, 0.2, 0.3),
        (0.0, 0.0, 0.0),
    ]
    for _ in range(25):
        face_vecs.append((h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0)))

    for fv in face_vecs:
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(*fv))
        h.compare("MATHS_SetMatrixToFace__FP10PSR_MATRIXP5Vec3F", mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 3. MATHS_SetMatrixToFace2, MATHS_SetMatrixToFace2FromX, MATHS_SetMatrixToFace2FromY
    face2_vecs = [
        (0.1, 0.9, 0.0),
        (0.0, 1.0, 0.0),
        (0.9, 0.1, 0.0),
        (0.8, 0.2, 0.1),
        (1.0, 1.0, 0.0),
        (0.7, 0.7, 0.1),
        (0.0, 0.0, 1.0),
        (0.0, 0.0, -1.0),
        (1.0, 0.0, 0.0),
        (-1.0, 0.0, 0.0),
        (0.0, 0.0, 0.0),
    ]
    for _ in range(30):
        face2_vecs.append((h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0)))

    for fv in face2_vecs:
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(*fv))
        h.compare("MATHS_SetMatrixToFace2__FP10PSR_MATRIXP5Vec3F", mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("MATHS_SetMatrixToFace2FromX__FP10PSR_MATRIXP5Vec3F", mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("MATHS_SetMatrixToFace2FromY__FP10PSR_MATRIXP5Vec3F", mtx_addr, v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 4. MATHS_SetPSRMtxFromCRotMtx
    rot_matrices = [
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        [[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]],
        [[0.5, -0.866, 0.0], [0.866, 0.5, 0.0], [0.0, 0.0, 1.0]],
        [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]],
    ]
    for _ in range(20):
        rot_matrices.append([[h.rng.uniform(-5.0, 5.0) for _ in range(3)] for _ in range(3)])

    for rm in rot_matrices:
        h.reset_scratch(0x200)
        h.write_both(rot_addr, pack_crot_matrix(rm))
        h.compare("MATHS_SetPSRMtxFromCRotMtx__FP10PSR_MATRIXP10CRotMatrix", mtx_addr, rot_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 5. MATHS_PS2_SFX_MulMatrix
    for _ in range(30):
        ma = [[h.rng.uniform(-5.0, 5.0) for _ in range(4)] for _ in range(4)]
        mb = [[h.rng.uniform(-5.0, 5.0) for _ in range(4)] for _ in range(4)]
        h.reset_scratch(0x200)
        h.write_both(mtx_addr, pack_psr_matrix(ma))
        h.write_both(mtx2_addr, pack_psr_matrix(mb))
        h.compare("MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20", out_addr, mtx_addr, mtx2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20", mtx_addr, mtx_addr, mtx2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("MATHS_PS2_SFX_MulMatrix__FP10PSR_MATRIXN20", mtx2_addr, mtx_addr, mtx2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 6. MATHS_NormaliseMatrix
    norm_matrices = [
        [[3.0, 0.0, 0.0, 0.0], [0.0, 4.0, 0.0, 0.0], [0.0, 0.0, 5.0, 0.0], [1.0, 2.0, 3.0, 1.0]],
        [[0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]],
        [[1.0, 2.0, 2.0, 0.0], [-2.0, 1.0, 2.0, 0.0], [2.0, -2.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]],
    ]
    for _ in range(25):
        norm_matrices.append([[h.rng.uniform(-10.0, 10.0) for _ in range(4)] for _ in range(4)])

    for nm in norm_matrices:
        h.reset_scratch(0x200)
        h.write_both(mtx_addr, pack_psr_matrix(nm))
        h.compare("MATHS_NormaliseMatrix__FP10PSR_MATRIX", mtx_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 7. MATHS_GetXZAngleOfVec
    angle_vecs = [
        (0.0, 0.0, 1.0),
        (0.0, 10.0, 5.0),
        (0.0, 0.0, -1.0),
        (0.0, -5.0, -2.0),
        (1.0, 0.0, 0.0),
        (5.0, 2.0, 0.0),
        (-1.0, 0.0, 0.0),
        (-10.0, 3.0, 0.0),
        (1.0, 0.0, 1.0),
        (-1.0, 0.0, 1.0),
        (-1.0, 0.0, -1.0),
        (1.0, 0.0, -1.0),
        (1.7320508, 0.0, 1.0),
        (1.0, 0.0, 1.7320508),
        (-1.7320508, 0.0, 1.0),
        (-1.0, 0.0, 1.7320508),
        (-1.7320508, 0.0, -1.0),
        (-1.0, 0.0, -1.7320508),
        (1.7320508, 0.0, -1.0),
        (1.0, 0.0, -1.7320508),
    ]
    for _ in range(50):
        angle_vecs.append((h.rng.uniform(-100.0, 100.0), h.rng.uniform(-10.0, 10.0), h.rng.uniform(-100.0, 100.0)))

    for av in angle_vecs:
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(*av))
        h.compare("MATHS_GetXZAngleOfVec__FP5Vec3F", v_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 8. MATHS_XZAngleToNormalisedVec
    test_angles = [
        0.0, 30.0, 45.0, 60.0, 90.0, 120.0, 135.0, 150.0, 180.0,
        210.0, 225.0, 240.0, 270.0, 300.0, 315.0, 330.0, 360.0,
        -30.0, -45.0, -90.0, -180.0, -270.0, 450.0, 720.0,
    ]
    for _ in range(50):
        test_angles.append(h.rng.uniform(-720.0, 720.0))

    for ang in test_angles:
        h.reset_scratch(0x200)
        h.compare("MATHS_XZAngleToNormalisedVec__FP5Vec3Ff", out_addr, fargs=(ang,), mem_ranges=((SCRATCH_BASE, 0x180),))

    # 9. Load__10CRotMatrixfffffffff
    for _ in range(25):
        vals = [h.rng.uniform(-20.0, 20.0) for _ in range(9)]
        h.reset_scratch(0x200)
        h.compare("Load__10CRotMatrixfffffffff", rot_addr, fargs=tuple(vals[:8]), stack_words=(f32_bits(vals[8]),), mem_ranges=((SCRATCH_BASE, 0x180),))

    # 10. __ml__10CRotMatrixT0
    rot2_addr = SCRATCH_BASE + 0x150
    for _ in range(30):
        ma = [[h.rng.uniform(-5.0, 5.0) for _ in range(3)] for _ in range(3)]
        mb = [[h.rng.uniform(-5.0, 5.0) for _ in range(3)] for _ in range(3)]
        h.reset_scratch(0x200)
        h.write_both(rot_addr, pack_crot_matrix(ma))
        h.write_both(rot2_addr, pack_crot_matrix(mb))
        h.compare("__ml__10CRotMatrixT0", out_addr, rot_addr, rot2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("__ml__10CRotMatrixT0", rot_addr, rot_addr, rot2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))
        h.compare("__ml__10CRotMatrixT0", rot2_addr, rot_addr, rot2_addr, mem_ranges=((SCRATCH_BASE, 0x180),))

    # 11. SetRotation__10CRotMatrixG5Vec3Ff
    set_rot_cases = [
        ((0.0, 0.0, 0.0), 1.0),
        ((90.0, 0.0, 0.0), 1.0),
        ((0.0, 90.0, 0.0), 1.0),
        ((0.0, 0.0, 90.0), 1.0),
        ((45.0, 30.0, 60.0), 1.0),
        ((-30.0, 45.0, -60.0), 1.0),
        ((45.0, 30.0, 60.0), 2.0),
        ((-30.0, 45.0, -60.0), 0.5),
        ((0.0, 0.0, 0.0), 0.0),
    ]
    for _ in range(30):
        rv = (h.rng.uniform(-360.0, 360.0), h.rng.uniform(-360.0, 360.0), h.rng.uniform(-360.0, 360.0))
        sc = h.rng.choice([1.0, 0.5, 2.0, -1.0, h.rng.uniform(-5.0, 5.0)])
        set_rot_cases.append((rv, sc))

    for rv, sc in set_rot_cases:
        h.reset_scratch(0x200)
        h.write_both(v_addr, pack_vec3(*rv))
        h.compare("SetRotation__10CRotMatrixG5Vec3Ff", rot_addr, v_addr, fargs=(sc,), mem_ranges=((SCRATCH_BASE, 0x180),))


def test_col_main_and_triangles(h: DifferentialHarness):
    h.categories.append("COL_Main & COL_Triangle: RegisterMallocFunc, ClosestPointOnLine, ClosestPointOnTriangle, PointIn2DTriangle, PointInTriangle")
    for ptr in (0, 0x80004D18, 0x81234560, 0xFFFFFFFF):
        h.compare("COL_RegisterMallocFunc__FPFUiUi_Pv", ptr, mem_ranges=((GS_MALLOC_ADDR - 8, 24),))
    h.write_both(GS_MALLOC_ADDR, struct.pack(">I", 0))

    a_addr = SCRATCH_BASE + 0x40
    b_addr = SCRATCH_BASE + 0x60
    p_addr = SCRATCH_BASE + 0x80
    out_addr = SCRATCH_BASE + 0xA0

    line_cases = [
        # Degenerate segment (a == b)
        ((5.0, -2.0, 1.0), (5.0, -2.0, 1.0), (10.0, 3.0, -4.0)),
        ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
        # Before start (t < 0), exactly at start (t == 0)
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (-5.0, 3.0, 4.0)),
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 3.0, 4.0)),
        # After end (t > 1), exactly at end (t == 1)
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (15.0, -2.0, 1.0)),
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (10.0, -2.0, 1.0)),
        # Interior (0 < t < 1)
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (3.5, 2.0, -1.0)),
        ((-12.5, 4.25, 8.0), (7.5, -15.75, 28.0), (1.0, -3.0, 19.0)),
    ]
    for _ in range(200):
        line_cases.append((
            (h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0)),
            (h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0)),
            (h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0), h.rng.uniform(-100.0, 100.0)),
        ))

    for a, b, p in line_cases:
        h.reset_scratch(0x180)
        h.write_both(a_addr, pack_vec3(*a))
        h.write_both(b_addr, pack_vec3(*b))
        h.write_both(p_addr, pack_vec3(*p))
        h.compare("COL_GetClosestPointOnLine__FP5Vec3FN30", a_addr, b_addr, p_addr, out_addr,
                  mem_ranges=((SCRATCH_BASE, 0x100),))
        # Aliasing outClosest == p, outClosest == a, outClosest == b
        for alias in (p_addr, a_addr, b_addr):
            h.write_both(a_addr, pack_vec3(*a))
            h.write_both(b_addr, pack_vec3(*b))
            h.write_both(p_addr, pack_vec3(*p))
            h.compare("COL_GetClosestPointOnLine__FP5Vec3FN30", a_addr, b_addr, p_addr, alias,
                      mem_ranges=((SCRATCH_BASE, 0x100),))

    # 2D triangle parity tests (including vertices, horizontal edges, straddle boundaries, interior, exterior)
    p2d_addr = SCRATCH_BASE + 0x40
    tri2d_addr = SCRATCH_BASE + 0x60
    tri2d_verts = [(0.0, 0.0), (10.0, 0.0), (4.0, 8.0)]
    pts_2d = [
        (4.0, 3.0), (0.0, 0.0), (10.0, 0.0), (4.0, 8.0),
        (5.0, 0.0), (2.0, 4.0), (7.0, 4.0), (-1.0, 3.0),
        (12.0, 3.0), (4.0, -1.0), (4.0, 9.0), (0.0, 4.0),
    ]
    for _ in range(150):
        pts_2d.append((h.rng.uniform(-5.0, 15.0), h.rng.uniform(-5.0, 12.0)))
    for pt in pts_2d:
        h.reset_scratch(0x100)
        h.write_both(p2d_addr, pack_vec2(*pt))
        h.write_both(tri2d_addr, b"".join(pack_vec2(*v) for v in tri2d_verts))
        h.compare("COL_PointIn2DTriangle__FP5Vec2FT0", p2d_addr, tri2d_addr, mem_ranges=((SCRATCH_BASE, 0x100),))

    # 3D triangles across all 3 dominant normal axes (X-dominant, Y-dominant, Z-dominant, and negative normals)
    tri_addr = SCRATCH_BASE + 0x100
    pt3_addr = SCRATCH_BASE + 0x180
    out3_addr = SCRATCH_BASE + 0x1A0

    tris_3d = [
        # Y-dominant (ground)
        ((0.0, 0.0, 0.0), (20.0, 0.0, 0.0), (0.0, 0.0, 20.0), None),
        # X-dominant (wall)
        ((5.0, 0.0, 0.0), (5.0, 15.0, 0.0), (5.0, 0.0, 15.0), None),
        # Z-dominant (wall)
        ((0.0, 0.0, -3.0), (12.0, 0.0, -3.0), (4.0, 10.0, -3.0), None),
        # Tilted slope with negative normal components
        ((-5.0, 2.0, -5.0), (10.0, 8.0, -2.0), (2.0, 14.0, 9.0), None),
        # Equal normal magnitudes boundary (|nx| == |ny| or |ny| == |nz|)
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 10.0), (0.5, 0.5, 0.70710677)),
        ((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 10.0), (-0.70710677, -0.70710677, 0.0)),
    ]

    for v0, v1, v2, fn in tris_3d:
        tri_bytes = make_col_tri(v0, v1, v2, force_normal=fn)
        test_pts = [
            v0, v1, v2,
            ((v0[0] + v1[0] + v2[0]) / 3.0, (v0[1] + v1[1] + v2[1]) / 3.0, (v0[2] + v1[2] + v2[2]) / 3.0),
            ((v0[0] + v1[0]) * 0.5, (v0[1] + v1[1]) * 0.5, (v0[2] + v1[2]) * 0.5),
            ((v1[0] + v2[0]) * 0.5, (v1[1] + v2[1]) * 0.5, (v1[2] + v2[2]) * 0.5),
            ((v2[0] + v0[0]) * 0.5, (v2[1] + v0[1]) * 0.5, (v2[2] + v0[2]) * 0.5),
            (-10.0, -10.0, -10.0),
            (25.0, 25.0, 25.0),
        ]
        for _ in range(40):
            test_pts.append((
                h.rng.uniform(-15.0, 25.0),
                h.rng.uniform(-15.0, 25.0),
                h.rng.uniform(-15.0, 25.0),
            ))
        for pt in test_pts:
            h.reset_scratch(0x200)
            h.write_both(tri_addr, tri_bytes)
            h.write_both(pt3_addr, pack_vec3(*pt))
            h.compare("COL_PointInTriangle__FP7COL_TRIP5Vec3F", tri_addr, pt3_addr, mem_ranges=((SCRATCH_BASE, 0x200),))
            h.compare("COL_ClosestPointOnTriangle__FP7COL_TRIP5Vec3FT1", tri_addr, pt3_addr, out3_addr,
                      mem_ranges=((SCRATCH_BASE, 0x200),))


def test_ray_and_sphere_primitives(h: DifferentialHarness):
    h.categories.append("COL_Sphere & MISC ray intersections: RaySphere, RayPlane, MISC_RayPlane, SphereSphereSweep, SphereIntersectPlane")
    sphere_addr = SCRATCH_BASE + 0x40
    sphere2_addr = SCRATCH_BASE + 0x60
    orig_addr = SCRATCH_BASE + 0x80
    dir_addr = SCRATCH_BASE + 0xA0
    hit_addr = SCRATCH_BASE + 0xC0
    dist_addr = SCRATCH_BASE + 0xE0
    plane_addr = SCRATCH_BASE + 0x100
    tri_addr = SCRATCH_BASE + 0x140

    # Ray-sphere cases: direct hit, miss, tangent/grazing, origin inside sphere, ray pointing away, threshold 0.001f neighbors
    ray_sphere_cases = [
        # Standard hit along +X
        ((2.0, 10.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
        # Miss (disc < 0.001f)
        ((2.0, 10.0, 5.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
        # Grazing near disc == 0.001f
        ((2.0, 10.0, 1.9995, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
        ((2.0, 10.0, 1.9999, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
        # Origin inside sphere (radius - dist > 0.001f) with proj < 0.001f
        ((5.0, 0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
        # Origin just inside/outside sphere boundary (radius - dist around 0.001f)
        ((5.0, 0.0, 0.0, 0.0), (4.9985, 0.0, 0.0), (-1.0, 0.0, 0.0)),
        ((5.0, 0.0, 0.0, 0.0), (4.9995, 0.0, 0.0), (1.0, 0.0, 0.0)),
        # Ray pointing away from outside sphere
        ((2.0, 10.0, 0.0, 0.0), (0.0, 0.0, 0.0), (-1.0, 0.0, 0.0)),
    ]
    for _ in range(150):
        ray_sphere_cases.append((
            (h.rng.uniform(0.5, 8.0), h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0)),
            (h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0), h.rng.uniform(-20.0, 20.0)),
            (h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0)),
        ))

    for sp, orig, d in ray_sphere_cases:
        h.reset_scratch(0x200)
        h.write_both(sphere_addr, pack_sphere(*sp))
        h.write_both(orig_addr, pack_vec3(*orig))
        h.write_both(dir_addr, pack_vec3(*d))
        h.compare("COL_GetRaySphereIntersection__FP10COL_SPHEREP5Vec3FN21Pf",
                  sphere_addr, orig_addr, dir_addr, hit_addr, dist_addr,
                  mem_ranges=((SCRATCH_BASE, 0x120),))

    # Ray-plane cases for both COL_GetRayPlaneIntersection and MISC_GetRayPlaneIntersection
    ray_plane_cases = [
        # Orthogonal hit
        ((0.0, 1.0, 0.0, 0.0), (2.0, 10.0, -3.0), (0.0, -1.0, 0.0)),
        # Parallel (denom == 0)
        ((0.0, 1.0, 0.0, 0.0), (2.0, 10.0, -3.0), (1.0, 0.0, 0.0)),
        # Near threshold |denom| around 0.001f
        ((0.0, 1.0, 0.0, -5.0), (0.0, 0.0, 0.0), (1.0, 0.0009, 0.0)),
        ((0.0, 1.0, 0.0, -5.0), (0.0, 0.0, 0.0), (1.0, 0.0011, 0.0)),
        ((0.0, 1.0, 0.0, -5.0), (0.0, 0.0, 0.0), (1.0, -0.0009, 0.0)),
        ((0.0, 1.0, 0.0, -5.0), (0.0, 0.0, 0.0), (1.0, -0.0011, 0.0)),
    ]
    for _ in range(150):
        ray_plane_cases.append((
            (h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0), h.rng.uniform(-50.0, 50.0)),
            (h.rng.uniform(-50.0, 50.0), h.rng.uniform(-50.0, 50.0), h.rng.uniform(-50.0, 50.0)),
            (h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0), h.rng.uniform(-1.0, 1.0)),
        ))

    for pl, orig, d in ray_plane_cases:
        h.reset_scratch(0x200)
        h.write_both(plane_addr, pack_plane(*pl))
        h.write_both(orig_addr, pack_vec3(*orig))
        h.write_both(dir_addr, pack_vec3(*d))
        h.compare("COL_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21",
                  plane_addr, orig_addr, dir_addr, hit_addr,
                  mem_ranges=((SCRATCH_BASE, 0x140),))
        h.reset_scratch(0x200)
        h.write_both(plane_addr, pack_plane(*pl))
        h.write_both(orig_addr, pack_vec3(*orig))
        h.write_both(dir_addr, pack_vec3(*d))
        h.compare("MISC_GetRayPlaneIntersection__FP9PLANE_EQNP5Vec3FN21Pf",
                  plane_addr, orig_addr, dir_addr, hit_addr, dist_addr,
                  mem_ranges=((SCRATCH_BASE, 0x140),))

    # Sphere-sphere sweep tests: head-on hit, miss, initially overlapping (c < 0), separating (b >= 0),
    # tiny velocity clamped to zero (<= 0.001f), NULL velA or NULL velB, hit at t > 1
    sweep_cases = [
        # Head-on collision at t = 0.5
        ((1.0, 0.0, 0.0, 0.0), (4.0, 0.0, 0.0), (1.0, 4.0, 0.0, 0.0), (-4.0, 0.0, 0.0)),
        # Already overlapping (c < 0) and approaching
        ((2.0, 0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 3.0, 0.0, 0.0), (-1.0, 0.0, 0.0)),
        # Separating (b >= 0)
        ((1.0, 0.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (1.0, 4.0, 0.0, 0.0), (2.0, 0.0, 0.0)),
        # Tiny velocity below 0.001f lenSq threshold
        ((1.0, 0.0, 0.0, 0.0), (0.01, 0.01, 0.01), (1.0, 1.5, 0.0, 0.0), (0.0, 0.0, 0.0)),
        # NULL velB
        ((1.0, 0.0, 0.0, 0.0), (6.0, 0.0, 0.0), (1.0, 4.0, 0.0, 0.0), None),
        # NULL velA
        ((1.0, 0.0, 0.0, 0.0), None, (1.0, 4.0, 0.0, 0.0), (-6.0, 0.0, 0.0)),
        #Both NULL
        ((1.0, 0.0, 0.0, 0.0), None, (1.0, 4.0, 0.0, 0.0), None),
        # Too far to hit within t in [0, 1]
        ((1.0, 0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (1.0, 10.0, 0.0, 0.0), (-2.0, 0.0, 0.0)),
    ]
    for _ in range(150):
        sweep_cases.append((
            (h.rng.uniform(0.5, 4.0), h.rng.uniform(-10.0, 10.0), h.rng.uniform(-10.0, 10.0), h.rng.uniform(-10.0, 10.0)),
            (h.rng.uniform(-8.0, 8.0), h.rng.uniform(-8.0, 8.0), h.rng.uniform(-8.0, 8.0)),
            (h.rng.uniform(0.5, 4.0), h.rng.uniform(-10.0, 10.0), h.rng.uniform(-10.0, 10.0), h.rng.uniform(-10.0, 10.0)),
            (h.rng.uniform(-8.0, 8.0), h.rng.uniform(-8.0, 8.0), h.rng.uniform(-8.0, 8.0)),
        ))

    for spA, vA, spB, vB in sweep_cases:
        h.reset_scratch(0x200)
        h.write_both(sphere_addr, pack_sphere(*spA))
        h.write_both(sphere2_addr, pack_sphere(*spB))
        va_ptr = 0
        vb_ptr = 0
        if vA is not None:
            va_ptr = orig_addr
            h.write_both(va_ptr, pack_vec3(*vA))
        if vB is not None:
            vb_ptr = dir_addr
            h.write_both(vb_ptr, pack_vec3(*vB))
        h.compare("COL_DoSphereSphereSweepTest__FP10COL_SPHEREP5Vec3FT0T1",
                  sphere_addr, va_ptr, sphere2_addr, vb_ptr,
                  mem_ranges=((SCRATCH_BASE, 0x120),))

    # COL_DoesSphereIntersectPlane cases: plane distance > radius, plane distance <= radius & edge inside/outside
    tri_bytes = make_col_tri((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 0.0, 10.0))
    intersect_spheres = [
        (2.0, 3.0, 1.0, 3.0),    # Intersects face & edge within radius
        (2.0, 0.0, 1.0, 0.0),    # Near vertex (0,0,0), dist = 1 < 2
        (2.0, 0.0, 2.0, 0.0),    # Exactly at planeDist == radius, distSq == radius^2 (strict < returns 0)
        (2.0, 0.0, 2.5, 0.0),    # Outside planeDist > radius
        (2.0, 20.0, 0.5, 20.0),  # Within plane distance, but far from triangle edges
        (5.0, 3.0, -1.5, 3.0),   # Negative planeDist within radius
    ]
    for _ in range(100):
        intersect_spheres.append((
            h.rng.uniform(0.5, 8.0),
            h.rng.uniform(-5.0, 15.0),
            h.rng.uniform(-5.0, 5.0),
            h.rng.uniform(-5.0, 15.0),
        ))
    for sp in intersect_spheres:
        h.reset_scratch(0x200)
        h.write_both(sphere_addr, pack_sphere(*sp))
        h.write_both(tri_addr, tri_bytes)
        h.compare("COL_DoesSphereIntersectPlane__FP10COL_SPHEREP7COL_TRI",
                  sphere_addr, tri_addr, mem_ranges=((SCRATCH_BASE, 0x200),))


def test_sphere_plane_and_shadow(h: DifferentialHarness):
    h.categories.append("COL_DoSpherePlaneCollision & MISC_GetShadowGroundPoint: face/edge hits, slide, steep/flat ground, event 0x200")
    # Set up a live CEventManager at GLOB_BASE + 0x1000 with a PowerPC callback stub at GLOB_BASE + 0x1800
    # that records (r3=event, r4=arg1, r5=arg2) to SCRATCH_BASE + 0x330..0x33C.
    evt_mgr_addr = GLOB_BASE + 0x1000
    cb_stub_addr = GLOB_BASE + 0x1800
    evt_log_addr = SCRATCH_BASE + 0x330
    cb_code = struct.pack(
        ">6I",
        0x3D600000 | ((evt_log_addr >> 16) & 0xFFFF),  # lis r11, evt_log_addr@h
        0x616B0000 | (evt_log_addr & 0xFFFF),          # ori r11, r11, evt_log_addr@l
        0x906B0000,                                    # stw r3, 0(r11)
        0x908B0004,                                    # stw r4, 4(r11)
        0x90AB0008,                                    # stw r5, 8(r11)
        0x4E800020,                                    # blr
    )
    h.write_both(cb_stub_addr, cb_code)
    h.write_both(G_PGAMEGLOB_ADDR, struct.pack(">I", GLOB_BASE))
    h.write_both(GLOB_BASE + 0x2D884, struct.pack(">I", evt_mgr_addr))
    h.write_both(evt_mgr_addr, b"\x00" * 0x1BC)
    h.write_both(evt_mgr_addr + 0x04, struct.pack(">I", 1))  # handlerUsed[0] = 1
    h.write_both(evt_mgr_addr + 0x54, struct.pack(">II", 0xFFFFFFFF, cb_stub_addr))

    list_addr = SCRATCH_BASE + 0x100
    tris_addr = SCRATCH_BASE + 0x200
    sphere_addr = SCRATCH_BASE + 0x40
    vel_addr = SCRATCH_BASE + 0x60
    slide_addr = SCRATCH_BASE + 0x80
    list_idx_addr = SCRATCH_BASE + 0xA0
    ground_flag_addr = SCRATCH_BASE + 0xB0
    hit_pt_addr = SCRATCH_BASE + 0xC0
    norm_addr = SCRATCH_BASE + 0xD0
    dist_addr = SCRATCH_BASE + 0xE0

    # Build a multi-list triangle set covering:
    # Tri 0: flat ground at Y=0 (normal=(0,1,0), ny=1.0 >= 0.85)
    # Tri 1: steep slope/wall (normal=(-0.8, 0.6, 0.0), ny=0.6 < 0.85)
    # Tri 2: event trigger triangle (surfaceType=1, eventId=7)
    # Tri 3: elevated platform at Y=5 for edge collision and shadow ground testing
    t0 = make_col_tri((-20.0, 0.0, -20.0), (-20.0, 0.0, 20.0), (20.0, 0.0, 0.0), surface_type=0)
    t1 = make_col_tri((5.0, 0.0, -10.0), (5.0, 0.0, 10.0), (11.0, 8.0, 0.0), surface_type=2, force_normal=(-0.8, 0.6, 0.0))
    t2 = make_col_tri((-5.0, 0.0, -5.0), (-5.0, 10.0, -5.0), (-5.0, 0.0, 5.0), surface_type=1, event_id=7, force_normal=(1.0, 0.0, 0.0))
    t3 = make_col_tri((0.0, 5.0, 0.0), (0.0, 5.0, 6.0), (6.0, 5.0, 0.0), surface_type=3)

    def setup_tri_lists():
        h.write_both(tris_addr + 0 * 0x44, t0)
        h.write_both(tris_addr + 1 * 0x44, t1)
        h.write_both(tris_addr + 2 * 0x44, t2)
        h.write_both(tris_addr + 3 * 0x44, t3)
        # 2 lists: list 0 has 3 tris, list 1 has 1 tri
        header = struct.pack(">BBBBIIII", 2, 0, 0, 0, 3, tris_addr, 1, tris_addr + 3 * 0x44)
        h.write_both(list_addr, header)

    # Test MISC_GetShadowGroundPoint across hits and misses (including aliased outHitPoint == outNormal)
    shadow_origins = [
        (1.0, 10.0, 1.0),   # Hits elevated platform t3 at Y=5 before t0 at Y=0
        (-5.0, 10.0, 0.0),  # Hits ground t0 at Y=0
        (50.0, 10.0, 50.0), # Misses all triangles
        (1.0, -2.0, 1.0),   # Below all triangles (t < 0)
    ]
    for _ in range(60):
        shadow_origins.append((
            h.rng.uniform(-25.0, 25.0),
            h.rng.uniform(-5.0, 20.0),
            h.rng.uniform(-25.0, 25.0),
        ))
    for orig in shadow_origins:
        h.reset_scratch(0x400)
        setup_tri_lists()
        h.write_both(vel_addr, pack_vec3(*orig))
        h.compare("MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf",
                  list_addr, vel_addr, hit_pt_addr, norm_addr, dist_addr,
                  mem_ranges=((SCRATCH_BASE, 0x350),))
        # Also test with aliased hit_pt_addr == norm_addr (as done by COL_DoSpherePlaneCollision)
        setup_tri_lists()
        h.write_both(vel_addr, pack_vec3(*orig))
        h.compare("MISC_GetShadowGroundPoint__FP16COLTRIANGLE_LISTP5Vec3FN21Pf",
                  list_addr, vel_addr, hit_pt_addr, hit_pt_addr, dist_addr,
                  mem_ranges=((SCRATCH_BASE, 0x350),))

    # Test COL_DoSpherePlaneCollision across all branches:
    sphere_plane_cases = [
        # 1. Tiny velocity (<= 1e-6f) early exit
        ((1.5, 0.0, 2.0, 0.0), (0.0001, -0.0001, 0.0), True, True, True),
        # 2. Direct face hit onto flat ground (ny >= 0.85 -> slide zeroed when checkGround=1)
        ((1.5, 0.0, 2.0, 0.0), (1.0, -2.0, 0.5), True, True, True),
        ((1.5, 0.0, 2.0, 0.0), (1.0, -2.0, 0.5), True, False, True),
        ((1.5, 0.0, 2.0, 0.0), (1.0, -2.0, 0.5), True, True, False),
        ((1.5, 0.0, 2.0, 0.0), (1.0, -2.0, 0.5), False, False, False),
        # 3. Initially penetrating flat ground (startPen > 0.001f)
        ((1.5, 0.0, 1.2, 0.0), (0.5, -1.0, 0.0), True, True, True),
        # 4. Steep slope face hit (ny = 0.6 < 0.85 -> sets *outGroundFlag = 1 when checkGround=1)
        ((1.5, 6.0, 3.0, 0.0), (3.0, -1.0, 0.0), True, True, True),
        # 5. Edge collision against platform t3 (bestInTri == 0) with checkGround=1 and checkGround=0
        ((1.5, -0.8, 5.2, 2.0), (1.5, -0.5, 0.0), True, True, True),
        ((1.5, -0.8, 5.2, 2.0), (1.5, -0.5, 0.0), True, False, True),
        # 6. Event surfaceType == 1 trigger with velMag >= 1.0f and velMag < 1.0f
        ((1.5, -3.8, 3.0, 0.0), (-2.0, 0.0, 0.0), True, True, True),
        ((1.5, -3.8, 3.0, 0.0), (-0.5, 0.0, 0.0), True, True, True),
    ]
    for _ in range(120):
        sphere_plane_cases.append((
            (h.rng.uniform(0.8, 3.0), h.rng.uniform(-8.0, 8.0), h.rng.uniform(0.2, 8.0), h.rng.uniform(-8.0, 8.0)),
            (h.rng.uniform(-4.0, 4.0), h.rng.uniform(-4.0, 2.0), h.rng.uniform(-4.0, 4.0)),
            h.rng.choice([True, False]),
            h.rng.choice([True, False]),
            h.rng.choice([True, False]),
        ))

    for idx, (sp, vel, want_slide, chk_ground, app_slide) in enumerate(sphere_plane_cases):
        h.reset_scratch(0x400)
        h.write_both(evt_log_addr, struct.pack(">3I", 0, 0, 0))
        setup_tri_lists()
        h.write_both(sphere_addr, pack_sphere(*sp, unk0=3, unk2=5))
        h.write_both(vel_addr, pack_vec3(*vel))
        s_ptr = slide_addr if want_slide else 0
        l_ptr = list_idx_addr if want_slide else 0
        h.compare(
            "COL_DoSpherePlaneCollision__FP10COL_SPHEREP5Vec3FP16COLTRIANGLE_LISTT1PUcbT5Pb",
            sphere_addr, vel_addr, list_addr, s_ptr, l_ptr,
            1 if chk_ground else 0, 1 if app_slide else 0, ground_flag_addr,
            mem_ranges=((SCRATCH_BASE, 0x350),),
        )
        if idx == 9:
            # Verify event 0x200 was dispatched with arg1=7, arg2=(5 << 16) | 3
            logged = struct.unpack(">3I", h.original.cpu.mem_read(evt_log_addr, 12))
            assert logged == (0x200, 7, (5 << 16) | 3), f"Expected event 0x200 dispatch, got {logged}"
        elif idx == 10:
            # velMag < 1.0f must not dispatch event 0x200
            logged = struct.unpack(">3I", h.original.cpu.mem_read(evt_log_addr, 12))
            assert logged == (0, 0, 0), f"Expected no event 0x200 dispatch for velMag < 1.0f, got {logged}"


def test_environment_collision_helpers(h: DifferentialHarness):
    h.categories.append("CEnvironment: func_8002C1A0, IsSphereInCrusha, DoPreThrowCollisionCheck, ENV_DoLandscapeCollisions, ConstructObjectColTri")
    h.write_both(G_PGAMEGLOB_ADDR, struct.pack(">I", GLOB_BASE))

    # 1. IsSphereInCrusha
    match_state_addr = GLOB_BASE + 0x2000
    h.write_both(GLOB_BASE + 0x518, struct.pack(">I", match_state_addr))
    sphere_addr = SCRATCH_BASE + 0x40

    crusha_cases = [
        (2, 1.0, 20.0, 10.0, 100.0),  # Inside all bounds in arena 2
        (1, 1.0, 20.0, 10.0, 100.0),  # Wrong arenaId != 2
        (2, 1.0, 20.0, 25.0, 100.0),  # y - r > 23.0
        (2, 1.0, 20.0, 10.0, 144.5),  # z + r > 145.0
        (2, 1.0, 20.0, 10.0, 80.5),   # z - r < 80.0
        (2, 1.0, 44.5, 10.0, 100.0),  # x + r > 45.0
        (2, 1.0, 0.5, 10.0, 100.0),   # x - r < 0.0
        # Exact boundary values
        (2, 2.0, 20.0, 25.0, 100.0),  # y - r == 23.0
        (2, 2.0, 20.0, 10.0, 143.0),  # z + r == 145.0
        (2, 2.0, 20.0, 10.0, 82.0),   # z - r == 80.0
        (2, 2.0, 43.0, 10.0, 100.0),  # x + r == 45.0
        (2, 2.0, 2.0, 10.0, 100.0),   # x - r == 0.0
    ]
    for _ in range(30):
        crusha_cases.append((
            h.rng.choice([0, 1, 2, 2, 2]),
            h.rng.uniform(0.5, 5.0),
            h.rng.uniform(-5.0, 50.0),
            h.rng.uniform(0.0, 30.0),
            h.rng.uniform(75.0, 150.0),
        ))
    for arena_id, r, x, y, z in crusha_cases:
        h.write_both(match_state_addr + 0x5BD, struct.pack(">B", arena_id))
        h.write_both(sphere_addr, pack_sphere(r, x, y, z))
        h.compare("IsSphereInCrusha__12CEnvironmentP10COL_SPHERE",
                  ENV_BASE, sphere_addr, mem_ranges=((SCRATCH_BASE, 0x80),))

    # 2. ConstructObjectColTri and func_8002C1A0
    obj_info_valid = GLOB_BASE + 0x3000
    obj_info_none = GLOB_BASE + 0x3100
    h.write_both(obj_info_valid + 0x7E, struct.pack(">b", 1))
    h.write_both(obj_info_none + 0x7E, struct.pack(">b", -1))

    # Group 1 template triangles in g_pGameGlob
    grp_tris_addr = GLOB_BASE + 0x4000
    gt0 = make_col_tri((-2.0, 0.0, -2.0), (-2.0, 0.0, 2.0), (2.0, 0.0, 0.0))
    gt1 = make_col_tri((0.0, 0.0, 0.0), (0.0, 4.0, 0.0), (0.0, 0.0, 4.0))
    h.write_both(grp_tris_addr, gt0 + gt1)
    h.write_both(GLOB_BASE + 0x2D8 + 1 * 12, pack_vec3(1.5, -0.5, 2.25))
    h.write_both(GLOB_BASE + 0x440 + 1 * 8, struct.pack(">II", 2, grp_tris_addr))

    obj0_addr = ENV_BASE + 0x22AC
    obj1_addr = ENV_BASE + 0x22AC + 0x1BB0
    pos_addr = SCRATCH_BASE + 0x40
    rot_addr = SCRATCH_BASE + 0x60

    for px, py, pz in [(10.0, 5.0, -3.0), (-12.5, 0.0, 8.75), (0.0, -4.25, 19.5)]:
        h.write_both(pos_addr, pack_vec3(px, py, pz))
        h.write_both(rot_addr, pack_vec3(0.0, 45.0, 0.0))
        h.write_both(obj0_addr + 0x1B94, struct.pack(">I", obj_info_valid))
        h.compare("ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2",
                  ENV_BASE, obj0_addr, pos_addr, rot_addr,
                  mem_ranges=((obj0_addr + 0x1128, 2 * 0x44), (obj0_addr + 0x1B90, 0x18)))

    # Test ConstructObjectColTri with colGroupIndex == -1
    h.write_both(obj1_addr + 0x1B94, struct.pack(">I", obj_info_none))
    h.write_both(obj1_addr + 0x1B9C, struct.pack(">I", 99))
    h.compare("ConstructObjectColTri__12CEnvironmentP6OBJECTP5Vec3FT2",
              ENV_BASE, obj1_addr, pos_addr, rot_addr,
              mem_ranges=((obj1_addr + 0x1B90, 0x18),))

    # Test func_8002C1A0 populating CEnvironment.colTriList from staticTriEntry and 50 objects
    static_entry_addr = GLOB_BASE + 0x2CC
    static_tris_addr = GLOB_BASE + 0x5000
    st0 = make_col_tri((-50.0, 0.0, -50.0), (-50.0, 0.0, 50.0), (50.0, 0.0, 0.0))
    st1 = make_col_tri((10.0, 0.0, -10.0), (10.0, 10.0, -10.0), (10.0, 0.0, 10.0), surface_type=0, force_normal=(-1.0, 0.0, 0.0))
    st2 = make_col_tri((-10.0, 0.0, -10.0), (-10.0, 10.0, -10.0), (-10.0, 0.0, 10.0), surface_type=3, force_normal=(1.0, 0.0, 0.0))
    h.write_both(static_tris_addr, st0 + st1 + st2)
    h.write_both(static_entry_addr, struct.pack(">II", 3, static_tris_addr))
    h.write_both(ENV_BASE + 0x2224, struct.pack(">I", static_entry_addr))

    for active_set in [(0, 7, 23), (2, 5, 19, 31, 49), ()]:
        for i in range(50):
            o_addr = ENV_BASE + 0x22AC + i * 0x1BB0
            if i in active_set:
                h.write_both(o_addr + 0x1BA4, struct.pack(">B", 3))
                h.write_both(o_addr + 0x1B94, struct.pack(">I", obj_info_valid))
                h.write_both(o_addr + 0x1B9C, struct.pack(">I", 2))
            elif i == 1:
                h.write_both(o_addr + 0x1BA4, struct.pack(">B", 3))
                h.write_both(o_addr + 0x1B94, struct.pack(">I", obj_info_none))
                h.write_both(o_addr + 0x1B9C, struct.pack(">I", 0))
            else:
                h.write_both(o_addr + 0x1BA4, struct.pack(">B", 0))
        h.compare("func_8002C1A0", ENV_BASE, mem_ranges=((ENV_BASE + 0x2224, 0x88),))

    # 3. DoPreThrowCollisionCheck (uses entries[0] static triangles and f1 = maxDist)
    orig_addr = SCRATCH_BASE + 0x40
    dir_addr = SCRATCH_BASE + 0x60
    prethrow_cases = [
        # Hits wall st1 at x=10 (t = 6.0 < maxDist = 10.0) -> pulls origin back along -dir
        ((4.0, 2.0, -2.0), (1.0, 0.0, 0.0), 10.0),
        # Wall is beyond maxDist (t = 6.0 >= maxDist = 4.0) -> no hit
        ((4.0, 2.0, -2.0), (1.0, 0.0, 0.0), 4.0),
        # Ray pointing away (t < 0) -> no hit
        ((4.0, 2.0, -2.0), (-1.0, 0.0, 0.0), 10.0),
        # Hits wall st2 at x=-10 (t = 3.0 < maxDist = 8.0)
        ((-7.0, 2.0, -2.0), (-1.0, 0.0, 0.0), 8.0),
        # Hits ground st0 at y=0 (t = 2.0 < maxDist = 5.0)
        ((0.0, 2.0, 0.0), (0.0, -1.0, 0.0), 5.0),
    ]
    for orig, d, max_d in prethrow_cases:
        h.reset_scratch(0x100)
        h.write_both(orig_addr, pack_vec3(*orig))
        h.write_both(dir_addr, pack_vec3(*d))
        h.compare("DoPreThrowCollisionCheck__12CEnvironmentP5Vec3FT1f",
                  ENV_BASE, orig_addr, dir_addr, fargs=(max_d,),
                  mem_ranges=((SCRATCH_BASE, 0x100),))

    # 4. ENV_DoLandscapeCollisions (including recursive slide, non-recursive slide, depth > 4 cutoff,
    # wall flag 0x8, surfaceType 3 flag 0x10, ground flag 0x1000, NULL optional outputs)
    h.write_both(ENV_BASE + 0x2228, struct.pack(">BBBBII", 1, 0, 0, 0, 3, static_tris_addr))
    h.write_both(ENV_BASE + 0x1FF4, struct.pack(">I", 1))  # allowSlide = 1

    sp_addr = SCRATCH_BASE + 0x40
    vel_addr = SCRATCH_BASE + 0x60
    flags_addr = SCRATCH_BASE + 0x80
    surf_addr = SCRATCH_BASE + 0x90
    norm_addr = SCRATCH_BASE + 0xA0

    env_col_cases = [
        # Hit wall st1 (normal=(-1,0,0), |ny|<=0.3 -> sets flag 0x8 and ground flag 0x1000 when checkGround=1)
        ((1.5, 9.0, 2.0, -2.0), (2.0, -0.5, 0.0), 1, 1, 0, 1, True),
        ((1.5, 9.0, 2.0, -2.0), (2.0, -0.5, 0.0), 1, 0, 0, 1, True),
        # Hit wall st1 at recursion depth == 4 (recurses once more) vs depth == 5 (stops recursion)
        ((1.5, 9.0, 1.0, -2.0), (2.0, -1.5, 0.0), 1, 1, 4, 1, True),
        ((1.5, 9.0, 1.0, -2.0), (2.0, -1.5, 0.0), 1, 1, 5, 1, True),
        # Hit wall st1 with NULL outSurfaceType and NULL outNormal
        ((1.5, 9.0, 2.0, -2.0), (2.0, -0.5, 0.0), 1, 1, 0, 1, False),
        # Hit special surface st2 (surfaceType == 3 -> sets flag 0x10, skips 0.3 wall check)
        ((1.5, -9.0, 2.0, -2.0), (-2.0, -0.5, 0.0), 1, 1, 0, 0, True),
        # Hit flat ground st0 (normal=(0,1,0))
        ((1.5, 0.0, 1.0, 0.0), (1.0, -2.0, 0.0), 1, 1, 0, 1, True),
        # Miss all triangles
        ((1.5, 0.0, 20.0, 0.0), (1.0, 0.0, 0.0), 1, 1, 0, 1, True),
    ]
    for sp, vel, do_slide, allow_rec, depth, chk_ground, use_opt in env_col_cases:
        h.reset_scratch(0x180)
        h.write_both(sp_addr, pack_sphere(*sp))
        h.write_both(vel_addr, pack_vec3(*vel))
        h.write_both(flags_addr, struct.pack(">I", 0))
        h.write_both(surf_addr, struct.pack(">B", 0xFF))
        s_out = surf_addr if use_opt else 0
        n_out = norm_addr if use_opt else 0
        h.compare(
            "ENV_DoLandscapeCollisions__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3",
            ENV_BASE, sp_addr, vel_addr, do_slide, allow_rec, depth, flags_addr, s_out,
            stack_words=(n_out, chk_ground),
            mem_ranges=((SCRATCH_BASE, 0x120),),
        )


def test_player_hazard_and_shadow_primitives(h: DifferentialHarness):
    h.categories.append("Player, Hazard, Projectile, and Shadow Primitives: DoPlayerPlayerCollisionTest, ENV_DoLandscapeCollisionsWithPlayerPlayerTest, DoPlayerFlamerCollision, ProjectileObjectHitsOtherObject, SurfaceType/Force, MISC_CalculateSimpleShadow, MISC_InitialiseShadow, MISC_RenderShadow")

    # 1. Surface Type and Surface Force
    for p_idx in (0, 1, 2, 3):
        for s_type in (0, 1, 3, 5, 255):
            h.compare("ENV_SetPlayersCurrentSurfaceType__FUcUc", p_idx, s_type,
                      mem_ranges=((LBL_801A5C28_ADDR, 4),))
            h.compare("ENV_GetCurrentSurfaceType__FUc", p_idx,
                      mem_ranges=((LBL_801A5C28_ADDR, 4),))

    force_out = SCRATCH_BASE + 0x40
    for fx, fy, fz in [(0.0, 0.0, 0.0), (1.5, -2.0, 3.25), (-10.0, 50.0, -0.5)]:
        h.write_both(LBL_801A5C2C_ADDR, pack_vec3(fx, fy, fz))
        h.compare("ENV_GetCurrentSurfaceForce__FP5Vec3FUc", force_out, 0,
                  mem_ranges=((force_out, 12),))

    # 2. MISC_CalculateSimpleShadow
    shadow_addr = SCRATCH_BASE + 0x100
    orig_addr = SCRATCH_BASE + 0x40
    h.write_both(G_PGAMEGLOB_ADDR, struct.pack(">I", GLOB_BASE))
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", ENV_BASE))
    static_tris_addr = GLOB_BASE + 0x5000
    st0 = make_col_tri((-50.0, 0.0, -50.0), (-50.0, 0.0, 50.0), (50.0, 0.0, 0.0))
    h.write_both(static_tris_addr, st0)
    h.write_both(ENV_BASE + 0x2228, struct.pack(">BBBBII", 1, 0, 0, 0, 1, static_tris_addr))

    shadow_cases = [
        (0.0, 10.0, 0.0),
        (0.0, -5.0, 0.0),
        (100.0, 10.0, 100.0),
        (5.0, 0.5, -2.0),
    ]
    for ox, oy, oz in shadow_cases:
        h.reset_scratch(0x200)
        h.write_both(orig_addr, pack_vec3(ox, oy, oz))
        h.compare("MISC_CalculateSimpleShadow__FP5Vec3FP13SIMPLE_SHADOW",
                  orig_addr, shadow_addr,
                  mem_ranges=((shadow_addr + 0x90, 0x40),))

    # 2B. MISC_InitialiseShadow: all resource types plus the invalid-type fast path.
    resource_keys = (0x31594C50, 0x32594C50, 0x33594C50,
                     0x34594C50, 0x324A424F, 0x314A424F)
    model_addr = 0x813B1000
    geometry_row = bytearray(h.rng.randbytes(0x9C))
    geometry_row[:4] = struct.pack(">I", model_addr)
    h.write_both(model_addr, b"\0" * 0x40)
    h.write_both(model_addr + 0x2C, struct.pack(">f", 1.75))
    h.write_both(0x801AB980, struct.pack(">II", 1, 0))
    h.write_both(0x801AB988, struct.pack(">I", 0x813B0000))
    for shadow_type, resource_key in enumerate(resource_keys):
        geometry_row[4:8] = struct.pack(">I", resource_key)
        h.write_both(0x813B0000, bytes(geometry_row))
        h.write_both(shadow_addr, h.rng.randbytes(0xD0))
        h.compare("MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff",
                  shadow_addr, shadow_type,
                  fargs=(12.0 + shadow_type, 0.75, 1.25),
                  mem_ranges=((shadow_addr, 0xD0),))
    for invalid_type in (6, 0x7F, 0xFF):
        h.write_both(shadow_addr, h.rng.randbytes(0xD0))
        h.compare("MISC_InitialiseShadow__FP13SIMPLE_SHADOWUcfff",
                  shadow_addr, invalid_type, fargs=(20.0, 2.0, 3.0),
                  mem_ranges=((shadow_addr, 0xD0),))

    # 2C. MISC_RenderShadow: grounded, missing-ground, near/far and signed-distance paths.
    shadow_addr = SCRATCH_BASE + 0x100
    model_addr = 0x813B1000
    h.write_both(model_addr, b"\0" * 0x40)
    h.write_both(model_addr + 0x30, struct.pack(">I", 2))  # stop the downstream PSR record walk
    shadow_cases = (
        (0, 0.0, 2.0, 0.0, 1),
        (1, 0.0, 2.0, 0.0, 0),
        (1, 0.0, 2.0, -1.0, 1),
        (1, 0.0, 2.0, 1.0, 1),
        (1, 20.0, 2.0, 10.0, 1),
        (1, 20.0, 2.0, -10.0, 1),
        (1, 8.0, 2.0, 4.0, 1),
        (1, 5.0, 2.0, 2.0, 1),
    )
    for grounded, height, radius, distance, previous_alpha in shadow_cases:
        h.reset_scratch(0x300)
        h.write_both(shadow_addr, b"\0" * 0xD0)
        h.write_both(shadow_addr, struct.pack(">I", model_addr))
        h.write_both(shadow_addr + 0x9C, pack_vec3(2.0, 4.0, -3.0))
        h.write_both(shadow_addr + 0xA8, pack_vec3(0.0, 1.0, 0.0))
        h.write_both(shadow_addr + 0xB4, struct.pack(">fff", height, radius, distance))
        h.write_both(shadow_addr + 0xC4, struct.pack(">fI", 1.25, grounded))
        h.write_both(shadow_addr + 0xCD, struct.pack(">B", previous_alpha))
        h.compare("MISC_RenderShadow__FP13SIMPLE_SHADOW", shadow_addr, 3,
                  fargs=(0.8,), mem_ranges=((shadow_addr, 0xD0),))

    # Exercise the downstream geometry alpha update over a real record list.
    entry_list = GLOB_BASE + 0x18000
    h.write_both(model_addr, b"\0" * 0x40)
    h.write_both(model_addr + 0x20, struct.pack(">II", entry_list, 1))
    h.write_both(model_addr + 0x30, struct.pack(">I", 0))
    h.write_both(entry_list, b"\0" * 0x18)
    for previous_alpha, opacity, step in ((0, 0.8, 3), (10, 0.8, 3), (200, 0.25, 3), (0, 2.0, 255)):
        h.write_both(shadow_addr, b"\0" * 0xD0)
        h.write_both(shadow_addr, struct.pack(">I", model_addr))
        h.write_both(shadow_addr + 0x9C, pack_vec3(2.0, 4.0, -3.0))
        h.write_both(shadow_addr + 0xA8, pack_vec3(0.0, 1.0, 0.0))
        h.write_both(shadow_addr + 0xB4, struct.pack(">fff", 20.0, 2.0, 10.0))
        h.write_both(shadow_addr + 0xC4, struct.pack(">fI", 1.25, 1))
        h.write_both(shadow_addr + 0xCD, struct.pack(">B", previous_alpha))
        h.write_both(entry_list + 0x14, struct.pack(">I", 0))
        h.compare("MISC_RenderShadow__FP13SIMPLE_SHADOW", shadow_addr, step,
                  fargs=(opacity,), mem_ranges=((shadow_addr, 0xD0),
                                                (model_addr, 0x40),
                                                (entry_list, 0x18)))

    # Initialize spline control data from path points; helper executes unchanged on both sides.
    spline_addr = SCRATCH_BASE + 0x400
    path_addr = GLOB_BASE + 0x14000
    for count in (3, 4, 5, 8, 16, 32):
        h.reset_scratch(0x1400)
        h.write_both(path_addr, b"\0" * 0x300)
        points = []
        for i in range(count):
            point = (((i * 17) % 13 - 6) * 0.37 + i * i * 0.11,
                     ((i * 11) % 7 - 3) * 1.3 + i * 0.07,
                     ((i * i * 5) % 19 - 9) * 0.29 - i * 0.13)
            points.append(point)
            h.write_both(path_addr + i * 12, pack_vec3(*point))
        h.write_both(path_addr + 0x2D0, struct.pack(">B", count))
        h.write_both(spline_addr, b"\xA5" * 0xB3C)
        h.write_both(spline_addr, struct.pack(">I", path_addr))
        h.write_both(spline_addr + 0x10, b"".join(pack_vec3(*p) for p in points))
        h.compare("func_8007A04C", spline_addr,
                  mem_ranges=((spline_addr + 0x5A4, count * 12),))
        h.write_both(spline_addr, b"\xA5" * 0xB3C)
        h.compare("func_80079E4C", spline_addr, path_addr,
                  mem_ranges=((spline_addr, 4),
                              (spline_addr + 0x10, count * 12),
                              (spline_addr + 0x2E0, (count - 1) * 12),
                              (spline_addr + 0x5A4, count * 12),
                              (spline_addr + 0x874, (count - 1) * 12),
                              (spline_addr + 0xB38, 4)))
        for start, distance in ((0.0, 0.0), (0.0, 0.25),
                                (0.5, 0.6), (1.0, 1.0)):
            h.compare("func_8007A5A8", spline_addr,
                      fargs=(start, distance), mem_ranges=())
            parameter_addr = SCRATCH_BASE + 0x1200
            point_addr = SCRATCH_BASE + 0x1210
            tangent_addr = SCRATCH_BASE + 0x1220
            h.write_both(parameter_addr, struct.pack(">f", start))
            h.write_both(point_addr, b"\xCC" * 12)
            h.write_both(tangent_addr, b"\xDD" * 12)
            h.compare("func_8007A3D8", spline_addr, parameter_addr,
                      point_addr, tangent_addr, fargs=(distance,),
                      mem_ranges=((parameter_addr, 4), (point_addr, 12),
                                  (tangent_addr, 12)))
        for ready, start in ((0, 0.0), (1, -0.25), (1, float(count - 1))):
            h.write_both(spline_addr + 0xB38, struct.pack(">I", ready))
            h.write_both(parameter_addr, struct.pack(">f", start))
            h.write_both(point_addr, b"\xCC" * 12)
            h.write_both(tangent_addr, b"\xDD" * 12)
            h.compare("func_8007A3D8", spline_addr, parameter_addr,
                      point_addr, tangent_addr, fargs=(0.5,),
                      mem_ranges=((parameter_addr, 4), (point_addr, 12),
                                  (tangent_addr, 12)))
        h.write_both(spline_addr + 0xB38, struct.pack(">I", 1))

    # Read an initialized spline segment and normalize its stored direction.
    path_addr = GLOB_BASE + 0x14800
    spline_addr = SCRATCH_BASE + 0x400
    scalar_addr = SCRATCH_BASE + 0x1200
    point_addr = SCRATCH_BASE + 0x1210
    direction_addr = SCRATCH_BASE + 0x1220
    for ready, segment, count in ((1, 0, 4), (1, 2, 4), (0, 1, 4),
                                  (1, -1, 4), (1, 3, 4)):
        h.reset_scratch(0x1400)
        h.write_both(path_addr, b"\0" * 0x300)
        h.write_both(path_addr + 0x2D0, struct.pack(">B", count))
        h.write_both(spline_addr, b"\xA5" * 0xB3C)
        h.write_both(spline_addr, struct.pack(">I", path_addr))
        h.write_both(spline_addr + 0x10, b"".join(
            pack_vec3(i + 0.5, i * -2.0, 3.0 + i) for i in range(count)))
        h.write_both(spline_addr + 0x2E0, b"".join(
            pack_vec3(1.0 + i, 2.0 - i, -3.0 - i) for i in range(count)))
        h.write_both(spline_addr + 0xB38, struct.pack(">I", ready))
        h.write_both(scalar_addr, struct.pack(">f", -99.0))
        h.write_both(point_addr, b"\xCC" * 12)
        h.write_both(direction_addr, b"\xDD" * 12)
        h.compare("func_8007A30C", spline_addr, segment, scalar_addr,
                  point_addr, direction_addr,
                  mem_ranges=((scalar_addr, 4), (point_addr, 12),
                              (direction_addr, 12)))

    # 3. DoPlayerPlayerCollisionTest
    spA_addr = SCRATCH_BASE + 0x40
    velA_addr = SCRATCH_BASE + 0x60
    spB_addr = SCRATCH_BASE + 0x80

    # 3A. extraTargetId == 0x63 (only sphere B)
    h.write_both(spA_addr, pack_sphere(2.0, 0.0, 0.0, 0.0))
    h.write_both(velA_addr, pack_vec3(5.0, 0.0, 0.0))
    h.write_both(spB_addr, pack_sphere(2.0, 6.0, 0.0, 0.0))
    h.compare("DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc",
              spA_addr, velA_addr, spB_addr, 0x63,
              mem_ranges=((velA_addr, 12),))

    h.write_both(velA_addr, pack_vec3(-5.0, 0.0, 0.0))
    h.compare("DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc",
              spA_addr, velA_addr, spB_addr, 0x63,
              mem_ranges=((velA_addr, 12),))

    # 3B. extraTargetId == 0xC7 (linked player)
    other_plyr_addr = GLOB_BASE + 0x18000
    h.write_both(GLOB_BASE + 1 * 0xB400 + 0x8CD8, struct.pack(">I", other_plyr_addr))
    h.write_both(other_plyr_addr + 0xAFD0, struct.pack(">f", 3.0))
    h.write_both(other_plyr_addr + 0xB2F4, pack_vec3(0.0, 0.0, 7.0))
    h.write_both(other_plyr_addr + 0xB382, struct.pack(">B", 1))

    h.write_both(spA_addr, pack_sphere(2.0, 0.0, 0.0, 0.0, unk0=1))
    h.write_both(velA_addr, pack_vec3(0.0, 0.0, 6.0))
    h.write_both(spB_addr, pack_sphere(2.0, 20.0, 0.0, 0.0, unk0=2))
    h.compare("DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc",
              spA_addr, velA_addr, spB_addr, 0xC7,
              mem_ranges=((velA_addr, 12),))

    # 3C. extraTargetId as object index (e.g. object 3)
    obj3_addr = ENV_BASE + 0x22AC + 3 * 0x1BB0
    obj_info3 = GLOB_BASE + 0x3300
    h.write_both(obj3_addr + 0x1B94, struct.pack(">I", obj_info3))
    h.write_both(obj3_addr + 0x1B6C, pack_vec3(0.0, 0.0, 6.0))
    h.write_both(obj_info3 + 0x7B, struct.pack(">B", 1))
    h.write_both(obj_info3 + 0x7C, struct.pack(">B", 3))

    h.write_both(velA_addr, pack_vec3(0.0, 0.0, 6.0))
    h.compare("DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc",
              spA_addr, velA_addr, spB_addr, 3,
              mem_ranges=((velA_addr, 12),))

    h.write_both(obj_info3 + 0x7B, struct.pack(">B", 0))
    h.write_both(velA_addr, pack_vec3(0.0, 0.0, 6.0))
    h.compare("DoPlayerPlayerCollisionTest__FP10COL_SPHEREP5Vec3FT0Uc",
              spA_addr, velA_addr, spB_addr, 3,
              mem_ranges=((velA_addr, 12),))

    # 4. ProjectileObjectHitsOtherObject
    obj0_addr = ENV_BASE + 0x22AC + 0 * 0x1BB0
    obj4_addr = ENV_BASE + 0x22AC + 4 * 0x1BB0
    obj_info0 = GLOB_BASE + 0x3000
    obj_info4 = GLOB_BASE + 0x3400
    h.write_both(obj0_addr + 0x1B94, struct.pack(">I", obj_info0))
    h.write_both(obj4_addr + 0x1B94, struct.pack(">I", obj_info4))
    h.write_both(obj_info0 + 0x7C, struct.pack(">B", 2))
    h.write_both(obj_info4 + 0x7C, struct.pack(">B", 2))
    h.write_both(obj0_addr + 0x1B6C, pack_vec3(0.0, 0.0, 0.0))
    h.write_both(obj0_addr + 0x1B60, pack_vec3(10.0, 0.0, 0.0))
    h.write_both(obj4_addr + 0x1B6C, pack_vec3(6.0, 0.0, 0.0))
    h.write_both(obj4_addr + 0x1BA4, struct.pack(">B", 3))
    h.write_both(obj4_addr + 0x1BA7, struct.pack(">B", 0))

    h.compare("ProjectileObjectHitsOtherObject__12CEnvironmentUc",
              ENV_BASE, 0,
              mem_ranges=((obj0_addr + 0x1B60, 12),))

    h.write_both(obj4_addr + 0x1BA7, struct.pack(">B", 2))
    h.write_both(obj0_addr + 0x1B60, pack_vec3(10.0, 0.0, 0.0))
    h.compare("ProjectileObjectHitsOtherObject__12CEnvironmentUc",
              ENV_BASE, 0,
              mem_ranges=((obj0_addr + 0x1B60, 12),))

    # 5. DoPlayerFlamerCollision
    h.write_both(ENV_BASE + 0x16C0, struct.pack(">B", 2))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x19C, struct.pack(">B", 1))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x19D, struct.pack(">B", 1))
    h_info0 = GLOB_BASE + 0x6000
    h.write_both(h_info0 + 0x78, struct.pack(">B", 2))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x188, struct.pack(">I", h_info0))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x12C, struct.pack(">II", 1, 1))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x00, pack_sphere(2.0, 10.0, 0.0, 0.0))
    h.write_both(ENV_BASE + 0 * 0x1A0 + 0x14, pack_sphere(2.0, 15.0, 0.0, 0.0))

    h.write_both(spA_addr, pack_sphere(2.0, 11.0, 0.0, 0.0, unk0=2))
    h.compare("DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F",
              ENV_BASE, spA_addr, velA_addr)

    h.write_both(spA_addr, pack_sphere(2.0, 11.0, 0.0, 0.0, unk0=1))
    h.compare("DoPlayerFlamerCollision__8CHazardsP10COL_SPHEREP5Vec3F",
              ENV_BASE, spA_addr, velA_addr)

    # 6. ENV_DoLandscapeCollisionsWithPlayerPlayerTest
    h.write_both(ENV_BASE + 0x1FF4, struct.pack(">I", 1))
    st1 = make_col_tri((10.0, 0.0, -10.0), (10.0, 10.0, -10.0), (10.0, 0.0, 10.0), surface_type=0, force_normal=(-1.0, 0.0, 0.0))
    h.write_both(static_tris_addr, st1)
    h.write_both(ENV_BASE + 0x2228, struct.pack(">BBBBII", 1, 0, 0, 0, 1, static_tris_addr))

    flags_addr = SCRATCH_BASE + 0xA0
    surf_addr = SCRATCH_BASE + 0xB0
    norm_addr = SCRATCH_BASE + 0xC0

    test_cases_pp = [
        (1, 1, 0, 1, 0x63, 0),
        (1, 1, 0, 1, 0x63, 1),
        (1, 0, 0, 1, 0x63, 0),
        (0, 0, 0, 1, 0x63, 0),
    ]
    for do_slide, allow_rec, depth, chk_ground, extra_id, skip_pt in test_cases_pp:
        h.reset_scratch(0x180)
        h.write_both(spA_addr, pack_sphere(1.5, 9.0, 2.0, -2.0, unk0=1))
        h.write_both(velA_addr, pack_vec3(2.0, -0.5, 0.0))
        h.write_both(spB_addr, pack_sphere(2.0, 20.0, 0.0, 0.0, unk0=2))
        h.write_both(flags_addr, struct.pack(">I", 0))
        h.write_both(surf_addr, struct.pack(">B", 0xFF))
        h.compare(
            "ENV_DoLandscapeCollisionsWithPlayerPlayerTest__12CEnvironmentP10COL_SPHEREP5Vec3FbT3UcPUiPUcT2T3T1UcT3",
            ENV_BASE, spA_addr, velA_addr, do_slide, allow_rec, depth, flags_addr, surf_addr,
            stack_words=(norm_addr, chk_ground, spB_addr, extra_id, skip_pt),
            mem_ranges=((SCRATCH_BASE, 0x100),),
        )

    # 7. ENV_DoPlayerCollisionTest
    velB_addr = SCRATCH_BASE + 0x60
    velC_addr = SCRATCH_BASE + 0x80
    velD_addr = SCRATCH_BASE + 0xA0

    for skip_pp in (0, 1):
        for velD_val in ((0.0, 0.0, 0.0), (0.0, -0.5, 0.0), (1.0, 0.0, 1.0)):
            h.reset_scratch(0x200)
            h.write_both(spA_addr, pack_sphere(1.5, 9.0, 2.0, -2.0, unk0=1))
            h.write_both(velA_addr, pack_vec3(2.0, -0.5, 0.0))
            h.write_both(spB_addr, pack_sphere(2.0, 10.5, 2.0, -2.0, unk0=2))
            h.write_both(velB_addr, pack_vec3(0.5, 0.0, -0.5))
            h.write_both(velC_addr, pack_vec3(0.0, 0.0, 0.0))
            h.write_both(velD_addr, pack_vec3(*velD_val))
            h.compare(
                "ENV_DoPlayerCollisionTest__12CEnvironmentP10COL_SPHEREP5Vec3FT1T2T2UcT2b",
                ENV_BASE, spA_addr, velA_addr, spB_addr, velB_addr, velC_addr, 0x63, velD_addr,
                stack_words=(skip_pp,),
                mem_ranges=((SCRATCH_BASE, 0x180), (0x801A5C28, 4)),
            )


def test_weak_terrain_primitives(h: DifferentialHarness):
    h.categories.append("CWeakTerrain: ResetLabLift, CalculateWeakTerrainCentre, GetCostumeCharacter, CreateWeakTerrainFallingObject, ResetWeakTerrain, ProcessWeakTerrain")
    weak_terrain_addr = ENV_BASE + 0x16C4
    match_state_addr = GLOB_BASE + 0x4000
    h.write_both(G_PGAMEGLOB_ADDR, struct.pack(">I", GLOB_BASE))
    h.write_both(GLOB_BASE + 0x2D87C, struct.pack(">I", ENV_BASE))
    h.write_both(GLOB_BASE + 0x518, struct.pack(">I", match_state_addr))
    h.write_both(ENV_BASE + 0x58B0C, struct.pack(">I", GLOB_BASE + 0x3000))
    h.write_both(ENV_BASE + 0x20F0, struct.pack(">I", GLOB_BASE + 0x7000))

    # 1. ResetLabLift
    # Case A: arenaId == 8 (Lab)
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 8))
    for baseY in (0.0, 100.0, -50.0):
        for deltaY in (10.0, -25.5, 0.0):
            for speed in (1.0, 2.5, 5.0):
                h.write_both(weak_terrain_addr + 0x460, struct.pack(">f", baseY))
                h.write_both(weak_terrain_addr + 0x464, struct.pack(">f", 999.0))
                h.write_both(weak_terrain_addr + 0x468, struct.pack(">f", 999.0))
                h.write_both(weak_terrain_addr + 0x46C, struct.pack(">f", 999.0))
                h.write_both(weak_terrain_addr + 0x470, struct.pack(">f", 999.0))
                h.compare(
                    "ResetLabLift__12CWeakTerrainff",
                    weak_terrain_addr,
                    fargs=(deltaY, speed),
                    mem_ranges=((weak_terrain_addr + 0x460, 0x18),),
                )
    # Case B: arenaId != 8 (e.g. 0, 1, 2, 7)
    for badArena in (0, 1, 2, 7, 9):
        h.write_both(match_state_addr + 0x5BD, struct.pack(">B", badArena))
        h.write_both(weak_terrain_addr + 0x460, struct.pack(">f", 50.0))
        h.write_both(weak_terrain_addr + 0x464, struct.pack(">f", 50.0))
        h.compare(
            "ResetLabLift__12CWeakTerrainff",
            weak_terrain_addr,
            fargs=(20.0, 2.0),
            mem_ranges=((weak_terrain_addr + 0x460, 0x18),),
        )

    # 2. CalculateWeakTerrainCentre
    out_centre = SCRATCH_BASE + 0x10
    out_normal = SCRATCH_BASE + 0x20
    static_tris_addr = GLOB_BASE + 0x5000
    st0 = make_col_tri((0.0, 0.0, 0.0), (3.0, 0.0, 0.0), (0.0, 3.0, 0.0), surface_type=1, event_id=2, force_normal=(0.0, 0.0, 1.0))
    st1 = make_col_tri((10.0, 0.0, 0.0), (13.0, 0.0, 0.0), (10.0, 3.0, 0.0), surface_type=1, event_id=3, force_normal=(0.0, 1.0, 0.0))
    st2 = make_col_tri((3.0, 3.0, 0.0), (6.0, 3.0, 0.0), (3.0, 6.0, 0.0), surface_type=1, event_id=2, force_normal=(0.0, 0.0, 1.0))
    st3 = make_col_tri((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), surface_type=0, event_id=2, force_normal=(1.0, 0.0, 0.0))
    h.write_both(static_tris_addr + 0 * 0x44, st0)
    h.write_both(static_tris_addr + 1 * 0x44, st1)
    h.write_both(static_tris_addr + 2 * 0x44, st2)
    h.write_both(static_tris_addr + 3 * 0x44, st3)
    h.write_both(GLOB_BASE + 0x2CC, struct.pack(">II", 4, static_tris_addr))

    for tid in (2, 3, 4, 99):
        h.reset_scratch(0x100)
        h.compare(
            "CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2",
            weak_terrain_addr,
            tid,
            out_centre,
            out_normal,
            mem_ranges=((out_centre, 24),),
        )
    # Count == 0
    h.write_both(GLOB_BASE + 0x2CC, struct.pack(">II", 0, static_tris_addr))
    h.reset_scratch(0x100)
    h.compare(
        "CalculateWeakTerrainCentre__12CWeakTerrainUcP5Vec3FT2",
        weak_terrain_addr,
        2,
        out_centre,
        out_normal,
        mem_ranges=((out_centre, 24),),
    )

    # 3. GetCostumeCharacter
    for char_id in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11):
        for costume_id in (0, 1, 2, 3):
            h.compare(
                "GetCostumeCharacter__12CWeakTerrainUcUc",
                weak_terrain_addr,
                char_id,
                costume_id,
            )
    for bad_id in (10, 12, 13, 255):
        h.compare(
            "GetCostumeCharacter__12CWeakTerrainUcUc",
            weak_terrain_addr,
            bad_id,
            0,
        )

    # 4. CreateWeakTerrainFallingObject
    for idx in (0, 1, 2):
        entry_addr = weak_terrain_addr + idx * 0x38
        h.write_both(entry_addr + 0x32, struct.pack(">B", idx + 1))
        h.write_both(entry_addr + 0x00, pack_vec3(5.0 * idx, 10.0, 15.0))
        h.write_both(entry_addr + 0x0C, struct.pack(">H", 123))
        h.write_both(entry_addr + 0x0E, struct.pack(">B", 2))
        h.compare(
            "CreateWeakTerrainFallingObject__12CWeakTerrainUc",
            weak_terrain_addr,
            idx,
            mem_ranges=((entry_addr, 0x10), (ENV_BASE + 0x22AC, 0x100)),
        )

    # 5. ResetWeakTerrain
    h.write_both(weak_terrain_addr + 0x460, struct.pack(">f", 33.5))
    h.write_both(weak_terrain_addr + 0x464, struct.pack(">f", 88.0))
    h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 3))
    h.write_both(weak_terrain_addr + 0x476, struct.pack(">B", 7))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x32, struct.pack(">B", 1))
    h.write_both(weak_terrain_addr + 1 * 0x38 + 0x32, struct.pack(">B", 0xFF))
    h.write_both(weak_terrain_addr + 2 * 0x38 + 0x32, struct.pack(">B", 2))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x34, struct.pack(">B", 9))
    h.write_both(weak_terrain_addr + 1 * 0x38 + 0x34, struct.pack(">B", 9))
    h.write_both(weak_terrain_addr + 2 * 0x38 + 0x34, struct.pack(">B", 9))
    h.compare(
        "ResetWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr + 0x460, 0x18), (weak_terrain_addr, 3 * 0x38), (ENV_BASE + 0x22AC, 0x100)),
    )

    # 6. ProcessWeakTerrain
    # Case A: timer increments without falling
    h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 2))
    h.write_both(GLOB_BASE + 0x2D874, struct.pack(">B", 0))  # numPlayers = 0
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x0E, struct.pack(">B", 2))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x0C, struct.pack(">H", 50))
    h.write_both(weak_terrain_addr + 1 * 0x38 + 0x0E, struct.pack(">B", 0))
    h.write_both(weak_terrain_addr + 1 * 0x38 + 0x0C, struct.pack(">H", 50))
    h.compare(
        "ProcessWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr, 2 * 0x38),),
    )

    # Case B: timer exceeds 600 -> falling object spawned
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x0E, struct.pack(">B", 2))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x0C, struct.pack(">H", 601))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x32, struct.pack(">B", 1))
    h.compare(
        "ProcessWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr, 2 * 0x38), (ENV_BASE + 0x22AC, 0x100)),
    )

    # Case C: Players and static triangles
    h.write_both(GLOB_BASE + 0x2D874, struct.pack(">B", 2))  # numPlayers = 2
    static_entry_addr = GLOB_BASE + 0x2CC
    h.write_both(ENV_BASE + 0x2224, struct.pack(">I", static_entry_addr))
    h.write_both(static_entry_addr, struct.pack(">II", 2, static_tris_addr))
    # Player 0: unkB388 = 0 (inactive/not attacking)
    p0_addr = GLOB_BASE + 0x520 + 0 * 0xB400
    h.write_both(p0_addr + 0xB388, struct.pack(">I", 0))
    # Player 1: unkB388 = 0
    p1_addr = GLOB_BASE + 0x520 + 1 * 0xB400
    h.write_both(p1_addr + 0xB388, struct.pack(">I", 0))
    h.compare(
        "ProcessWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr, 2 * 0x38),),
    )

    # 7. LoadWeakTerrainGFX
    geoms_addr = GLOB_BASE + 0xA000
    model_info_addr = GLOB_BASE + 0xB000
    h.write_both(ENV_BASE + 0x2060, struct.pack(">IIII", 15, 0, geoms_addr, 0))
    h.write_both(ENV_BASE + 0x20A4, struct.pack(">IIII", 15, 0, geoms_addr, 0))
    for arena in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 10, 255):
        h.write_both(match_state_addr + 0x5BD, struct.pack(">B", arena))
        h.compare(
            "LoadWeakTerrainGFX__12CWeakTerrainUc",
            weak_terrain_addr,
            arena,
            mem_ranges=((weak_terrain_addr, 0x478),),
        )

    # 8. WeakenTerrainPiece
    h.write_both(GLOB_BASE + 0x2D888, struct.pack(">I", GLOB_BASE + 0x11000))
    h.write_both(GLOB_BASE + 0x2D88C, struct.pack(">I", GLOB_BASE + 0x12000))
    h.write_both(GLOB_BASE + 0x2D894, struct.pack(">I", GLOB_BASE + 0x10000))
    entry_addr = weak_terrain_addr + 0 * 0x38
    # Case A: unk34 == 1 (already weakened)
    h.write_both(entry_addr + 0x34, struct.pack(">B", 1))
    h.write_both(entry_addr + 0x32, struct.pack(">B", 0xFF))
    h.compare(
        "WeakenTerrainPiece__12CWeakTerrainUcUcUc",
        weak_terrain_addr,
        0, 1, 0,
        mem_ranges=((entry_addr, 0x38),),
    )
    # Case B: hitType == 9, attackerChar != 0x63 (early exit)
    h.write_both(entry_addr + 0x34, struct.pack(">B", 0))
    h.write_both(entry_addr + 0x32, struct.pack(">B", 0xFF))
    h.compare(
        "WeakenTerrainPiece__12CWeakTerrainUcUcUc",
        weak_terrain_addr,
        0, 9, 1,
        mem_ranges=((entry_addr, 0x38),),
    )
    # Case C: hitType in 1..4 (damages player)
    for pIdx in (0, 1, 2, 3):
        h.write_both(entry_addr + 0x34, struct.pack(">B", 0))
        h.write_both(entry_addr + 0x32, struct.pack(">B", 0xFF))
        h.write_both(entry_addr + 0x33, struct.pack(">B", 0xFF))
        h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 10))
        h.write_both(weak_terrain_addr + 0x476, struct.pack(">B", 0))
        h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 0))
        h.write_both(match_state_addr + 0x5BE, struct.pack(">B", 0))
        p_addr = GLOB_BASE + 0x520 + pIdx * 0xB400
        h.write_both(p_addr + 0x87BC, struct.pack(">I", GLOB_BASE + 0x15000))
        h.compare(
            "WeakenTerrainPiece__12CWeakTerrainUcUcUc",
            weak_terrain_addr,
            0, pIdx + 1, 0,
            mem_ranges=((entry_addr, 0x38), (weak_terrain_addr + 0x474, 4)),
        )
    # Case D: arena collapse trigger (unk476 reaches target)
    h.write_both(entry_addr + 0x34, struct.pack(">B", 0))
    h.write_both(entry_addr + 0x32, struct.pack(">B", 0xFF))
    h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 5))
    h.write_both(weak_terrain_addr + 0x476, struct.pack(">B", 4))
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 0))
    h.compare(
        "WeakenTerrainPiece__12CWeakTerrainUcUcUc",
        weak_terrain_addr,
        0, 0, 0,
        mem_ranges=((entry_addr, 0x38), (weak_terrain_addr + 0x474, 4), (ENV_BASE + 0x1FF8, 8)),
    )
    # Case E: falling object piece transition (state == 1 -> state == 2)
    h.write_both(entry_addr + 0x34, struct.pack(">B", 0))
    h.write_both(entry_addr + 0x32, struct.pack(">B", 1))
    h.write_both(entry_addr + 0x0E, struct.pack(">B", 1))
    h.write_both(entry_addr + 0x0F, struct.pack(">B", 0))
    # Object 0 pInfo
    obj0_addr = ENV_BASE + 0x22AC
    h.write_both(obj0_addr + 0x1B94, struct.pack(">I", GLOB_BASE + 0x16000))
    h.compare(
        "WeakenTerrainPiece__12CWeakTerrainUcUcUc",
        weak_terrain_addr,
        0, 0, 0,
        mem_ranges=((entry_addr, 0x38), (obj0_addr + 0x1B60, 0x50)),
    )

    # 9. RenderWeakTerrain
    h.write_both(GLOB_BASE + 0x2D8CC, struct.pack(">I", 1)) # shadows enabled
    # geom 0 setup
    h.write_both(geoms_addr + 0 * 0x9C + 0x00, struct.pack(">I", model_info_addr))
    h.write_both(geoms_addr + 0 * 0x9C + 0x40, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(model_info_addr, struct.pack(">3fI3f", -5.0, -5.0, -5.0, 0, 5.0, 5.0, 5.0))
    h.write_both(model_info_addr + 0x2C, struct.pack(">f", 1.0))
    # Player 0 with active shadow
    h.write_both(GLOB_BASE + 0x2D874, struct.pack(">B", 1))
    p0_addr = GLOB_BASE + 0x520 + 0 * 0xB400
    h.write_both(p0_addr + 0x610, struct.pack(">I", 1))
    h.write_both(p0_addr + 0x4F0, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(p0_addr + 0x614, struct.pack(">3f", 8.0, 18.0, 28.0))
    h.write_both(p0_addr + 0x620, struct.pack(">3f", 12.0, 22.0, 32.0))
    # Weak terrain with 1 piece (unk34 = 0)
    h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 1))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x28, struct.pack(">i", 0))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x34, struct.pack(">B", 0))
    h.compare(
        "RenderWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr, 0x478), (geoms_addr, 0x9C)),
    )
    # Piece with unk34 = 1 (broken/alternate geom)
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x2C, struct.pack(">i", 0))
    h.write_both(weak_terrain_addr + 0 * 0x38 + 0x34, struct.pack(">B", 1))
    h.compare(
        "RenderWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr, 0x478), (geoms_addr, 0x9C)),
    )
    # Lab arena 8 piece 11 lift target Y update
    h.write_both(match_state_addr + 0x5BD, struct.pack(">B", 8))
    h.write_both(ENV_BASE + 0x1FF8, struct.pack(">I", 0))
    h.write_both(weak_terrain_addr + 0x474, struct.pack(">B", 12))
    for i in range(12):
        h.write_both(weak_terrain_addr + i * 0x38 + 0x28, struct.pack(">i", 0))
        h.write_both(weak_terrain_addr + i * 0x38 + 0x34, struct.pack(">B", 0))
    h.write_both(weak_terrain_addr + 0x464, struct.pack(">f", 10.0))
    h.write_both(weak_terrain_addr + 0x468, struct.pack(">f", 1.0))
    h.write_both(weak_terrain_addr + 0x46C, struct.pack(">f", 5.0))
    h.write_both(weak_terrain_addr + 0x470, struct.pack(">f", 0.5))
    h.compare(
        "RenderWeakTerrain__12CWeakTerrain",
        weak_terrain_addr,
        mem_ranges=((weak_terrain_addr + 0x460, 0x18), (geoms_addr, 0x9C)),
    )


def load_default_tools():
    cfg_path = ROOT / "tools/local/research-config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        return Path(cfg["zig"]), Path(cfg["ld_lld"])
    return None, None


def main():
    default_zig, default_lld = load_default_tools()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, default=default_zig)
    parser.add_argument("--ld-lld", type=Path, default=default_lld)
    parser.add_argument("--dol", type=Path, default=ROOT / "baserom.dol")
    parser.add_argument("--report", type=Path, default=ROOT / "build/research/collision-verification.json")
    args = parser.parse_args()

    if not args.zig or not args.ld_lld:
        raise SystemExit("Zig and ld.lld paths are required (via --zig/--ld-lld or tools/local/research-config.json)")

    os.environ.setdefault("ZIG_GLOBAL_CACHE_DIR", str(ROOT / "build/zig-global-cache"))
    os.environ.setdefault("ZIG_LOCAL_CACHE_DIR", str(ROOT / "build/zig-local-cache"))

    begin_report(args.report)
    dol = Dol(args.dol)
    elf, commands = compile_cpp(args.zig.resolve(strict=True), args.ld_lld.resolve(strict=True), "collision_candidates")

    original = CollisionMachine(dol, elf, use_original_symbols=True)
    candidate = CollisionMachine(dol, elf, use_original_symbols=False)
    harness = DifferentialHarness(original, candidate)

    test_vector_math(harness)
    test_matrix_and_angle_transforms(harness)
    test_col_main_and_triangles(harness)
    test_ray_and_sphere_primitives(harness)
    test_sphere_plane_and_shadow(harness)
    test_environment_collision_helpers(harness)
    test_player_hazard_and_shadow_primitives(harness)
    test_weak_terrain_primitives(harness)

    sources = [
        "research/collision_layout.h",
        "research/collision_candidates.cpp",
        "research/collision.ld",
        "research/collision_candidates.ld",
        "src/Dundee/Collision/COL_Main.cpp",
        "src/Dundee/Collision/COL_Triangle.cpp",
        "src/Dundee/Collision/COL_Sphere.cpp",
        "src/Dundee/Maths/DUN_VectorMath.cpp",
        "include/DUN_VectorMath.h",
        "include/functions.h",
        "include/types.h",
        "tools/ppc_harness.py",
        "tools/verify_collision.py",
        "tools/dol.py",
    ]
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
        "zig_version": subprocess.check_output([str(args.zig.resolve()), "version"], text=True).strip(),
        "compile_commands": commands,
        "dependencies": {p: importlib.metadata.version(p) for p in ("unicorn", "pyelftools")},
        "categories": harness.categories,
        "function_count": len(FUNCTIONS),
        "calls_compared": harness.counts,
        "total_calls": sum(harness.counts.values()),
        "comparison": (
            "Bit-exact FPR/GPR return values and mutated output buffers/structs across all 56 "
            "DUN_VectorMath, COL_*, MISC_*, and CEnvironment collision routines under Unicorn PowerPC emulation"
        ),
        "limitation": (
            "Reconstructed and behaviorally verified via PowerPC differential testing under Unicorn; "
            "not original-compiler (ProDG ngccc) instruction-matched."
        ),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "function_count": report["function_count"],
        "total_calls": report["total_calls"],
        "per_function": harness.counts,
        "report": str(args.report),
    }, indent=2))


if __name__ == "__main__":
    main()
