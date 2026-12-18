"""Render the integrated explorer and learning workflow for submission."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
image=Image.new('RGB',(1600,860),'#f3f6fa')
d=ImageDraw.Draw(image)
fonts=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False):return ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
def box(x,y,w,h,title,lines,fill='#fff',border='#cfdaea'):
    d.rounded_rectangle((x,y,x+w,y+h),radius=14,fill=fill,outline=border,width=2)
    d.text((x+16,y+17),title,font=font(21,True),fill='#1b2b3d')
    for i,line in enumerate(lines):d.text((x+16,y+55+i*26),line,font=font(16),fill='#52677c')
def arrow(x1,y1,x2,y2):
    d.line((x1,y1,x2,y2),fill='#1f5fc2',width=4)
    if x1==x2:d.polygon([(x2,y2),(x2-8,y2-12),(x2+8,y2-12)],fill='#1f5fc2')
    else:d.polygon([(x2,y2),(x2-12,y2-8),(x2-12,y2+8)],fill='#1f5fc2')

d.text((45,28),'Learn2Decide · Explore, learn, and decide',font=font(33,True),fill='#1b2b3d')
d.text((48,79),'Student interests and task evidence → eligible courses → approved plan → founder learning and decision',font=font(19),fill='#52677c')
d.rounded_rectangle((35,121,1565,807),radius=24,fill='#eaf0f7',outline='#d0ddec',width=2)
d.text((64,141),'LOCAL EXPLORER · BROWSER + PYTHON + OLLAMA',font=font(19,True),fill='#1f5fc2')
box(60,186,350,178,'1. Student evidence',['Interests, scenarios and task answers','Reflection, venture goal, study limits','University catalog with source and year'])
box(440,186,350,178,'2. Assessment & retrieval',['Objective task grading','All-MiniLM program/course ranking','Qwen3 reflection and course choice'],'#f4f8ff','#9fb9e1')
box(820,186,350,178,'3. Feasible pathways',['Year, term, prerequisites','Course restrictions, hours, credits','Program evidence and 4-week plan'],'#f4f8ff','#9fb9e1')
box(1200,186,340,178,'4. Learner approval',['Review preference and skill evidence','Select path and add rationale','Approve and export local plan'],'#fff9ee','#e3c78c')
arrow(410,275,440,275);arrow(790,275,820,275);arrow(1170,275,1200,275)
d.line((1370,364,1370,422,233,422),fill='#1f5fc2',width=4);arrow(233,422,233,478)
d.text((255,444),'APPROVED PATHWAY AND VENTURE GOAL HANDED TO EXISTING FOUNDER LAB',font=font(18,True),fill='#1f5fc2')
box(60,478,345,188,'5. Knowledge diagnostic',['Five independent questions','Three core pricing concepts','Map mastered and missing knowledge'])
box(435,478,345,188,'6. Adaptive learning',['Retrieve evidence and select hints','Practice the missed concepts','Five new independent questions'],'#f4f8ff','#9fb9e1')
box(810,478,345,188,'7. Business task',['Verify margin and break-even','Choose experiment and rationale','Human checkpoint'],'#fff9ee','#e3c78c')
box(1185,478,355,188,'8. Approved brief',['University pathway and course IDs','Checked pricing calculations','Source evidence and session time'],'#e8f6ef','#b9deca')
arrow(405,572,435,572);arrow(780,572,810,572);arrow(1155,572,1185,572)
d.text((65,711),'Model outputs are bounded. Course eligibility, study capacity and numeric answers are checked by code.',font=font(19),fill='#52677c')
d.text((65,754),'Synthetic demonstration catalog · optional user-provided catalog · no paid AI requests · student-owned decisions',font=font(17,True),fill='#13765d')
out=ROOT/'docs'/'explorer-architecture.png';out.parent.mkdir(exist_ok=True);image.save(out)
