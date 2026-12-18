'use strict';

const $ = id => document.getElementById(id);
const stages = ['diagnostic', 'study', 'assessment', 'decision', 'approved'];
const labels = ['Diagnose gaps', 'Personalized study', 'Independent check', 'Founder decision', 'Approved brief'];
let course = null, current = null, sessionId = null, busy = false, clockAnchor = 0;
let decisionDraft = {};
let explorationId = new URLSearchParams(location.search).get('exploration');
const measured = {};

function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[char]);
}

async function request(path, data) {
  const response = await fetch(path, data === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'The request could not be completed.');
  return result;
}

function notify(text, type = '') {
  const element = $('message');
  element.hidden = !text;
  element.textContent = text || '';
  element.className = `notice ${type}`;
}

function setBusy(value) {
  busy = value;
  $('agentStart').disabled = value || !course;
  $('manualStart').disabled = value || !course;
  document.querySelectorAll('#workspace button').forEach(button => { button.disabled = value || button.dataset.locked === 'true'; });
}

function useState(snapshot) {
  current = snapshot;
  clockAnchor = performance.now();
  if (current.stage === 'approved') measured[current.mode] = current.elapsed;
  render();
}

async function start(mode) {
  if (busy || !course) return;
  setBusy(true);
  notify('Starting a local learning session…', 'busy');
  try {
    const snapshot = await request('/api/session', {mode, ...(explorationId?{exploration:explorationId}:{})});
    sessionId = snapshot.id;
    decisionDraft = {};
    useState(snapshot);
    notify('');
  } catch (error) { notify(error.message, 'error'); }
  finally { setBusy(false); }
}

async function act(action, payload, message = '') {
  if (busy || !sessionId) return;
  setBusy(true);
  notify(message || 'Checking your response…', 'busy');
  try {
    const snapshot = await request(`/api/session/${sessionId}/${action}`, payload);
    useState(snapshot);
    notify('');
  } catch (error) { notify(error.message, 'error'); }
  finally { setBusy(false); }
}

function duration(seconds) {
  if (!Number.isFinite(seconds)) return '—';
  const total = Math.round(seconds);
  const m = Math.floor(total / 60), s = total % 60;
  return m ? `${m}m ${String(s).padStart(2,'0')}s` : `${s}s`;
}

function tick() {
  const base = current ? current.elapsed : 0;
  const additional = current && current.stage !== 'approved' ? (performance.now() - clockAnchor) / 1000 : 0;
  const time = Math.floor(base + additional);
  $('timer').textContent = `${String(Math.floor(time / 60)).padStart(2,'0')}:${String(time % 60).padStart(2,'0')}`;
}

function scoreText(value) { return value === null || value === undefined ? '—' : `${value}/5`; }

function renderMetrics() {
  const diagnosticReady = current?.diagnostic !== null && current?.diagnostic !== undefined;
  const total = course.concepts.reduce((sum, item) => sum + item.minutes, 0);
  const assigned = diagnosticReady ? current.route.reduce((sum, step) => sum + course.concepts.find(c => c.id === step.concept).minutes, 0) : null;
  $('preScore').textContent = scoreText(current?.pre_score);
  $('postScore').textContent = scoreText(current?.post_score);
  $('routeMetric').textContent = diagnosticReady ? `${current.route.length}/${course.concepts.length}` : '—';
  $('routeDetail').textContent = diagnosticReady ? `${course.concepts.length-current.route.length} mastered concepts skipped` : `${course.concepts.length} concepts available`;
  $('studyEstimate').textContent = assigned === null ? '—' : `${assigned}m`;
  $('estimateDetail').textContent = assigned === null ? 'Estimate from lesson lengths' : `Plan: ${assigned} of ${total} minutes · estimate`;
  $('scoreDetail').textContent = current?.post_score != null ? `${current.post_score-current.pre_score >= 0 ? '+' : ''}${current.post_score-current.pre_score} correct answers · independent check` : 'New questions · no hints';
  $('modeLabel').textContent = current?.mode === 'manual' ? 'Full route' : current?.mode === 'agent' ? 'Adaptive' : 'Ready';
  $('aiTime').textContent = diagnosticReady ? `${current.stats.seconds.toFixed(2)} s` : '—';
  $('calls').textContent = diagnosticReady ? `${current.stats.embedding_calls} / ${current.stats.chat_calls}` : '—';
  $('tokens').textContent = diagnosticReady ? `${current.stats.prompt_tokens} / ${current.stats.output_tokens}` : '—';
  $('manualTime').textContent = duration(measured.manual);
  $('adaptiveTime').textContent = duration(measured.agent);
  const maximum = Math.max(measured.manual || 0, measured.agent || 0, 1);
  $('manualBar').style.width = `${(measured.manual || 0)/maximum*100}%`;
  $('adaptiveBar').style.width = `${(measured.agent || 0)/maximum*100}%`;
  if (Number.isFinite(measured.manual) && Number.isFinite(measured.agent)) {
    const percent = Math.round(100 * (measured.manual - measured.agent) / Math.max(measured.manual, .01));
    $('timeDetail').textContent = `Observed session difference: ${percent}% time saved. Repeated use of the same exercise may influence timing.`;
  } else $('timeDetail').textContent = 'Complete both workflows to compare elapsed time. Planned study blocks are an estimate.';
}

function renderMap() {
  const active = current ? stages.indexOf(current.stage) : -1;
  $('journey').innerHTML = labels.map((label, index) => `<div class="journey-item ${index === active ? 'active' : index < active ? 'done' : ''}"><span>${index < active ? '✓' : index+1}</span><div>${esc(label)}</div></div>`).join('');
  $('conceptMap').innerHTML = course.concepts.map((concept, index) => {
    const assigned = current?.route.some(step=>step.concept === concept.id);
    const done = current?.practice_complete[concept.id];
    const diagnosed = current?.diagnostic != null;
    let styling = '', status = 'Awaiting diagnostic';
    if (diagnosed) {
      if (!assigned) { styling='good'; status='Mastered on diagnostic · skipped'; }
      else if (done) { styling='good'; status='Practice complete'; }
      else { styling='review'; status='Targeted study assigned'; }
    }
    return `<div class="concept"><span class="concept-icon ${styling}">${done || (diagnosed && !assigned) ? '✓' : index+1}</span><div><strong>${esc(concept.title)}</strong><small>${esc(status)}</small></div></div>`;
  }).join('');
  $('mapNote').textContent = current?.stage === 'assessment' ? 'Independent assessment in progress. No tutoring hints are shown.' : 'The route prioritizes concepts with incorrect diagnostic responses.';
}

function heading(title, text, tag = '') {
  return `<div class="section-heading"><div><h2>${esc(title)}</h2><p>${esc(text)}</p></div>${tag ? `<span class="small-pill">${esc(tag)}</span>` : ''}</div>`;
}

function questionHtml(q, index, field = q.id) {
  const prompt = `<label class="q-label" ${q.type === 'number' ? `for="q-${esc(field)}"` : ''}><span class="q-index">${index+1}.</span>${esc(q.prompt)}</label>`;
  if (q.type === 'number') return `<div class="question">${prompt}<input id="q-${esc(field)}" class="number" name="${esc(field)}" type="text" inputmode="decimal" placeholder="Your numeric answer" required><span class="q-unit">Number</span></div>`;
  return `<fieldset class="question" style="border-left:0;border-right:0;border-bottom:0;margin:0"><legend class="q-label"><span class="q-index">${index+1}.</span>${esc(q.prompt)}</legend>${q.options.map(opt => `<label class="choice"><input type="radio" name="${esc(field)}" value="${esc(opt.id)}" required><span>${esc(opt.label)}</span></label>`).join('')}</fieldset>`;
}

function resultList(results) {
  if (!results) return '';
  return `<div class="results">${results.map(row=>`<div class="result-row"><span class="${row.correct?'':'bad'}">${row.correct?'✓':'!'}</span><div><strong>${esc(row.id)} · ${esc(course.concepts.find(c=>c.id===row.concept).title)}</strong> ${row.correct?'Correct':'Review needed'}<small>${esc(row.explanation)} · Source ${esc(row.source)}</small></div></div>`).join('')}</div>`;
}

function welcome() {
  return `<div class="welcome"><h2>Your first learning sprint</h2><p>${esc(course.objective)} Start with five diagnostic questions. You will see which concepts need study before attempting a new case.</p><div class="welcome-steps">
  <div class="welcome-step"><span class="concept-icon">1</span><div><h3>Find your gaps</h3><p>Complete a short independent diagnostic in unit economics, break-even and demand validation.</p></div></div>
  <div class="welcome-step"><span class="concept-icon">2</span><div><h3>Study the concepts you need</h3><p>Local AI matches your mistakes to lesson evidence and chooses grounded teaching hints. Practice each assigned concept.</p></div></div>
  <div class="welcome-step"><span class="concept-icon">3</span><div><h3>Prove and apply your understanding</h3><p>Complete a new independent assessment, verify a fictional project's calculations, and approve your own experiment plan.</p></div></div></div><div class="footer-actions"><button class="button primary" data-start="agent">Begin diagnostic →</button></div></div>`;
}

function diagnostic() {
  return heading('Diagnose your knowledge', 'Answer the five questions independently. Your responses determine the lesson route.', '5 questions') +
    `<form data-form="diagnostic">${current.questions.map((q,i)=>questionHtml(q,i)).join('')}<div class="footer-actions"><button class="button primary" type="submit">${current.mode==='agent'?'Diagnose & create AI study route':'Check diagnostic & open course'} →</button></div></form>`;
}

function sourceHtml(id) {
  const source = course.sources.find(item => item.id === id);
  return `<blockquote class="source"><strong>${esc(source.id)} · ${esc(source.title)}</strong>${esc(source.text)}</blockquote>`;
}

function study() {
  const mastered = course.concepts.length - current.route.length;
  const allComplete = current.route.every(step => current.practice_complete[step.concept]);
  return heading(current.mode === 'agent' ? 'Your personalized learning route' : 'Full-material study route',
    `${current.pre_score}/5 on the diagnostic. ${mastered} concept(s) skipped. Study and practice each assigned concept before the independent check.`, `${current.route.length} lesson${current.route.length===1?'':'s'}`) +
    `<details><summary class="subtle">Review diagnostic results</summary>${resultList(current.diagnostic)}</details>` +
    current.route.map((step, i) => {
      const concept = course.concepts.find(c => c.id === step.concept);
      const question = current.practice_questions.find(q => q.concept === step.concept);
      const done = current.practice_complete[step.concept], feedback = current.practice_feedback[step.concept];
      return `<article class="lesson" id="lesson-${esc(step.concept)}"><div class="lesson-top"><h3>${i+1}. ${esc(concept.title)}</h3><span class="tag ${done?'good':''}">${done?'Practiced':esc(step.reason)}</span></div>
        <p class="subtle">${esc(concept.summary)}${step.similarity !== null ? ` · Semantic match ${step.similarity.toFixed(2)}` : ''}</p>${sourceHtml(step.sources[0])}${step.sources.length>1?`<details ${current.mode==='manual'?'open':''}><summary class="subtle">Read related source material</summary>${step.sources.slice(1).map(sourceHtml).join('')}</details>`:''}
        ${step.hint ? `<div class="hint"><b>${esc(step.hint_origin)} hint · ${esc(step.hint.id)} · ${esc(step.sources[0])}</b>${esc(step.hint.text)}</div>` : ''}
        ${feedback ? `<div class="feedback ${feedback.correct?'good':''}">${feedback.correct?'Correct.':'Try again.'} ${esc(feedback.explanation)} · ${esc(feedback.source)}</div>` : ''}
        ${done ? '' : `<form data-form="practice" data-concept="${esc(step.concept)}">${questionHtml(question,0,'practice-'+step.concept)}<button class="button secondary small" type="submit">Check practice</button></form>`}</article>`;
    }).join('') + (current.route.length ? '' : '<div class="approved-banner"><strong>All concepts mastered</strong>Your diagnostic indicates that you can proceed directly to the independent check.</div>') +
    `<div class="footer-actions"><button class="button primary" id="startAssessment" data-action="start-assessment" ${allComplete?'':'disabled data-locked="true"'}>Begin independent check →</button></div>`;
}

function assessment() {
  return heading('Independent understanding check', 'Five new questions with different values and scenarios. Complete them without hints; your result is shown after submission.', '5 new questions') +
    `<form data-form="assessment">${current.questions.map((q,i)=>questionHtml(q,i)).join('')}<div class="footer-actions"><button class="button primary" type="submit">Check understanding →</button></div></form>`;
}

function caseOption(key, price) {
  const checks = current.decision_feedback?.checks;
  return `<div class="decision-option"><span class="small-pill">Option ${key.toUpperCase()}</span><strong>¥${price.toLocaleString()}</strong><label class="decision-field" for="margin_${key}">Contribution per sale (¥)</label><input id="margin_${key}" name="margin_${key}" type="text" inputmode="decimal" required value="${esc(decisionDraft['margin_'+key])}">${checks && !checks['margin_'+key] ? '<div class="feedback">Recheck contribution · S01</div>' : ''}<label class="decision-field" for="break_even_${key}">Break-even sales</label><input id="break_even_${key}" name="break_even_${key}" type="text" inputmode="numeric" required value="${esc(decisionDraft['break_even_'+key])}">${checks && !checks['break_even_'+key] ? '<div class="feedback">Recheck break-even · S03</div>' : ''}</div>`;
}

function decision() {
  const c = course.case;
  const allCorrect = current.decision_feedback?.checks && Object.values(current.decision_feedback.checks).every(Boolean);
  return heading('Apply your learning to a founder decision', 'Check the economics, consider the unknown customer demand, and approve a small price test.', 'Human checkpoint') +
    `<div class="feedback ${current.post_score>=4?'good':''}">Independent check: <strong>${current.post_score}/5</strong> · Diagnostic ${current.pre_score}/5. ${current.post_score>=4?'Learning target reached.':'Review remaining gaps before using this result.'}</div><details><summary class="subtle">Inspect independent assessment feedback</summary>${resultList(current.assessment)}</details>
    <div class="lesson"><h3>${esc(c.title)}</h3><p class="subtle">${esc(c.description)}</p><p class="subtle"><strong>Fixed costs:</strong> ¥${c.fixed.toLocaleString()} · <strong>Variable cost per sale:</strong> ¥${c.variable.toLocaleString()}</p></div>
    <form class="decision-form" data-form="decision"><div class="decision-grid">${caseOption('a',c.price_a)}${caseOption('b',c.price_b)}</div>
    ${allCorrect?'<div class="feedback good">All four calculations agree with the unit-economics formula.</div>':''}
    <label class="decision-field" for="choice">Your price-test hypothesis</label><select name="choice" id="choice" required><option value="">Choose a hypothesis</option>${[['a','Test option A – ¥1,000'],['b','Test option B – ¥1,500'],['both','Compare both in a pilot']].map(([key,text])=>`<option value="${key}" ${decisionDraft.choice===key?'selected':''}>${text}</option>`).join('')}</select>
    <label class="decision-field" for="reason">Your reasoning and assumptions</label><textarea id="reason" name="reason" rows="3" minlength="10" maxlength="1000" required placeholder="Explain what the unit economics show and what demand evidence is still missing.">${esc(decisionDraft.reason)}</textarea>
    <label class="decision-field" for="next_test">Next customer validation experiment</label><textarea id="next_test" name="next_test" rows="3" minlength="10" maxlength="1000" required placeholder="Who will you ask? What response will you measure?">${esc(decisionDraft.next_test)}</textarea>
    <details><summary class="subtle">Review the pricing and validation source material</summary>${course.sources.map(s=>sourceHtml(s.id)).join('')}</details>
    <label class="confirm"><input name="approved" type="checkbox" ${decisionDraft.approved?'checked':''} required> <span>I reviewed my calculations, learning results and the missing demand evidence. I own the decision and next experiment.</span></label>
    <div class="footer-actions"><button type="submit" class="button primary" id="approve">Check calculations & approve brief</button></div></form>`;
}

function approved() {
  const d = current.decision;
  const chosen = {a:'Test option A',b:'Test option B',both:'Compare both prices'}[d.choice];
  return heading('Your approved founder brief', 'You completed the learning loop and documented a human-owned business decision.', 'Approved by learner') +
    `<div class="approved-banner"><strong>Learning-to-action complete</strong>Diagnostic ${current.pre_score}/5 → independent check ${current.post_score}/5 · Session ${duration(current.elapsed)}</div><div class="decision-grid"><div class="decision-option"><span class="small-pill">Option A</span><strong>¥1,000</strong><p>Margin ¥${d.calculations.margin_a.toLocaleString()}</p><p class="subtle">Break-even ${d.calculations.break_even_a} sales</p></div><div class="decision-option"><span class="small-pill">Option B</span><strong>¥1,500</strong><p>Margin ¥${d.calculations.margin_b.toLocaleString()}</p><p class="subtle">Break-even ${d.calculations.break_even_b} sales</p></div></div>
    <article class="lesson"><h3>Human decision · ${esc(chosen)}</h3><p class="subtle">${esc(d.reason)}</p><h3 style="margin-top:15px">Next customer experiment</h3><p class="subtle">${esc(d.next_test)}</p></article><details><summary class="subtle">Review independent assessment</summary>${resultList(current.assessment)}</details><div class="footer-actions"><button class="button primary" id="export" data-action="export">↓ Export approved brief</button></div>`;
}

function render() {
  if (!course) return;
  renderMetrics(); renderMap(); tick();
  $('workspace').innerHTML = current ? ({diagnostic,study,assessment,decision,approved}[current.stage])() : welcome();
}

function formAnswers(form) { return Object.fromEntries(new FormData(form).entries()); }

async function exportBrief() {
  if (!current || current.stage !== 'approved' || busy) return;
  setBusy(true);
  try {
    const data = await request(`/api/session/${sessionId}/export`, {});
    const url = URL.createObjectURL(new Blob([data.markdown], {type:'text/markdown;charset=utf-8'}));
    const a = document.createElement('a'); a.href=url; a.download='learn2decide-approved-brief.md'; a.click();
    setTimeout(()=>URL.revokeObjectURL(url), 1000);
    notify('Your approved brief was exported locally.');
  } catch (error) {notify(error.message,'error');}
  finally {setBusy(false);}
}

$('workspace').addEventListener('submit', event => {
  event.preventDefault();
  const form=event.target, kind=form.dataset.form, values=formAnswers(form);
  if(kind==='diagnostic') act('diagnostic',{answers:values},current.mode==='agent'?'Local AI is finding relevant material and selecting grounded hints…':'Grading the diagnostic and preparing the full lesson route…');
  if(kind==='practice') act('practice',{concept:form.dataset.concept,answer:values['practice-'+form.dataset.concept]});
  if(kind==='assessment') act('assessment',{answers:values});
  if(kind==='decision') {
    decisionDraft = {...values, approved:values.approved==='on'};
    act('decision',{calculations:{margin_a:values.margin_a,break_even_a:values.break_even_a,margin_b:values.margin_b,break_even_b:values.break_even_b},choice:values.choice,reason:values.reason,next_test:values.next_test,approved:decisionDraft.approved});
  }
});
$('workspace').addEventListener('click', event => {
  const button=event.target.closest('button'); if(!button)return;
  if(button.dataset.start) start(button.dataset.start);
  if(button.dataset.action==='start-assessment') act('start-assessment',{});
  if(button.dataset.action==='export') exportBrief();
});
$('agentStart').addEventListener('click',()=>start('agent'));
$('manualStart').addEventListener('click',()=>start('manual'));

async function init() {
  setBusy(true);
  if (window.location.protocol === 'file:') {
    notify('Learn2Decide requires its local Python server. Run python3 server.py from the repository root, then open the app.', 'error');
    $('workspace').innerHTML = '<div class="welcome"><h2>Open the running app</h2><p>Learning sessions and the local AI models are served by Python.</p><a class="button primary" href="http://127.0.0.1:8095/">Open Learn2Decide at localhost:8095 →</a></div>';
    $('health').className='pill offline'; $('health').textContent='Local server required';
    return;
  }
  try {course=await request('/api/course');render();}
  catch(error){notify(error.message,'error');}
  finally{setBusy(false);}
  if(explorationId){
    try {
      const plan=await request('/api/explorer/context/'+encodeURIComponent(explorationId));
      $('linkedPlan').hidden=false;
      $('linkedPlan').innerHTML=`<strong>Approved exploration pathway · ${esc(plan.program)}</strong>${esc(plan.catalog.university)} (${esc(plan.catalog.academic_year)}) · ${esc(plan.courses.map(c=>c.id).join(', '))} · ${esc(plan.weekly_hours)} hours/week.<br>Venture goal: ${esc(plan.goal)}`;
    } catch(error) {explorationId=null;notify(error.message,'error');}
  }
  try {
    const result=await request('/api/health'); $('health').className=`pill ${result.ready?'':'offline'}`;
    $('health').innerHTML=`<i></i>${result.ready?'Local models ready':'Local models unavailable'}`;
  } catch { $('health').className='pill offline';$('health').textContent='Server unavailable'; }
  setInterval(tick,250);
}
init();
