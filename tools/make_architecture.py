"""Render the implemented local workflow as a PNG for HETIC submission."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
image = Image.new('RGB', (1600, 800), '#f3f6f9')
draw = ImageDraw.Draw(image)
fonts = Path('/usr/share/fonts/truetype/dejavu')

def font(size, bold=False): return ImageFont.truetype(str(fonts / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)

def box(x,y,w,h,title,lines,background='#ffffff',border='#cfdaea'):
    draw.rounded_rectangle((x,y,x+w,y+h),radius=16,fill=background,outline=border,width=2)
    draw.text((x+17,y+15),title,font=font(22,True),fill='#1b2b3d')
    for i,line in enumerate(lines): draw.text((x+17,y+59+i*28),line,font=font(17),fill='#52677c')

def arrow(x1,y1,x2,y2):
    draw.line((x1,y1,x2,y2),fill='#1f5fc2',width=4)
    if x1==x2: draw.polygon([(x2,y2),(x2-9,y2-13),(x2+9,y2-13)],fill='#1f5fc2')
    else: draw.polygon([(x2,y2),(x2-13,y2-9),(x2-13,y2+9)],fill='#1f5fc2')

draw.text((47,35),'Learn2Decide · Local adaptive learning architecture',font=font(32,True),fill='#1b2b3d')
draw.text((50,88),'Course evidence → knowledge-gap diagnosis → focused study → independent assessment → human decision',font=font(19),fill='#52677c')
draw.rounded_rectangle((40,132,1560,737),radius=24,fill='#eaf0f7',outline='#d0ddec',width=2)
draw.text((65,151),'LOCAL DEVICE   ·   PYTHON SERVER + BROWSER + OLLAMA',font=font(19,True),fill='#1f5fc2')
box(65,205,343,184,'1. Course + diagnostic',['Synthetic source material','Three concepts and five questions','Objective grading']);
box(440,205,355,184,'2. AI learning route',['All-MiniLM ranks source excerpts','Qwen3 chooses grounded hints','Skip mastered concepts'],'#f4f8ff','#9fb9e1')
box(827,205,340,184,'3. Focused practice',['Original course sources','Mistake-specific hints','Numeric and choice feedback'],'#f4f8ff','#9fb9e1')
box(1199,205,335,184,'4. Independent check',['Five new questions','No tutoring hints','Pre/post scores'], '#fff')
arrow(408,295,440,295);arrow(795,295,827,295);arrow(1167,295,1199,295)
draw.text((72,420),'AI selects material and teaching hints. Answer keys and business calculations are deterministic.',font=font(18),fill='#52677c')
draw.line((1366,389,1366,478,600,478),fill='#1f5fc2',width=4);arrow(600,478,600,511)
box(330,511,540,178,'5. Human pricing checkpoint',['Check both pricing options and margins','Verify break-even and missing demand evidence','Choose hypothesis, rationale, next experiment'],'#fffaed','#e7d1a0')
arrow(870,601,930,601)
box(930,511,604,178,'6. Approved decision brief',['Source IDs, checked calculations and experiment','Session time, pre/post assessment results','User-initiated local Markdown export'],'#e8f6ef','#b9deca')
draw.text((48,758),'Zero paid AI runtime requests · local study sessions · manual comparison and actual model timing',font=font(17,True),fill='#13765d')
out=ROOT/'docs'/'architecture.png';out.parent.mkdir(exist_ok=True);image.save(out)
