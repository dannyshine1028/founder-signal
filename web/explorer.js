'use strict';

const $ = id => document.getElementById(id);
let sample = null, catalog = null, result = null, selected = null, approved = null, busy = false;

function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
}

async function request(path, data) {
  const response = await fetch(path, data === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const value = await response.json();
  if (!response.ok) throw new Error(value.error || 'Unable to complete the request.');
  return value;
}

function notify(message, type = '') {
  $('message').hidden = !message;
  $('message').textContent = message;
  $('message').className = `notice ${type}`;
}

function setBusy(value) {
  busy = value;
  for (const id of ['analyze','example','catalogFile','approvePlan','edit']) $(id).disabled = value || !sample;
  document.querySelectorAll('[data-program]').forEach(button=>{button.disabled=value || button.dataset.unavailable==='true';});
}

function clearResult() {
  result = selected = approved = null;
  $('resultPanel').hidden = true;
  $('inputPanel').hidden = false;
  $('planPanel').hidden = true;
  $('approvedPlan').hidden = true;
  $('approveForm').hidden = false;
  $('approveForm').reset();
}

function setCatalog(value) {
  if (!value || typeof value.university!=='string' || typeof value.academic_year!=='string' || !Array.isArray(value.programs) || !Array.isArray(value.courses) || value.programs.length<1 || value.programs.length>6 || value.courses.length<1 || value.courses.length>30 || !value.programs.every(p=>p && typeof p.id==='string' && typeof p.name==='string') || !value.courses.every(c=>c && typeof c.id==='string' && typeof c.title==='string')) {
    throw new Error('Use the sample catalog structure: university, academic year, programs and courses.');
  }
  catalog = value;
  clearResult();
  $('catalogName').textContent = value.university;
  $('catalogYear').textContent = `Catalog ${value.academic_year} · user-selected academic context`;
  $('catalogBadge').textContent = value.synthetic===true?'Fictional catalog':'User-provided catalog';
  $('programCount').textContent = value.programs.length;
  $('courseCount').textContent = value.courses.length;
  $('currentProgram').innerHTML = '<option value="">Undecided / exploring</option>'+value.programs.map(p=>`<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
  $('catalogNote').textContent = value.synthetic===true?'Fictional catalog for demonstration. Course descriptions and offerings are illustrative.':'User-supplied catalog. Confirm institution, source and academic year with your university before acting on suggestions.';
  $('completedCourses').innerHTML = value.courses.map(c=>`<label><input type="checkbox" name="completed" value="${esc(c.id)}"><span>${esc(c.id)} · ${esc(c.title)}</span></label>`).join('');
}

function renderQuestions() {
  const questions = sample.questions;
  $('interestItems').innerHTML = questions.interests.map(q=>`<label><span>${esc(q.label)}</span><select name="${esc(q.id)}" required><option value="">Select rating</option>${[1,2,3,4,5].map(n=>`<option value="${n}">${n} — ${['Low','Somewhat low','Neutral','Interested','Very interested'][n-1]}</option>`).join('')}</select></label>`).join('');
  $('scenarioItems').innerHTML = questions.scenarios.map(q=>choiceQuestion(q)).join('');
  $('taskItems').innerHTML = questions.tasks.map(q=>q.type==='number'?`<div class="question"><label class="q-label" for="task-${esc(q.id)}">${esc(q.prompt)}</label><input id="task-${esc(q.id)}" class="number" name="${esc(q.id)}" type="text" inputmode="decimal" placeholder="Numeric answer" required><span class="q-unit">%</span></div>`:choiceQuestion(q)).join('');
}

function choiceQuestion(q) {
  return `<fieldset class="question" style="border-left:0;border-right:0;border-bottom:0;margin:0"><legend class="q-label">${esc(q.prompt)}</legend>${q.options.map(o=>`<label class="choice"><input type="radio" name="${esc(q.id)}" value="${esc(o.id)}" required><span>${esc(o.label)}</span></label>`).join('')}</fieldset>`;
}

function fillExample() {
  clearResult();
  const form = $('profileForm');
  const values = {year:'1',term:'fall',current_program:'',hours:'5',credits:'5',goal:'Build a small campus service and learn how to compare pricing, demand evidence and unit economics.',reflection:'I enjoy analyzing survey results in spreadsheets, working with classmates on business ideas and explaining findings. I want to strengthen my ability to evaluate a price test.',I1:'3',I2:'5',I3:'2',I4:'4',I5:'5',I6:'3',W1:'a',W2:'a',K1:'30',K2:'a',K3:'c'};
  form.querySelectorAll('input[name="completed"]').forEach(box=>{box.checked=false;});
  for(const [key,value] of Object.entries(values)) {
    const input = form.elements.namedItem(key);
    if (input) input.value = value;
  }
  notify('Synthetic example profile loaded. You can edit any answer before analyzing.');
}

function readProfile() {
  const f = new FormData($('profileForm'));
  return {catalog, year:Number(f.get('year')),term:f.get('term'),current_program:f.get('current_program'),hours:Number(f.get('hours')),credits:Number(f.get('credits')),
    completed:f.getAll('completed'),goal:f.get('goal'),reflection:f.get('reflection'),
    interests:Object.fromEntries(sample.questions.interests.map(q=>[q.id,Number(f.get(q.id))])),
    scenarios:Object.fromEntries(sample.questions.scenarios.map(q=>[q.id,f.get(q.id)])),
    tasks:Object.fromEntries(sample.questions.tasks.map(q=>[q.id,f.get(q.id)]))};
}

function renderProfile() {
  const p = result.profile;
  const correct = p.tasks.filter(task=>task.correct).length;
  $('profileCards').innerHTML = `<article class="card panel"><h2>Interests you reported</h2><p class="subtle">Six areas · self-selected 1–5 rating</p>${Object.entries(p.interests).map(([key,value])=>`<div class="interest-bar-row"><span>${esc(sample.areas[key])} · ${esc(value.id)}</span><strong>${value.value}/5</strong><div class="bar"><div class="bar-fill" style="width:${value.value/5*100}%"></div></div></div>`).join('')}</article>
    <article class="card panel"><h2>Approach preferences</h2><p class="subtle">Your selected situations, with the original reflection as evidence.</p>${p.preferences.map(item=>`<div class="preference-card"><span class="small-pill">${esc(item.id)} · ${esc(sample.areas[item.area])}</span><p>${esc(item.selection)}</p></div>`).join('')}<blockquote class="source"><strong>R1 · Your reflection</strong>${esc(p.reflection)}</blockquote><div class="hint"><b>${esc(p.reflection_topic.origin)} · R1</b>Activity area: ${esc(sample.areas[p.reflection_topic.area] || 'Unclear')}. Review your own description if the suggested area does not fit.</div></article>
    <article class="card panel"><h2>Observed task results</h2><div class="mini-score">${correct}/${p.tasks.length}</div><p class="subtle">Three specific tasks, with objective feedback.</p>${p.tasks.map(task=>`<div class="concept"><span class="concept-icon ${task.correct?'good':'review'}">${task.correct?'✓':'!'}</span><div><strong>${esc(task.id)} · ${esc(task.skill)}</strong><small>${esc(task.explanation)}</small><small>Your answer: ${esc(task.submitted)}</small></div></div>`).join('')}</article>`;
}

function renderPrograms() {
  $('programCards').innerHTML = result.programs.map((item,index)=>`<article class="card program-card ${item.program.id===selected?'selected':''}"><div><span class="small-pill">Exploration option ${index+1}</span></div><div><h2>${esc(item.program.name)}</h2><p class="subtle">${esc(item.program.faculty)}</p></div><div class="rank-figure"><strong>${item.rank_points.toFixed(1)}</strong><span>ranking points / 100</span></div><div class="component-row"><span>Interest ${item.components.interest}/45</span><span>Preferences ${item.components.preference}/20</span><span>AI relevance ${item.components.semantic}/35</span></div><p class="subtle">${esc(item.program.description)}</p><p class="subtle">${item.related_interests.map(i=>`${esc(i.id)} ${esc(sample.areas[i.area])} ${i.rating}/5`).join(' · ')}</p><h3>Eligible planned courses</h3>${item.courses.length?item.courses.map(c=>`<div class="course-row"><strong>${esc(c.id)} · ${esc(c.title)}</strong>${c.id===item.starter?`<span class="tag good">${esc(item.starter_origin)} starter</span>`:''}<p>${esc(c.description)}</p><p>${c.credits} credits · ${c.hours} h/week · catalog ID ${esc(c.id)}</p></div>`).join(''):'<div class="feedback">No course fits the selected conditions.</div>'}<p class="subtle"><strong>${item.weekly_hours} h/week · ${item.credits} credits</strong></p>${item.excluded.length?`<details><summary>${item.excluded.length} courses excluded — conditions</summary><ul>${item.excluded.map(c=>`<li>${esc(c.id)} · ${esc(c.reasons.join('; '))}</li>`).join('')}</ul></details>`:''}<button class="button ${item.program.id===selected?'primary':'secondary'} full" data-program="${esc(item.program.id)}" ${item.courses.length?'':'disabled data-unavailable="true"'}>${item.program.id===selected?'Selected pathway':'Explore this pathway'}</button></article>`).join('');
}

function chooseProgram(id, scroll = true) {
  const entry = result.programs.find(p=>p.program.id===id);
  if (!entry || !entry.courses.length) return;
  selected = id;
  approved = null;
  $('approveForm').reset();
  $('approveForm').hidden = false;
  $('approvedPlan').hidden = true;
  renderPrograms();
  $('planPanel').hidden = false;
  $('planTitle').textContent = `4-week plan · ${entry.program.name}`;
  $('planSummary').textContent = `${entry.weekly_hours} of ${result.profile.hours} available hours/week · ${entry.credits} of ${result.profile.credits} available credits · ${result.catalog.university} (${result.catalog.academic_year}) · ${result.catalog.synthetic?'fictional catalog':'user-provided catalog'}. Course enrollment remains subject to university confirmation.`;
  $('planWeeks').innerHTML = entry.weeks.map(week=>`<article class="week-card"><span class="small-pill">Week ${week.week} · ${week.hours} h</span><h3>${esc(week.focus)}</h3><p>${esc(week.activity)}</p><ul>${week.course_blocks.map(c=>`<li>${esc(c.id)} · ${esc(c.title)} (${c.hours} h)</li>`).join('')}</ul></article>`).join('');
  if(scroll) $('planPanel').scrollIntoView({behavior:'smooth',block:'start'});
}

async function analyze(event) {
  event.preventDefault(); if(busy || !catalog) return;
  setBusy(true); notify('Local AI is comparing program and course descriptions. Eligibility rules are checking constraints…','busy');
  try {
    result = await request('/api/explorer/analyze',readProfile());
    $('inputPanel').hidden = true;
    $('resultPanel').hidden = false;
    renderProfile();
    renderPrograms();
    const first = result.programs.find(item=>item.courses.length);
    if(first) chooseProgram(first.program.id,false);
    else $('planPanel').hidden=true;
    const stats = result.stats;
    $('runStats').textContent = `${stats.seconds.toFixed(2)} s · ${stats.embedding_calls} semantic retrieval call · ${stats.chat_calls} bounded reflection/course selection calls · ${stats.prompt_tokens}/${stats.output_tokens} chat input/output tokens · ${stats.model_errors} fallback events · 0 paid requests.`;
    notify('Exploration complete. Review the assessment evidence, compare options and approve the path you prefer.');
    $('resultPanel').scrollIntoView({behavior:'smooth',block:'start'});
  } catch(error) { notify(error.message,'error'); }
  finally {setBusy(false);}
}

async function approvePlan(event) {
  event.preventDefault(); if(busy||!result||!selected) return;
  const form=new FormData(event.target);
  setBusy(true);
  try {
    approved=await request('/api/explorer/approve',{id:result.id,program_id:selected,rationale:form.get('rationale'),confirmed:form.get('confirmed')==='on'});
    $('approveForm').hidden=true;
    $('approvedPlan').hidden=false;
    $('approvedSummary').textContent=`${approved.program} · ${approved.courses.length} courses · ${approved.weekly_hours} hours/week. Your approved pathway connects to the pricing and unit-economics learning lab.`;
    $('continueLab').href=approved.lab_url;
    notify('Plan approved. Download the reviewed learning plan or continue to the founder pricing lab.');
  } catch(error) {notify(error.message,'error');}
  finally {setBusy(false);}
}

function downloadPlan() {
  if(!approved) return;
  const a=approved;
  const lines=[`# Learn2Decide — Approved exploration path`,``,`${a.program} · ${a.catalog.university} (${a.catalog.academic_year})`,`Catalog source: ${a.catalog.synthetic?'Fictional example':a.catalog.source_url}`,``, `Goal: ${a.goal}`,`Reason: ${a.rationale}`,``,`Proposed course IDs: ${a.courses.map(c=>c.id+' '+c.title).join(', ')}`,`Hours/week: ${a.weekly_hours}; Proposed credits: ${a.credits}`,``,`## Four-week exploration plan`,...a.weeks.map(w=>`- Week ${w.week} (${w.hours} h): ${w.focus}. ${w.activity} Courses: ${w.course_blocks.map(c=>c.id).join(', ')}.`),``,`Course selection is exploratory and final enrollment requires confirmation by the university.`,`The student approved this plan.`];
  const url=URL.createObjectURL(new Blob([lines.join('\n')+'\n'],{type:'text/markdown;charset=utf-8'})); const link=document.createElement('a');link.href=url;link.download='learn2decide-approved-learning-path.md';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}

$('example').addEventListener('click',fillExample);
$('profileForm').addEventListener('submit',analyze);
$('edit').addEventListener('click',()=>{clearResult();$('inputPanel').scrollIntoView({behavior:'smooth'});notify('Edit your answers, then analyze the updated profile.');});
$('programCards').addEventListener('click',event=>{const btn=event.target.closest('button[data-program]');if(btn&&!busy) chooseProgram(btn.dataset.program);});
$('approveForm').addEventListener('submit',approvePlan);
$('downloadPlan').addEventListener('click',downloadPlan);
$('catalogFile').addEventListener('change',async event=>{
  const file=event.target.files[0];if(!file)return;
  try{if(file.size>55000) throw new Error('Use a catalog under 55 KB.');setCatalog(JSON.parse(await file.text()));notify('Catalog loaded. The server checks its structure and course constraints during analysis.');}catch(error){notify(error.message,'error');}
  event.target.value='';
});

async function init(){
  setBusy(true);
  if(location.protocol==='file:'){notify('Start python3 server.py from the repository and open http://127.0.0.1:8095/explorer.html.','error');return;}
  try{sample=await request('/api/explorer');renderQuestions();setCatalog(sample.catalog);}catch(error){notify(error.message,'error');}finally{setBusy(false);}
  try { const state=await request('/api/health');$('health').className=`pill ${state.ready?'':'offline'}`;$('health').innerHTML=`<i></i>${state.ready?'Local models ready':'Local models unavailable'}`; }catch{$('health').className='pill offline';$('health').textContent='Server unavailable';}
}
init();
