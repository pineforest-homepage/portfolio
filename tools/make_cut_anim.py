# 송이사 261209 실제 원본 오디오로 컷편집 과정 애니메이션 (GIF처럼 반복 재생되는 mp4)
import subprocess, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
SRC = [r"D:/홈앤힐 유튜브/가구 알려주는 송이사/261209/포켓/DJI_20261209095056_0025_D.MP4",
       r"D:/홈앤힐 유튜브/가구 알려주는 송이사/261209/포켓/DJI_20261209095536_0026_D.MP4"]
FINAL = r"D:/홈앤힐 유튜브/가구 알려주는 송이사/261209/261209_소파_2차.mp4"
W, H, FPS = 960, 540, 30
BG, SURF, LINE, INK, SUB, DIM, ACC, RED = (20,26,34),(27,34,44),(45,55,68),(230,234,240),(155,166,181),(110,121,136),(0,230,153),(255,92,92)
F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf" if b else "C:/Windows/Fonts/malgun.ttf", s)

# 1) 실제 원본 소리 → 0.25초 단위 음량
sr = 8000
env = []
for s in SRC:
    raw = subprocess.run(["ffmpeg","-v","error","-i",s,"-vn","-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    n = len(a)//(sr//4); env.append(np.sqrt((a[:n*(sr//4)].reshape(n,-1)**2).mean(1)))
env = np.concatenate(env); total = len(env)/4
print("원본 길이", total)
db = 20*np.log10(env+1e-6)
BARS = 300
chunks = np.array_split(db, BARS)
lvl = np.array([c.max() for c in chunks])
lo, hi = np.percentile(lvl, 5), np.percentile(lvl, 99)
amp = np.clip((lvl-lo)/(hi-lo), 0.04, 1)
# 말이 없는 쉼 = 각 막대 안에서 조용한 비율이 높은 곳 (실제 소리 기준)
thr = np.percentile(db, 40)
quiet = np.array([(c < thr).mean() for c in chunks])
cut = quiet > np.percentile(quiet, 55)          # 약 45%를 '뺄 곳'으로 표시
keep_idx = np.where(~cut)[0]

# 2) 완성본 실제 장면 6컷
thumbs = []
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",FINAL],capture_output=True,text=True).stdout)
for i in range(8):
    t = dur*(0.07+0.11*i)
    p = os.path.join(os.path.dirname(OUT), f"th{i}.png")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",FINAL,"-frames:v","1","-vf","scale=192:108",p])
    thumbs.append(Image.open(p).convert("RGB"))

X0, X1 = 48, W-48
BW = (X1-X0)/BARS
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)

def frame(t):
    im = Image.new("RGB",(W,H),BG); d = ImageDraw.Draw(im)
    d.text((48,34),"AI 1차 편집 · 가구 알려주는 송이사 261209",font=F(18,False),fill=SUB)
    # 단계 표시
    steps = ["① 받아쓰기","② 컷 표시","③ 이어 붙이기","④ 색 보정","⑤ 소리 보정"]
    st = 0 if t<2.2 else 1 if t<4.6 else 2 if t<9.6 else 3 if t<13.4 else 4
    x=48
    for i,s in enumerate(steps):
        f=F(16); w=d.textlength(s,font=f)+24
        d.rounded_rectangle((x,72,x+w,104),8,fill=ACC if i==st else SURF,outline=None)
        d.text((x+12,77),s,font=f,fill=BG if i==st else DIM); x+=w+8
    if t>=9.6: return later(im,d,t)
    # 원본 줄
    yc = 216
    d.text((48,140),"원본",font=F(16,False),fill=SUB)
    d.text((X1,140),f"{int(total//60)}:{int(total%60):02d}",font=F(20),fill=INK,anchor="ra")
    scan = ease((t-0.2)/1.8)*BARS
    mark = ease((t-2.4)/1.8)*BARS
    for i in range(BARS):
        h = amp[i]*46; x = X0+i*BW
        if i > scan: col = LINE
        elif cut[i] and i < mark: col = RED
        else: col = (90,104,122)
        d.rectangle((x,yc-h,x+BW*0.62,yc+h),fill=col)
    if t<2.2:
        px = X0+scan*BW; d.line((px,yc-60,px,yc+60),fill=ACC,width=2)
    # 완성 줄
    y2 = 376
    p3 = ease((t-4.8)/1.6)
    if t>4.6:
        d.text((48,296),"AI 1차 컷 → 직접 다듬은 완성본",font=F(16,False),fill=SUB)
        n = len(keep_idx); final_w = (X1-X0)*(705/total)   # 완성 11:45
        for j,i in enumerate(keep_idx):
            sx = X0+i*BW; tx = X0+j*(final_w/n)
            x = sx+(tx-sx)*p3; h = amp[i]*46
            d.rectangle((x,y2-h,x+max(1.2,(final_w/n)*0.62 if p3>0.5 else BW*0.62),y2+h),fill=ACC)
        if p3>0.7:
            a = ease((p3-0.7)/0.3)
            c = tuple(int(BG[k]+(INK[k]-BG[k])*a) for k in range(3))
            d.text((X0+final_w+20,y2-24),"11:45",font=F(34),fill=c)
            d.text((X0+final_w+20,y2+18),"223컷 · 1.15배속(피치 유지)",font=F(15,False),fill=tuple(int(BG[k]+(SUB[k]-BG[k])*a) for k in range(3)))
    # 완성본 장면
    if t>6.6:
        a = ease((t-6.6)/0.8)
        for i,th in enumerate(thumbs[:8]):
            x = 48+i*(108+3)
            if x+108>X1: break
            tm = th.resize((108,61)); bl = Image.blend(Image.new("RGB",tm.size,BG),tm,a)
            im.paste(bl,(int(x),458))
    return im

RAW = Image.open(os.path.join(os.path.dirname(OUT),"raw_200.png")).convert("RGB").resize((416,234))
FIN = Image.open(os.path.join(os.path.dirname(OUT),"fin_160.png")).convert("RGB").resize((416,234))
def fade(c,a): return tuple(int(BG[k]+(c[k]-BG[k])*a) for k in range(3))
def later(im,d,t):
    if t<13.4:   # 색 보정: 원본 카메라 → 완성본
        a=ease((t-9.6)/0.5)
        im.paste(Image.blend(Image.new("RGB",RAW.size,BG),RAW,a),(48,150))
        b=ease((t-10.6)/0.8)
        im.paste(Image.blend(Image.new("RGB",FIN.size,BG),FIN,b),(496,150))
        d.text((48,396),"원본 카메라(캐논)",font=F(16,False),fill=fade(SUB,a))
        d.text((496,396),"완성본 · 다른 카메라와 색 맞춤",font=F(16,False),fill=fade(ACC,b))
        d.text((48,440),"화이트밸런스 · 노출 · 채도를 맞추고, 카메라 2대의 색을 하나로",font=F(18),fill=fade(INK,b))
        return im
    # 소리 보정: 실제 측정값
    a=ease((t-13.4)/0.6)
    d.text((48,150),"원본 마이크",font=F(18,False),fill=fade(SUB,a))
    d.text((48,290),"보정 후 (유튜브 기준 음량)",font=F(18,False),fill=fade(ACC,a))
    lo,hi=-40,-8
    def bar(y,v,col,p):
        d.rounded_rectangle((48,y,X1,y+34),8,fill=SURF)
        w=(X1-48)*(v-lo)/(hi-lo)*p
        if w>4: d.rounded_rectangle((48,y,48+w,y+34),8,fill=col)
    bar(186,-29.1,(90,104,122),a); bar(326,-14.0,ACC,ease((t-14.0)/0.9))
    d.text((X1,150),"-29.1 LUFS",font=F(22),fill=fade(INK,a),anchor="ra")
    d.text((X1,290),"-14.0 LUFS",font=F(22),fill=fade(INK,ease((t-14.6)/0.4)),anchor="ra")
    d.text((48,430),"잡음 정리 · 목소리 EQ · 리미터로 영상마다 같은 크기로",font=F(18),fill=fade(INK,ease((t-14.6)/0.5)))
    return im

T = 16.5
tmp = os.path.join(os.path.dirname(OUT),"frames"); os.makedirs(tmp,exist_ok=True)
for k in range(int(T*FPS)):
    frame(k/FPS).save(os.path.join(tmp,f"{k:04d}.png"))
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i",os.path.join(tmp,"%04d.png"),
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","26","-preset","slow","-movflags","+faststart",OUT],check=True)
frame(9.2).save(OUT.replace(".mp4","-poster.jpg"),quality=85)
print("ok", os.path.getsize(OUT))
