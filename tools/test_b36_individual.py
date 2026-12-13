import sys
sys.path.append('tools')
import struct
from ppc_harness import ROOT
from verify_player import PlayerHarness, Dol, setup_fixtures

dol = Dol(ROOT / 'baserom.dol')
h = PlayerHarness(dol, ROOT / 'build/research/player_candidates.elf')
setup_fixtures(h)

GLOB_BASE = 0x81380000

print("Testing Batch 36 items individually...")

# Restore functions stubbed in PlayerMachine.__init__
h.original.cpu.mem_write(0x80030E64, h.original.dol.read(0x80030E64, 1020))
h.original.cpu.mem_write(0x80030768, h.original.dol.read(0x80030768, 1688))
h.original.cpu.mem_write(0x8002AEBC, h.original.dol.read(0x8002AEBC, 1068))
h.original.cpu.mem_write(0x8002B768, h.original.dol.read(0x8002B768, 1580))

# 1. func_8001F0C4
try:
    src_buf = 0x816D0000
    match_buf = 0x816D8000
    h.write_both(GLOB_BASE + 0x518, struct.pack(">I", match_buf))
    h.write_both(src_buf, bytes(range(256)) * 120)
    h.write_both(match_buf, bytes(0x1000))
    h.compare("func_8001F0C4", src_buf, mem_ranges=((match_buf + 0x500, 0x100),))
    print("1. func_8001F0C4 PASSED")
except Exception as e:
    print("1. func_8001F0C4 FAILED:", e)

# 2. Reset__12CEnvironment
try:
    env_2 = 0x816E0000
    h.write_both(env_2, bytes(0x2800))
    h.write_both(0x8002F658, bytes.fromhex("4e800020"))
    h.write_both(0x80034758, bytes.fromhex("4e800020"))
    h.write_both(0x8002E4B8, bytes.fromhex("4e800020"))
    h.write_both(0x800340AC, bytes.fromhex("4e800020"))
    h.compare("Reset__12CEnvironment", env_2, mem_ranges=((env_2 + 0x1FE0, 0x30),))
    print("2. Reset__12CEnvironment PASSED")
except Exception as e:
    print("2. Reset__12CEnvironment FAILED:", e)

# 3. func_8002B3BC
try:
    cam_3 = 0x816F0000
    h.write_both(cam_3, bytes(0x350))
    r9_data = 0x816F1000
    r11_data = 0x816F1100
    h.write_both(r9_data, struct.pack(">f", 100.0))
    h.write_both(r11_data + 8, struct.pack(">f", 100.0))
    h.write_both(cam_3 + 0x1E0, struct.pack(">I", r9_data))
    h.write_both(cam_3 + 0x1E4, struct.pack(">I", r11_data))
    h.write_both(cam_3 + 0x25, bytes([2]))
    h.write_both(cam_3 + 0x24, bytes([0]))
    h.write_both(cam_3 + 8, struct.pack(">3f", 100.0, 0.0, 50.0))
    h.write_both(cam_3 + 0x28 + 0x25, bytes([2]))
    h.write_both(cam_3 + 0x28 + 0x24, bytes([0]))
    h.write_both(cam_3 + 0x28 + 8, struct.pack(">3f", -10.0, 0.0, 20.0))
    h.compare("func_8002B3BC", cam_3, mem_ranges=((cam_3 + 0x2EC, 0x10), (cam_3 + 0x1FC, 4)))
    print("3. func_8002B3BC PASSED")
except Exception as e:
    print("3. func_8002B3BC FAILED:", e)

# 4. Render__12CEnvironment
try:
    env_4 = 0x816E8000
    h.write_both(env_4, bytes(0x3000))
    h.write_both(0x800318D4, bytes.fromhex("4e800020"))
    h.write_both(0x80033624, bytes.fromhex("4e800020"))
    h.write_both(0x8002ED5C, bytes.fromhex("4e800020"))
    h.write_both(0x80031B44, bytes.fromhex("4e800020"))
    h.compare("Render__12CEnvironment", env_4)
    print("4. Render__12CEnvironment PASSED")
except Exception as e:
    print("4. Render__12CEnvironment FAILED:", e)

# 5. func_8002A3B0
try:
    cam_5 = 0x816F2000
    h.write_both(cam_5, bytes(0x350))
    h.write_both(cam_5 + 0x245, bytes([2]))
    h.write_both(cam_5 + 0x248, struct.pack(">I", 0))
    h.write_both(cam_5 + 0x2EC, struct.pack(">3f", 0.0, 0.0, 0.0))
    h.write_both(cam_5 + 0x2F8, struct.pack(">3f", 0.0, 0.0, -100.0))
    h.write_both(cam_5 + 0x304, struct.pack(">3f", 0.0, 0.0, 1.0))
    h.write_both(cam_5 + 8, struct.pack(">3f", 10.0, 0.0, 50.0))
    h.write_both(cam_5 + 0x25, bytes([1]))
    h.compare("func_8002A3B0", cam_5, 0)
    print("5. func_8002A3B0 PASSED")
except Exception as e:
    print("5. func_8002A3B0 FAILED:", e)

# 6. func_8002A7C8
try:
    cam_6 = 0x816F3000
    h.write_both(cam_6, bytes(0x350))
    h.write_both(cam_6 + 0x2EC, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(cam_6 + 0x2F8, struct.pack(">3f", 15.0, 20.0, 35.0))
    h.write_both(cam_6 + 0x1FC, struct.pack(">f", 50.0))
    h.write_both(0x80003F00, bytes.fromhex("4e800020"))
    h.write_both(0x800735EC, bytes.fromhex("386000004e800020"))
    h.compare("func_8002A7C8", cam_6, mem_ranges=((cam_6 + 0x2F8, 0x10),))
    print("6. func_8002A7C8 PASSED")
except Exception as e:
    print("6. func_8002A7C8 FAILED:", e)

# 7. func_8002AB78
try:
    cam_7 = 0x816F4000
    h.write_both(cam_7, bytes(0x350))
    h.write_both(cam_7 + 0x2EC, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(cam_7 + 0x2F8, struct.pack(">3f", 15.0, 20.0, 35.0))
    h.write_both(cam_7 + 0x1FC, struct.pack(">f", 50.0))
    h.compare("func_8002AB78", cam_7, mem_ranges=((cam_7 + 0x2F8, 0x10),))
    print("7. func_8002AB78 PASSED")
except Exception as e:
    print("7. func_8002AB78 FAILED:", e)

# 10. DestroyObject__12CEnvironmentUcUcb
try:
    env_10 = 0x816A0000
    obj_0 = env_10 + 0x22AC
    model_info = 0x816B0000
    h.write_both(model_info, bytes(0x100))
    h.write_both(model_info + 0x80, bytes([2]))
    h.write_both(model_info + 0x85, bytes([0]))
    h.write_both(model_info + 0x74, struct.pack(">h", 42))
    h.write_both(obj_0 + 0x1B94, struct.pack(">I", model_info))
    h.write_both(obj_0 + 0x1B6C, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(obj_0 + 0x1BA7, bytes([0]))
    h.write_both(match_buf + 0x5BD, bytes([4]))
    h.write_both(0x8007B7F4, bytes.fromhex("4e800020"))
    h.write_both(0x8007C2F0, bytes.fromhex("4e800020"))
    h.write_both(0x8002F468, bytes.fromhex("4e800020"))
    h.write_both(0x8004DFCC, bytes.fromhex("4e800020"))
    h.write_both(0x800B89C8, bytes.fromhex("4e800020"))
    h.write_both(0x800B8A14, bytes.fromhex("4e800020"))
    h.compare("DestroyObject__12CEnvironmentUcUcb", env_10, 0, 0, False, mem_ranges=((obj_0 + 0x1BA4, 4),))
    print("10. DestroyObject__12CEnvironmentUcUcb PASSED")
except Exception as e:
    print("10. DestroyObject__12CEnvironmentUcUcb FAILED:", e)

# 11. ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc
try:
    env_11 = 0x816C0000
    h.write_both(env_11, bytes(0x4000))
    pos_11 = 0x816C5000
    rot_11 = 0x816C5010
    h.write_both(pos_11, struct.pack(">3f", 100.0, 50.0, 200.0))
    h.write_both(rot_11, struct.pack(">3f", 0.0, 1.57, 0.0))
    h.write_both(env_11 + 0x58B0C, struct.pack(">I", 1))
    h.write_both(env_11 + 0x58B10, struct.pack(">2b", 0, 0))
    h.write_both(env_11 + 0x3E5A, bytes([0xC7]))
    h.write_both(0x80080644, bytes.fromhex("4e800020"))
    h.write_both(0x80080BDC, bytes.fromhex("4e800020"))
    h.write_both(0x800806C4, bytes.fromhex("4e800020"))
    h.write_both(0x80080614, bytes.fromhex("4e800020"))
    h.write_both(0x80031868, bytes.fromhex("4e800020"))
    h.write_both(0x8006E880, bytes.fromhex("4e800020"))
    h.compare("ActivateObject__12CEnvironmentUcUcP5Vec3FT3PFP5Vec3F_vUc", env_11, 0, 0, pos_11, rot_11, 0, 0, mem_ranges=((env_11 + 0x22AC + 0x1B6C, 0x30),))
    print("11. ActivateObject PASSED")
except Exception as e:
    print("11. ActivateObject FAILED:", e)

# 12. func_8002DEB0
try:
    cam_12 = 0x816F5000
    h.write_both(cam_12, bytes(0x350))
    h.compare("func_8002DEB0", cam_12, mem_ranges=((cam_12 + 0x268, 0x40),))
    print("12. func_8002DEB0 PASSED")
except Exception as e:
    print("12. func_8002DEB0 FAILED:", e)

# 13. SetLookatPoint__7CCamera
try:
    h.write_both(cam_12 + 0x25, bytes([2]))
    h.write_both(cam_12 + 0x24, bytes([0]))
    h.write_both(cam_12 + 8, struct.pack(">3f", 10.0, 20.0, 30.0))
    h.write_both(cam_12 + 0x28 + 0x25, bytes([2]))
    h.write_both(cam_12 + 0x28 + 0x24, bytes([0]))
    h.write_both(cam_12 + 0x28 + 8, struct.pack(">3f", 40.0, 50.0, 60.0))
    h.compare("SetLookatPoint__7CCamera", cam_12, mem_ranges=((cam_12 + 0x2EC, 0x10),))
    print("13. SetLookatPoint__7CCamera PASSED")
except Exception as e:
    print("13. SetLookatPoint__7CCamera FAILED:", e)

# 14. ResetFlamers__8CHazardsUc
try:
    hz_13 = 0x81630000
    h.write_both(hz_13, bytes(0x1800))
    h.write_both(GLOB_BASE + 0x2D888, struct.pack(">I", 0x81500000))
    h.write_both(GLOB_BASE + 0x2D894, struct.pack(">I", 0x81501000))
    h.write_both(0x800037F8, bytes.fromhex("4e800020"))
    h.write_both(0x8007B9F8, bytes.fromhex("4e800020"))
    h.write_both(0x8004DFCC, bytes.fromhex("4e800020"))
    h.compare("ResetFlamers__8CHazardsUc", hz_13, 4, mem_ranges=((hz_13, 0x1800),))
    print("14. ResetFlamers__8CHazardsUc PASSED")
except Exception as e:
    print("14. ResetFlamers__8CHazardsUc FAILED:", e)

# 15. func_8002EDA8
try:
    hz_14 = 0x81630000
    h.write_both(hz_14 + 0x16C0, bytes([1]))
    flamer_14 = hz_14 + 0x168
    h.write_both(flamer_14 + 0x34, bytes([0])) # state = 0
    delay_14 = 0x81653000
    h.write_both(delay_14, struct.pack(">H", 100))
    h.write_both(hz_14 + 0x194, struct.pack(">I", delay_14))
    h.compare("func_8002EDA8", hz_14, mem_ranges=((flamer_14 + 0x30, 8),))
    print("15. func_8002EDA8 PASSED")
except Exception as e:
    print("15. func_8002EDA8 FAILED:", e)

# 16. func_8002B768
try:
    cam_15 = 0x816F6000
    h.write_both(cam_15, bytes(0x350))
    h.write_both(GLOB_BASE + 0x2D545, bytes([2]))
    h.write_both(match_buf + 0x5BD, bytes([2]))
    h.write_both(cam_15 + 0x2EC, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(cam_15 + 0x2F4, struct.pack(">3f", 10.0, 0.0, 10.0))
    h.write_both(cam_15 + 0x1FC, struct.pack(">f", 50.0))
    h.write_both(0x8002B654, bytes.fromhex("4e800020"))
    h.write_both(0x8002A6A8, bytes.fromhex("386000004e800020"))
    h.write_both(0x8002BDA0, bytes.fromhex("4e800020"))
    h.write_both(0x8002A090, bytes.fromhex("4e800020"))
    h.write_both(0x80003F00, bytes.fromhex("4e800020"))
    h.compare("func_8002B768", cam_15, mem_ranges=((cam_15 + 0x2EC, 0x20),))
    print("16. func_8002B768 PASSED")
except Exception as e:
    print("16. func_8002B768 FAILED:", e)
