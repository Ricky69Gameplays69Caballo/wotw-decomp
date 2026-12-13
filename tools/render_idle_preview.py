"""Render a GIF of the native default idle loops for visual inspection."""
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image,ImageDraw

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native-exe",type=Path,required=True);p.add_argument("--assets",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();frames=[];palette=None
    with tempfile.TemporaryDirectory(prefix="wotw-idle-preview-") as folder:
        png=Path(folder)/"pose.png"
        # 299 ticks of 0.05 s are exactly 23 Tom and 39 Jerry idle loops.
        for i in range(299):
            sheet=Image.new("RGB",(960,460),(34,48,70));draw=ImageDraw.Draw(sheet)
            for character in range(2):
                subprocess.run([str(args.native_exe.resolve()),"--export-character-model",str(args.assets.resolve()),f"{character},{i*.05:.17g}",str(png)],check=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                with Image.open(png) as source:
                    crop=source.convert("RGB").crop((380,70,900,545)).resize((480,438),Image.Resampling.LANCZOS)
                    sheet.paste(crop,(character*480,22))
                draw.text((character*480+220,5),"Tom" if not character else "Jerry",fill=(255,255,255))
            if palette is None:palette=sheet.quantize(colors=256)
            frames.append(sheet.quantize(palette=palette,dither=Image.Dither.NONE))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    frames[0].save(args.output,save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=1,optimize=True)
    print(f"Native idle preview: {args.output} ({len(frames)} frames, 20 fps)")

if __name__=="__main__":main()
