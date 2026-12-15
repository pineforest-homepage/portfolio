import os, subprocess
from PIL import Image, ImageFilter
def blur(im, boxes):
    for b in boxes:
        r = im.crop(b).filter(ImageFilter.GaussianBlur(7)); im.paste(r, b[:2])
    return im
def compose(name, y):
    full = Image.open(name).convert("RGB")
    out = full.crop((0, y, 1440, y+900)); out.paste(full.crop((0,0,218,900)), (0,0)); return out
dash = compose("dash2.png", 760)
board = blur(Image.open("board.png").convert("RGB"), [(760,336,900,382),(1075,336,1215,382),(602,583,742,623)])
vids = blur(compose("videos2.png", 740), [(345,170,440,198),(345,233,440,261),(345,548,440,576),(345,697,440,725),(345,760,440,788),(345,823,440,851)])
ana = Image.open("analytics.png").convert("RGB")
docs = Image.open("docs.png").convert("RGB")
slides = [s.resize((1280,800), Image.LANCZOS) for s in (dash, board, vids, ana, docs)]
slides[0].save("site-poster.jpg", quality=85)
FPS, HOLD, FADE = 30, 2.4, 0.7
os.makedirs("fr", exist_ok=True); k = 0
for i, s in enumerate(slides):
    nxt = slides[(i+1) % len(slides)]
    for _ in range(int(HOLD*FPS)): s.save(f"fr/{k:04d}.jpg", quality=92); k += 1
    n = int(FADE*FPS)
    for j in range(n):
        a = (j+1)/n; a = a*a*(3-2*a)
        Image.blend(s, nxt, a).save(f"fr/{k:04d}.jpg", quality=92); k += 1
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i","fr/%04d.jpg","-c:v","libx264","-pix_fmt","yuv420p","-crf","24","-preset","slow","-movflags","+faststart","site-tour.mp4"],check=True)
print(os.path.getsize("site-tour.mp4"))
