"""Verify the real browser workflow and optionally capture a captioned demo."""

import argparse
import base64
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Recorder:
    def __init__(self, page, folder):
        self.folder, self.frames = folder, []
        self.session = page.context.new_cdp_session(page)
        self.session.on("Page.screencastFrame", self.receive)
        self.session.send("Page.startScreencast", {"format":"jpeg", "quality":90, "maxWidth":1536, "maxHeight":960, "everyNthFrame":1})

    def receive(self, event):
        moment = time.monotonic()
        path = self.folder / f"frame-{len(self.frames):05d}.jpg"
        path.write_bytes(base64.b64decode(event["data"]))
        self.frames.append((path, moment))
        self.session.send("Page.screencastFrameAck", {"sessionId":event["sessionId"]})

    def finish(self, output=ROOT/"docs"/"demo.mp4"):
        end = time.monotonic()
        self.session.send("Page.stopScreencast")
        if len(self.frames) < 2:
            raise RuntimeError("Insufficient captured frames.")
        concat = self.folder / "frames.txt"
        with concat.open("w") as out:
            for i, (path, moment) in enumerate(self.frames):
                following = self.frames[i+1][1] if i+1<len(self.frames) else end
                out.write(f"file '{path.as_posix()}'\nduration {max(.04, following-moment):.6f}\n")
            out.write(f"file '{self.frames[-1][0].as_posix()}'\n")
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),
                        "-vf","fps=25","-c:v","libx264","-preset","fast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",str(output)],check=True)


def caption(page, title, text, recording, seconds=0):
    if not recording:
        return
    page.evaluate("""([title,text])=>{
      let box=document.querySelector('#demo-caption');
      if(!box){box=document.createElement('div');box.id='demo-caption';Object.assign(box.style,{position:'fixed',bottom:'14px',left:'240px',right:'20px',zIndex:'9999',pointerEvents:'none',background:'rgba(21,37,59,.97)',color:'white',padding:'16px 22px',borderRadius:'11px',boxShadow:'0 5px 22px #12263b44',fontFamily:'Segoe UI,Arial,sans-serif'});box.innerHTML='<div style="font-size:19px;font-weight:750;color:#a8ccff;margin-bottom:5px"></div><div style="font-size:18px;line-height:1.35"></div>';document.body.appendChild(box)}
      box.children[0].textContent=title;box.children[1].textContent=text;
    }""", [title,text])
    page.wait_for_timeout(seconds*1000)


def choice(page, question, answer):
    page.locator(f'input[name="{question}"][value="{answer}"]').check()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8095/")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    (ROOT / "docs").mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="learn2decide-video-") as temp, sync_playwright() as pw:
        executable=Path(pw.chromium.executable_path)
        browser=pw.chromium.launch(headless=True,executable_path=str(executable) if executable.exists() else shutil.which("google-chrome"),args=["--no-sandbox","--disable-dev-shm-usage"])
        page=browser.new_page(viewport={"width":1536,"height":960},device_scale_factor=1,accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(args.url,wait_until="networkidle")
        page.wait_for_function("document.getElementById('health').textContent.includes('Local models ready')")
        recorder=Recorder(page,Path(temp)) if args.record else None
        caption(page,"Learn2Decide · HETIC 2026","A student founder learns the missing concepts and applies them to a pricing decision. This is a scripted walkthrough of a synthetic case.",args.record,6)
        page.locator('#agentStart').click()
        page.get_by_role('heading',name='Diagnose your knowledge').wait_for()
        caption(page,"1 · Diagnose first","An independent diagnostic establishes which concepts the learner already understands.",args.record,3)
        page.locator('input[name=D1]').fill('650')
        choice(page,'D2','b')
        page.locator('input[name=D3]').fill('10')
        choice(page,'D4','a'); choice(page,'D5','c')
        caption(page,"Initial knowledge","This demo learner knows contribution margin but makes mistakes on break-even and demand validation.",args.record,3)
        page.locator('form[data-form=diagnostic] button').click()
        page.get_by_role('heading',name='Your personalized learning route').wait_for(timeout=120000)
        assert page.locator('#preScore').inner_text()=='2/5'
        assert page.locator('#routeMetric').inner_text()=='2/3'
        assert page.locator('#lesson-margin').count()==0
        page.evaluate('window.scrollTo(0,0)')
        if not args.record: page.screenshot(path=str(ROOT/'docs'/'demo-route.png'))
        caption(page,"2 · Learn only the gaps","All-MiniLM selects lesson evidence and Qwen3 chooses a grounded hint. Two of three lessons are assigned; estimated study blocks fall from 12 to 8 minutes.",args.record,6)
        if args.record: page.screenshot(path=str(ROOT/'docs'/'demo-route.png'))
        first=page.locator('form[data-concept=break_even]')
        first.locator('input').fill('15')
        first.get_by_role('button').click()
        page.get_by_text('Try again.').wait_for()
        caption(page,"Work through the misconception","The practice feedback is tied to a source. The learner corrects the rounding mistake.",args.record,4)
        page.locator('form[data-concept=break_even] input').fill('16')
        page.locator('form[data-concept=break_even] button').click()
        page.locator('#lesson-break_even').get_by_text('Practiced').wait_for()
        choice(page,'practice-validation','b')
        page.locator('form[data-concept=validation] button').click()
        page.locator('#lesson-validation').get_by_text('Practiced').wait_for()
        page.locator('#startAssessment').click()
        page.get_by_role('heading',name='Independent understanding check').wait_for()
        caption(page,"3 · Transfer to a new problem","The independent assessment uses new questions and withholds learning hints.",args.record,4)
        page.locator('input[name=A1]').fill('850');choice(page,'A2','a')
        page.locator('input[name=A3]').fill('20');choice(page,'A4','b');choice(page,'A5','a')
        page.locator('form[data-form=assessment] button').click()
        page.get_by_role('heading',name='Apply your learning to a founder decision').wait_for()
        assert page.locator('#postScore').inner_text()=='5/5'
        caption(page,"4 · Apply the learning","The scripted answers show the full assessment workflow. A real student study is needed to measure learning gains.",args.record,6)
        for key,value in {'margin_a':'700','break_even_a':'20','margin_b':'1200','break_even_b':'11'}.items():page.locator('#'+key).fill(value)
        page.locator('#choice').select_option('both')
        page.locator('#reason').fill('Option B needs fewer sales to cover costs, but willingness to pay is unknown. Compare both prices with customer evidence.')
        page.locator('#next_test').fill('Show the same offer to comparable student groups at two prices. Record reservations and reasons for declining.')
        page.locator('input[name=approved]').check()
        page.locator('#approve').click()
        page.get_by_text('Recheck break-even · S03').wait_for()
        caption(page,"Human checkpoint with calculation checks","The app catches an incorrect break-even count before approval. The founder corrects the numbers and owns the price-test decision.",args.record,5)
        page.locator('#break_even_b').fill('12')
        page.locator('#approve').click()
        page.get_by_role('heading',name='Your approved founder brief').wait_for()
        page.evaluate('window.scrollTo(0,0)')
        if not args.record: page.screenshot(path=str(ROOT/'docs'/'demo-approved.png'))
        caption(page,"5 · Export the approved experiment","The learning check, verified calculations, source evidence and founder's rationale are linked in the approved brief.",args.record,6)
        if args.record:
            caption(page,"Scripted demo · synthetic training case","The sample answers demonstrate the workflow. Human learning gains require independent participant testing.",True,3)
            page.screenshot(path=str(ROOT/'docs'/'demo-approved.png'))
        with page.expect_download() as download: page.locator('#export').click()
        text=download.value.path().read_text()
        assert '| B | ¥1,500 | ¥1,200 | 12 |' in text and 'Human-approved' in text
        if args.record:
            page.locator('#aiTime').scroll_into_view_if_needed()
            caption(page,"Evidence and reproducibility","Six synthetic diagnostic profiles produced the expected study route, and all eight assigned lessons had valid source links. No paid AI API is used.",True,7)
            page.evaluate('window.scrollTo(0,0)')
            caption(page,"Try a learning sprint locally","Free models, source-linked lessons, manual baseline mode and a founder-owned decision. The planned 33% study-block reduction is not a measured human time saving.",True,7)
            recorder.finish()
        else:
            page.locator('#manualStart').click()
            page.get_by_role('heading',name='Diagnose your knowledge').wait_for()
            for name,value in [('D1','650'),('D3','20')]:page.locator(f'input[name={name}]').fill(value)
            for name,value in [('D2','b'),('D4','c'),('D5','a')]:choice(page,name,value)
            page.locator('form[data-form=diagnostic] button').click()
            page.get_by_role('heading',name='Full-material study route').wait_for()
            assert page.locator('#routeMetric').inner_text()=='3/3'
        assert not errors,errors
        print('Live browser workflow passed: diagnostic, adaptive route, practice feedback, independent assessment, calculation correction, human approval and export.')
        browser.close()


if __name__=='__main__':
    main()
