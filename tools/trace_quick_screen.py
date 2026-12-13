"""Export the original Quick constructor state for the native presentation adapter.

The local binary contains portable state, never guest pointers or instructions.
Screen composition is a PC presentation; this does not prove original rendering.
"""
import struct
from trace_quick_match import QuickInitTrace
from verify_quick_selection import SelectionTrace, control_fields
from verify_quick_characters import TAIL_FIELDS, original_rules
from verify_quick_frames import pack, word, P_FIELDS, sync_portrait_aliases
from verify_quick_widgets import sync_images


def quick_screen_bytes():
    snapshot = QuickInitTrace()
    data = snapshot.initial_quick
    original = SelectionTrace(snapshot.dol, snapshot)
    rules, _, _ = original_rules(snapshot.dol)
    front = bytearray(snapshot.initial_frontend)
    front[0x5be] = 1
    for slot in range(4):
        front[0x564 + slot * 0x17] = 0
        front[0x56b + slot * 0x17] = 0
    struct.pack_into(">I", front, 0x5d0, 0)
    match = {"mode": data[0xac], "types": [data[0x2f28 + i*0x90] for i in range(4)],
             "teams": [data[0x3398 + i*0x90] for i in range(4)], "suffix": data[0xaa], "popup": 0,
             "saved": bytes(24), "columns": [0,1,2,3], "rows": [1]*4, "frontend": bytes(front),
             "connected": [1,0,0,0], "pressed": [0]*4, "update_result": 11}
    state = {"match": match, "current": [5,0xffffffff,0xffffffff,0xffffffff], "per_player": 1,
             "widget_results": [11]*4, "offsets": original.offsets, "controls": [control_fields(data,o) for o in original.offsets],
             "images": [], "costumes": [], "portraits": [], "costume_frames": [], "portrait_frames": [],
             "available": list(struct.unpack_from(">11I",rules,0x44)),
             "costume_rules": [list(rules[i*6:i*6+6]) for i in range(11)],
             "dimensions": [[snapshot.fe_textures[n]["width"],snapshot.fe_textures[n]["height"]] for n in snapshot.fe_labels],
             "spark_assets": [0,128,128,128,128], "random": [625]+[0]*624}
    def read_spark(base):
        return {"sprites": [[1,0,*struct.unpack_from(">6I",data,base+0x114+i*0x2c+8)] for i in range(20)],
                "angle": [word(data,base+0x74+i*4) for i in range(20)],
                "delta": [word(data,base+0xc4+i*4) for i in range(20)],
                "alpha": [word(data,base+0x490+i*16) for i in range(20)]}
    for slot in range(4):
        image = list(struct.unpack_from(">8I",data,0x1cc+slot*0xa0+0x74))
        state["images"].append([1,image[1]-28,*image[2:]])
        base = 0x426c+slot*0x740
        spark = read_spark(base+0x150)
        state["costumes"].append({"tail": [struct.unpack_from(">"+kind,data,base+at)[0] for at,kind in TAIL_FIELDS],
                                  "sprites": spark.pop("sprites")})
        state["costume_frames"].append(spark)
        base = 0x8ac+slot*0x8f0
        state["portraits"].append(data[base+0x8ed])
        state["portrait_frames"].append({"tail": [word(data,base+at) for at in P_FIELDS]+[data[base+0x8ee]],
            "sprites": [[1,word(data,base+0x74+i*0x2c+4)-10,*struct.unpack_from(">6I",data,base+0x74+i*0x2c+8)] for i in range(11)],
            "colors": [list(struct.unpack_from(">4I",data,base+0x258+i*16)) for i in range(11)],
            "sparkle": read_spark(base+0x308)})
    sync_images(state)
    sync_portrait_aliases(state)
    payload = pack(state)
    return b"WQS1" + struct.pack(">I",len(payload)) + payload


if __name__ == "__main__":
    from ppc_harness import ROOT
    destination = ROOT / "game/assets/files/GFX/FE/quick_screen.bin"
    destination.write_bytes(quick_screen_bytes())
    print(destination)
