import argparse,json,math,os,random,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=720,1280,24
T={
"earth_stops":("WHAT IF EARTH STOPPED SPINNING?","What if Earth stopped spinning right now?",["At the equator, Earth’s surface moves at about 1,670 kilometres per hour because the planet rotates.","If Earth stopped instantly, the atmosphere and oceans would keep moving. The resulting winds and water movement would be catastrophic.","Earth would not simply freeze in place. A day would eventually last a year, with months of sunlight followed by months of darkness.","The result depends on how the stop happened. A sudden stop is an extinction-level disaster; a gradual slowdown would be very different."],"earth","#54C8FF","NASA Earth facts: https://science.nasa.gov/earth/facts/ | NOAA: https://oceanservice.noaa.gov/"),
"moon_vanishes":("WHAT IF THE MOON VANISHED?","What if the Moon vanished tonight?",["The night sky would lose its brightest natural object. But the changes would reach far beyond the view from your window.","The Moon is the main driver of ocean tides. Without it, the Sun would still create tides, but many places would see smaller tidal ranges.","The Moon also influences the stability of Earth’s axial tilt over very long periods. Without it, the tilt could vary more dramatically.","Life would not end overnight. But coastlines, ecosystems, calendars and the night sky would all change."],"moon","#B9C9FF","NASA Moon facts: https://science.nasa.gov/moon/ | NOAA tides: https://oceanservice.noaa.gov/education/tutorial_tides/"),
"gravity_doubles":("WHAT IF GRAVITY DOUBLED?","What if gravity suddenly became twice as strong?",["Your mass would stay the same, but your weight would double. Every movement would demand more force.","Jumping would become much harder. Buildings and bridges would face greater loads, and some structures could fail.","Animals, plants and even the shape of the human body would face new limits.","The exact outcome depends on the impossible assumption: does gravity change only locally, or does the whole Earth change too?"],"gravity","#FFB45E","NASA spaceflight basics: https://science.nasa.gov/learn/basics-of-space-flight/chapter1-3/ | USGS: https://www.usgs.gov/"),
"sun_disappears":("WHAT IF THE SUN DISAPPEARED?","What if the Sun disappeared without warning?",["For about eight minutes, Earth would carry on as normal. That is how long sunlight takes to reach us.","Then the sky would go dark. Earth would also stop following its orbit and continue along a path into space.","Temperatures would fall, photosynthesis would stop, and food chains that depend on sunlight would begin to collapse.","The oceans would freeze from the surface downward over time. Some life could persist near geothermal heat, but the surface world would become unrecognisable."],"sun","#FFCF63","NASA Sun facts: https://science.nasa.gov/sun/facts/ | NASA Solar System: https://science.nasa.gov/solar-system/"),
"oceans_vanish":("WHAT IF EARTH LOST ITS OCEANS?","What if every ocean on Earth vanished?",["More than seventy percent of Earth’s surface is covered by ocean. Removing that water would expose vast basins and underwater mountain ranges.","The oceans move heat around the world. Without them, many regions would face far more extreme temperatures.","The water cycle would be devastated. Rainfall patterns would change dramatically, and familiar ecosystems would lose the water they depend on.","The seabed would not be a new continent ready for people. It is a harsh landscape, with deep trenches, steep slopes and no breathable air."],"ocean","#42D9C5","NOAA ocean facts: https://oceanservice.noaa.gov/facts/oceanwater.html | NASA Earth Observatory: https://earthobservatory.nasa.gov/")}
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if b else "")+".ttf"
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
def lines(d,s,f,m):
 out=[];cur=""
 for w in s.split():
  z=(cur+" "+w).strip()
  if d.textbbox((0,0),z,font=f)[2]<=m:cur=z
  else:
   if cur:out.append(cur)
   cur=w
 if cur:out.append(cur)
 return out
def center(d,s,y,f,col,m=610):
 ls=lines(d,s,f,m);h=d.textbbox((0,0),"Ag",font=f)[3];y-=len(ls)*(h+7)/2
 for z in ls:
  b=d.textbbox((0,0),z,font=f);d.text(((W-b[2]+b[0])/2,y),z,font=f,fill=col,stroke_width=1,stroke_fill="#06101E");y+=h+7
def planet(d,x,y,r,c,t):
 d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline="#D9F0FF",width=3)
 for j in range(4):
  yy=y-r*.45+j*r*.28+math.sin(t+j)*r*.06
  d.arc((x-r*.9,yy-r*.3,x+r*.9,yy+r*.4),190,350,fill="#8BDFFF",width=4)
def make(kind,t,accent,title,duration,caption):
 im=Image.new("RGB",(W,H));p=im.load()
 for y in range(H):
  k=y/H;c=tuple(int(a*(1-k)+b*k) for a,b in zip((4,9,22),(12,30,53)))
  for x in range(W):p[x,y]=c
 d=ImageDraw.Draw(im)
 for i in range(70):
  x=(i*97+31)%W;y=(i*173+83)%790;v=int(110+100*(.5+.5*math.sin(t*1.5+i)))
  d.ellipse((x,y,x+2,y+2),fill=(v,v,v))
 d.rounded_rectangle((28,28,692,1252),radius=28,outline="#29445F",width=2)
 d.text((58,58),"WHAT IF LAB",font=font(21,1),fill=accent)
 d.text((58,96),"SCIENCE • SCENARIOS • CONSEQUENCES",font=font(13,1),fill="#9CB2C9")
 d.line((58,135,662,135),fill="#29445F",width=2);center(d,title,220,font(34,1),"#FFFFFF")
 x=y=555
 if kind=="earth":
  planet(d,x,y,205,"#176A9A",t*1.2)
  for k in range(3):
   dx=math.sin(t*1.3+k)*120;d.arc((x-205+dx,y-205,x+205-dx,y+205),75,285,fill="#73D6FF",width=4)
  d.arc((x-270,y-270,x+270,y+270),200,340,fill=accent,width=5)
  d.text((75,820),"ROTATION AT THE EQUATOR",font=font(24,1),fill=accent);d.text((75,865),"≈ 1,670 km/h",font=font(48,1),fill="white")
 elif kind=="moon":
  planet(d,x-70,y,178,"#176A9A",t*.5);d.ellipse((x-275,y-215,x+275,y+215),outline="#49647D",width=2)
  mx=x+210*math.cos(t*1.3);my=y+150*math.sin(t*1.3);d.ellipse((mx-63,my-63,mx+63,my+63),fill="#C6CCD8",outline="white",width=3)
  d.text((75,820),"MOON-DRIVEN TIDES",font=font(24,1),fill=accent);d.text((75,865),"The Sun still creates tides",font=font(30,1),fill="white")
 elif kind=="gravity":
  d.line((120,790,600,790),fill="#7189A4",width=5);b=abs(math.sin(t*2))*35
  d.ellipse((322,420-b,398,496-b),fill="#F0C49A");d.rounded_rectangle((302,495-b,418,700-b),radius=28,fill="#3F9ED1")
  d.line((325,690-b,275,780-b),fill="#F0C49A",width=22);d.line((395,690-b,445,780-b),fill="#F0C49A",width=22)
  for i in range(3):
   yy=330+i*55+((t*180)%55);d.rounded_rectangle((115+i*190,yy,165+i*190,yy+50),radius=8,fill="#F3A64D")
  d.text((75,835),"WEIGHT",font=font(24,1),fill=accent);d.text((75,875),"2× HIGHER",font=font(50,1),fill="white")
 elif kind=="sun":
  r=135+10*math.sin(t*2);d.ellipse((x-r,y-r,x+r,y+r),fill="#FFB52E",outline="#FFE9A5",width=4)
  for i in range(12):
   a=i*math.pi/6+t*.15;d.line((x+150*math.cos(a),y+150*math.sin(a),x+205*math.cos(a),y+205*math.sin(a)),fill="#F8C85A",width=5)
  d.ellipse((90,350,630,710),outline="#46617A",width=2);planet(d,x+245*math.cos(t*.45),y+165*math.sin(t*.45),43,"#3C9BC8",t)
  d.text((75,820),"LIGHT TRAVEL TIME",font=font(24,1),fill=accent);d.text((75,865),"≈ 8 minutes 20 seconds",font=font(38,1),fill="white")
 else:
  d.rectangle((0,600,W,800),fill="#135E87")
  for i in range(7):
   yy=620+i*27+math.sin(t*2+i)*7;d.arc((i*115-30,yy,W,yy+90),180,350,fill="#57D5E8",width=4)
  d.polygon([(0,800),(120,720),(240,765),(355,640),(470,755),(590,690),(720,780),(720,900),(0,900)],fill="#7A6958")
  d.line((0,610,720,610),fill=accent,width=5);d.text((75,835),"OCEAN BASINS EXPOSED",font=font(28,1),fill=accent)
 d.rounded_rectangle((60,960,660,970),radius=5,fill="#233B53");d.rounded_rectangle((60,960,60+600*min(1,t/duration),970),radius=5,fill=accent)
 d.rounded_rectangle((54,1005,666,1190),radius=22,fill="#101F34",outline="#35516D",width=2);center(d,caption,1095,font(27,1),"white",550)
 d.text((60,1210),"HYPOTHETICAL SCENARIO • NOT A PREDICTION",font=font(13,1),fill="#8FA7BF")
 return im
def run(c,**kw):subprocess.run(c,check=True,**kw)
def main():
 a=argparse.ArgumentParser();a.add_argument("--topic",choices=["random",*T],default="random");a.add_argument("--duration",type=int,choices=[30,45,60],default=45);a.add_argument("--out",default="output");z=a.parse_args()
 key=random.choice(list(T)) if z.topic=="random" else z.topic;title,hook,body,kind,accent,sources=T[key];out=Path(z.out);out.mkdir(parents=True,exist_ok=True)
 beats=[hook,*body,"So… would you want to live in that world?"];narration=" ".join(beats)
 (out/"narration.txt").write_text(narration+"\n",encoding="utf-8");(out/"sources.txt").write_text(sources+"\n\nScenario: "+key+"\nSimplified hypothetical, not a prediction.\n",encoding="utf-8")
 voice=out/"voice.wav";model=os.getenv("PIPER_MODEL","");piper=os.getenv("PIPER_BIN","piper")
 if model and Path(model).exists():
  try:run([piper,"--model",model,"--output_file",str(voice)],input=narration,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);print("TTS_ENGINE=piper")
  except Exception as e:print("Piper fallback",type(e).__name__)
 if not voice.exists():run(["espeak-ng","-v","en-us","-s","145","-p","45","-a","175","-w",str(voice),narration]);print("TTS_ENGINE=espeak-ng")
 dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(voice)],text=True).strip());tempo=max(.88,min(1.12,dur/(z.duration-1)));audio=out/"voice.m4a"
 run(["ffmpeg","-y","-v","error","-i",str(voice),"-filter:a",f"atempo={tempo:.5f},apad,atrim=0:{z.duration},loudnorm=I=-16:TP=-1.5","-t",str(z.duration),"-c:a","aac","-b:a","160k",str(audio)]);voice.unlink(missing_ok=True)
 weights=[len(s.split()) for s in beats];total=sum(weights);spans=[];cur=0
 for s,w in zip(beats,weights):end=cur+z.duration*w/total;spans.append((cur,end,s));cur=end
 silent=out/"silent.mp4";ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(silent)],stdin=subprocess.PIPE)
 try:
  for n in range(z.duration*FPS):
   t=n/FPS;cap=next((s for x,y,s in spans if x<=t<y),beats[-1]);ff.stdin.write(make(kind,t,accent,title,z.duration,cap).tobytes())
   if n%120==0:print("FRAME",n,"/",z.duration*FPS)
 finally:ff.stdin.close()
 if ff.wait()!=0:raise RuntimeError("Video encoding failed")
 final=out/"what-if-short.mp4";run(["ffmpeg","-y","-v","error","-i",str(silent),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest","-movflags","+faststart",str(final)])
 silent.unlink(missing_ok=True);audio.unlink(missing_ok=True)
 data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,r_frame_rate","-show_entries","format=duration,size","-of","json",str(final)]));v=next(s for s in data["streams"] if s["codec_name"]=="h264");au=next(s for s in data["streams"] if s["codec_name"]=="aac")
 assert (v["width"],v["height"])==(W,H) and v["r_frame_rate"]=="24/1" and abs(float(data["format"]["duration"])-z.duration)<.7 and float(data["format"]["size"])>100000 and au
 print("SHORT_VALIDATION_OK",json.dumps(data));print("TOPIC_SELECTED",key)
if __name__=="__main__":main()

# Cloud workflow validation trigger.

# Second cloud validation trigger.
