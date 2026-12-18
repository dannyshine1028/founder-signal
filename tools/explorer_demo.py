"""Verify the explorer-to-founder-lab workflow and optionally record it."""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from browser_demo import Recorder, caption, choice

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:8095/')
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    with TemporaryDirectory(prefix='learn2decide-explorer-') as tmp,sync_playwright() as pw:
        executable=Path(pw.chromium.executable_path)
        browser=pw.chromium.launch(headless=True,executable_path=str(executable) if executable.exists() else shutil.which('google-chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1536,'height':960},device_scale_factor=1,accept_downloads=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(args.url.rstrip('/')+'/explorer.html',wait_until='networkidle')
        page.wait_for_function("document.getElementById('health').textContent.includes('Local models ready')")
        recorder=Recorder(page,Path(tmp)) if args.record else None
        caption(page,'Learn2Decide · Student founder pathway','A student explores interests, observed skills and university courses before learning the concepts needed for a venture. The catalog and profile are fictional.',args.record,5)
        page.locator('#example').click()
        page.locator('#interestItems').scroll_into_view_if_needed()
        caption(page,'1 · Interests and university constraints','Students rate six activities, set year, term, weekly study hours and available credits. The demo university has three programs and twelve courses.',args.record,5)
        page.locator('#taskItems').scroll_into_view_if_needed()
        caption(page,'2 · Different forms of evidence','Situational choices, numeric and multiple-choice tasks, and a written reflection remain separate. The example profile is not a psychological aptitude test.',args.record,5)
        page.locator('#analyze').click()
        page.locator('#resultPanel').wait_for(state='visible',timeout=120000)
        assert page.locator('#profileCards').get_by_text('2/3',exact=True).is_visible()
        assert page.locator('#programCards .program-card').count()==3
        assert page.locator('#programCards .program-card').first.get_by_role('heading',name='Entrepreneurship & Management').is_visible()
        page.locator('#resultPanel').scroll_into_view_if_needed()
        page.wait_for_timeout(750)
        caption(page,'3 · A profile grounded in responses','AI compares the stated goal and reflection with the catalog. Interests, preferences and specific observed skills are shown separately.',args.record,6)
        if not args.record: page.screenshot(path=str(ROOT/'docs'/'explorer-profile.png'))
        page.locator('#programCards').scroll_into_view_if_needed()
        caption(page,'Compare university options','Transparent ranking components explain program exploration. Local Qwen selects a starter only from courses that satisfy the catalog eligibility rules.',args.record,6)
        page.locator('button[data-program=business]').click()
        page.locator('#planPanel').scroll_into_view_if_needed()
        page.wait_for_timeout(800)
        assert page.locator('#planWeeks .week-card').count()==4
        if not args.record: page.screenshot(path=str(ROOT/'docs'/'explorer-plan.png'))
        caption(page,'4 · Review a feasible four-week plan','The selected path respects prerequisite, term, year, hours and credit constraints. The learner confirms the program and explains their own choice.',args.record,5)
        page.locator('#approveForm textarea').fill('I enjoy interpreting data and exploring business ideas. These courses help me evaluate pricing and test customer demand within my weekly time.')
        page.locator('#approveForm input[type=checkbox]').check()
        page.locator('#approvePlan').click()
        page.locator('#approvedPlan').wait_for(state='visible')
        assert 'Entrepreneurship & Management' in page.locator('#approvedSummary').inner_text()
        with page.expect_download() as download: page.locator('#downloadPlan').click()
        assert 'Four-week exploration plan' in download.value.path().read_text()
        page.locator('#continueLab').click()
        page.locator('#linkedPlan').wait_for(state='visible')
        assert 'Entrepreneurship & Management' in page.locator('#linkedPlan').inner_text()
        caption(page,'5 · Apply your approved learning path','The chosen program, course IDs, study capacity and venture goal are carried into the existing pricing learning lab.',args.record,5)
        page.locator('#agentStart').click()
        page.get_by_role('heading',name='Diagnose your knowledge').wait_for()
        page.locator('input[name=D1]').fill('650');choice(page,'D2','b');page.locator('input[name=D3]').fill('10');choice(page,'D4','a');choice(page,'D5','c')
        page.locator('form[data-form=diagnostic] button').click()
        page.get_by_role('heading',name='Your personalized learning route').wait_for(timeout=120000)
        assert page.locator('#routeMetric').inner_text()=='2/3'
        caption(page,'Study the concepts you need','The original Learn2Decide workflow diagnoses contribution margin, break-even and demand validation, and assigns missing concepts.',args.record,5)
        page.locator('form[data-concept=break_even] input').fill('16');page.locator('form[data-concept=break_even] button').click()
        page.locator('#lesson-break_even').get_by_text('Practiced').wait_for()
        choice(page,'practice-validation','b');page.locator('form[data-concept=validation] button').click()
        page.locator('#lesson-validation').get_by_text('Practiced').wait_for()
        page.locator('#startAssessment').click(); page.get_by_role('heading',name='Independent understanding check').wait_for()
        page.locator('input[name=A1]').fill('850');choice(page,'A2','a');page.locator('input[name=A3]').fill('20');choice(page,'A4','b');choice(page,'A5','a')
        page.locator('form[data-form=assessment] button').click();page.get_by_role('heading',name='Apply your learning to a founder decision').wait_for()
        caption(page,'Independent questions, then the founder task','New problems assess the same concepts. Scripted example responses demonstrate the workflow, while human learning gains require a participant study.',args.record,5)
        for key,value in {'margin_a':'700','break_even_a':'20','margin_b':'1200','break_even_b':'12'}.items():page.locator('#'+key).fill(value)
        page.locator('#choice').select_option('both');page.locator('#reason').fill('The higher price reduces break-even volume. Customer demand has not been measured.')
        page.locator('#next_test').fill('Show identical offers at two prices to comparable student groups and record reservations.')
        page.locator('input[name=approved]').check();page.locator('#approve').click()
        page.get_by_role('heading',name='Your approved founder brief').wait_for()
        with page.expect_download() as download:page.locator('#export').click()
        brief=download.value.path().read_text()
        assert 'Approved exploration pathway' in brief and 'Entrepreneurship & Management' in brief and 'Human-approved next step' in brief
        page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(500)
        caption(page,'6 · One traceable, human-approved result','The exported brief preserves the approved university pathway, coursework proposal, pricing calculations, source evidence and founder rationale.',args.record,6)
        if not args.record:page.screenshot(path=str(ROOT/'docs'/'explorer-connected.png'))
        if recorder:
            caption(page,'Real local inference, verified constraints','Six synthetic profiles passed all course constraint checks. Fifteen eligible program plans had valid AI-selected starter courses. No paid AI requests occur.',True,6)
            recorder.finish(ROOT/'docs'/'explorer-demo.mp4')
        assert not errors,errors
        print('Explorer integration passed: assessment, ranking, schedule, approval, export, linked learning lab and final brief.')
        browser.close()

if __name__=='__main__': main()
