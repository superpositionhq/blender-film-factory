#!/usr/bin/env python3
"""A page of questions with clips for the person, and their answers in a file. Works the same from any agent.

  python tools/ask-page.py <questions.json> [--port 8765] [--once]

The session writes questions.json, starts this, and gives the person the address it prints (or opens it in the
agent's own browser pane where there is one). Every answer is saved the moment it is given, to answers.json beside
questions.json. Nothing has to be copied, pasted or submitted. The session reads answers.json.
--once stops the server when every question has an answer.

questions.json:
  {"title": "...", "why": "one or two sentences: why you are being asked",
   "context": [{"label": "This is what the other AI will be given", "text": "the brief, as plain text"}],
               optional blocks of text shown under "why" and above the questions, for the person to read; nothing
               is asked about them (use this for the brief; never render text as a picture)
   "questions": [
     {"id": "1", "kind": "yes_no", "ask": "Does this look right to you?",
      "clips": [{"file": "clips/a.mp4"}], "note": true},
     {"id": "2", "kind": "ladder", "ask": "A few flames get taller from left to right. Which of these look right?",
      "clips": [{"file": "clips/s0.mp4", "label": "1"}, {"file": "clips/s1.mp4", "label": "2"}, ...]},
     {"id": "3", "kind": "choice", "ask": "...", "options": ["only the right one", "both"], "assume": "both",
      "clips": [...]}]}

  yes_no   Yes / No, and with "note": true one short line for why. With "compare": {"file": "clips/film.mp4",
           "label": "The film's version"} a No opens a second part: that clip is shown beside the one turned down,
           labelled, quotes back what the person said is wrong and asks, on that same point, what the film's version
           gets right (saved as "right"). It asks only once they have said what is wrong. With --once the page
           stays open after a No until that line is given. The compare
           clip stays hidden until the person has said No, so a page of unmarked clips stays unmarked while they
           judge. Give "compare" on every clip that is not the film's own.
           With "close": true a second pair of buttons follows the answer: after Yes, "Clearly yes" or "Yes, but
           only just"; after No, "Clearly not" or "Close, but not quite". Saved as "close": "clear" | "close". The
           question is not complete until it is given.
  ladder   the clips play side by side in order, each with its own two buttons, "Looks right" and "Doesn't look
           right". The person answers each clip for itself, so no click has to be read as "this one and the ones
           after it". Under the row the page says in words what it has recorded. "They all look right" answers the
           whole row at once. "right" and "wrong" in the question replace the two button texts
           (for example "right": "Fine", "wrong": "Too tall").
  choice   one of the options; "assume" is the answer the session will take if the person leaves it
  cutoff   a row of versions in order, one thing changing along it, shown in ONE player with a slider, so the
           person flips between steps in place and picks where the thing becomes good enough (or stops being).
           {"id": "R03", "kind": "cutoff",
            "changes": "Going from left to right, the steam comes from nearer the open part of the gap.",
            "ask": "Which is the first one where the steam comes from the open part of the gap, as it should?",
            "ends": ["furthest from the opening", "at the opening"], "pick": "first", "film": 4,
            "clips": [{"file": "clips/s1.png"}, ...]}
           "changes" says what changes and in which direction; "ends" names the two ends in the person's words;
           "pick" is "first" (the first step that has it; the default) or "last" (the last step that still has
           it); "film" is the 0-based place of the film's version in the row, marked on the slider with a
           button that jumps to it and back. Stills flip instantly; clips keep their place in time when
           flipped. Besides a step the person can say "None of them", "All of them" or "I can't see a
           difference along this row" (saved as "none", "all", "cannot_tell"; a step is saved as its 1-based
           place). "all" and "none" mean the row did not reach its cut-off: extend it and ask again; no pass mark is
           set from them. A thing with two bounds is two cutoff questions, one for each direction.

Clip paths are relative to questions.json. Pictures (.png, .jpg) work in place of clips.

answers.json: {"<id>": {"answer": ..., "note": "...", "right": "...", "at": "<time>"}, ...}; "note" is what the person
found wrong, "right" what they said the film's version gets right on that point. A ladder also has "marks", one per clip
in order ("yes", "no" or null while unanswered). Its "answer" stays null until every clip is marked; then it is the
1-based place of the first clip marked "no", or 0 when all are "yes". Read "marks" too: a "yes" after a "no" means
the steps do not get steadily worse to the person's eye, and the ladder or the reading behind it is wrong.
"""
import json
import mimetypes
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = r'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#fbfaf7;--fg:#1c1b19;--mute:#6b675f;--line:#dcd8cf;--pick:#1f5fbf;--ok:#2e7d4f;--bad:#b3402e;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#171614;--fg:#eceae4;--mute:#a09b90;--line:#35322c;--pick:#7fb0ff;--ok:#6fc18f;--bad:#e2806c;--card:#1f1e1b}}
body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0;padding:24px max(16px,env(safe-area-inset-right)) 80px max(16px,env(safe-area-inset-left))}
main{max-width:1100px;margin:0 auto}h1{font-size:22px;margin:0 0 6px}.why{color:var(--mute);margin:0 0 28px;max-width:70ch}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:0 0 20px}
h2{font-size:17px;margin:0 0 12px;font-weight:600}.row{display:flex;flex-wrap:wrap;gap:12px}
.clip{flex:1 1 240px;min-width:0;max-width:560px;border:2px solid transparent;border-radius:8px;padding:4px}
.clip video,.clip img{width:100%;display:block;border-radius:5px;background:#000}
.clip .lab{font-size:13px;color:var(--mute);padding:4px 2px 0}
.clip.yes{border-color:var(--ok)}.clip.no{border-color:var(--bad)}.clip .btns{margin-top:6px}.clip button{flex:1 1 auto;padding:6px 10px;font-size:14px}
button.on.yes{background:var(--ok);border-color:var(--ok)}button.on.no{background:var(--bad);border-color:var(--bad)}.said{margin-top:12px;font-weight:600}
.cmp{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start;margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}.cmp .clip{flex:0 1 360px}.cmpq{flex:1 1 260px;min-width:0;font-weight:600}.cmpq input{font-weight:400}.cmpq q{font-weight:400;font-style:italic}.cmpq div+div{margin-top:8px}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
button{font:inherit;padding:8px 16px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--fg);cursor:pointer}
button.on{background:var(--pick);border-color:var(--pick);color:#fff}
input[type=text]{font:inherit;width:100%;box-sizing:border-box;margin-top:10px;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--fg)}
.cut .stage{position:relative;max-width:820px}.cut .stage>*{width:100%;display:none;border-radius:6px;background:#000}.cut .stage>.cur{display:block}
.cut .ends{display:flex;justify-content:space-between;gap:12px;font-size:13px;color:var(--mute);max-width:820px;margin-top:8px}
.cut input[type=range]{width:100%;max-width:820px;margin:6px 0 0;accent-color:var(--pick)}
.cut .ticks{display:flex;justify-content:space-between;max-width:820px;font-size:12px;color:var(--mute)}.cut .ticks span{flex:1;text-align:center;cursor:pointer;padding:2px 0;border-radius:4px}
.cut .ticks span.cur{color:var(--fg);font-weight:700}.cut .ticks span.film{text-decoration:underline}.cut .ticks span.picked{background:var(--pick);color:#fff}
.cut .chg{color:var(--mute);margin:-6px 0 10px}
.ctx{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--pick);border-radius:10px;padding:14px 18px;margin:0 0 20px}
.ctx .lab{font-size:13px;color:var(--mute);margin:0 0 6px}.ctx .txt{white-space:pre-wrap;max-width:78ch}
.saved{font-size:13px;color:var(--ok);margin-top:8px;min-height:1.3em}.hint{font-size:13px;color:var(--mute);margin-top:8px}
footer{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px;font-size:14px;color:var(--mute);text-align:center}
</style><main><h1>__TITLE__</h1><p class="why" id="why"></p><div id="ctx"></div><div id="qs"></div></main><footer id="foot"></footer>
<script>
const Q=__QUESTIONS__;let A=__ANSWERS__;
document.getElementById('why').textContent=Q.why||'';
document.getElementById('ctx').innerHTML=(Q.context||[]).map(c=>`<div class="ctx"><div class="lab">${String(c.label||'').replace(/[&<>]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[x]))}</div><div class="txt">${String(c.text||'').replace(/[&<>]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[x]))}</div></div>`).join('');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function media(c){const u='/file/'+encodeURI(c.file);return /\.(png|jpe?g)$/i.test(c.file)?`<img src="${u}" alt="">`:`<video src="${u}" autoplay loop muted playsinline></video>`}
async function save(id,answer,note,marks,right,close){const p=A[id]||{};const cl=close!==undefined?close:(p.answer===answer?p.close:undefined);
  A[id]={answer,note:note??p.note??'',right:right??p.right??''};if(cl)A[id].close=cl;if(marks)A[id].marks=marks;draw();
  try{const r=await fetch('/answer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,answer,note:A[id].note,right:A[id].right,marks:marks||null,close:cl||null})});A[id].ok=r.ok}catch(e){A[id].ok=false}draw()}
const byId=id=>Q.questions.find(q=>q.id===id);
function marksOf(q){const a=A[q.id]||{},n=(q.clips||[]).length;if(Array.isArray(a.marks)&&a.marks.length===n)return a.marks.slice();
  if(typeof a.answer==='number')return Array.from({length:n},(_,i)=>a.answer===0||i+1<a.answer?'yes':'no');return Array(n).fill(null)}
function ladderAnswer(m){if(m.some(x=>!x))return null;const i=m.indexOf('no');return i<0?0:i+1}
function mark(id,i,v){const m=marksOf(byId(id));m[i]=v;save(id,ladderAnswer(m),undefined,m)}
function markAll(id){const m=marksOf(byId(id)).map(()=>'yes');save(id,0,undefined,m)}
function list(xs){return xs.length<2?xs.join(''):xs.slice(0,-1).join(', ')+' and '+xs[xs.length-1]}
function said(q,m){const lab=i=>String((q.clips[i]||{}).label||i+1),y=[],n=[],u=[];m.forEach((x,i)=>(x==='yes'?y:x==='no'?n:u).push(lab(i)));
  if(!y.length&&!n.length)return 'Nothing recorded yet. Answer under each clip.';
  let t='Recorded: '+[y.length?list(y)+(y.length>1?' look':' looks')+' right':'',n.length?list(n)+(n.length>1?" don't":" doesn't")+' look right':''].filter(Boolean).join('; ')+'.';
  if(u.length)t+=' Still to answer: '+list(u)+'.';return t}
const CUR={},BACK={};
function cutShow(id,i){const q=byId(id),n=q.clips.length;i=Math.max(0,Math.min(n-1,+i));const sec=document.getElementById('cut-'+id);if(!sec){CUR[id]=i;return}
  const els=sec.querySelectorAll('.stage>*'),old=els[CUR[id]??0],now=els[i];
  if(old&&now&&old!==now&&old.tagName==='VIDEO'&&now.tagName==='VIDEO'){try{now.currentTime=old.currentTime}catch(e){}now.play().catch(()=>{})}
  els.forEach((e,k)=>e.classList.toggle('cur',k===i));CUR[id]=i;sec.querySelector('input[type=range]').value=i;
  sec.querySelectorAll('.ticks span').forEach((e,k)=>e.classList.toggle('cur',k===i));
  const b=sec.querySelector('[data-pick]');if(b)b.textContent=pickLabel(q,i)}
function stepName(q,i){return String((q.clips[i]||{}).label||('Step '+(i+1)))}
function pickLabel(q,i){return stepName(q,i)+(q.pick==='last'?' is the last one':' is the first one')}
function cutFilm(id){const q=byId(id);if(CUR[id]===q.film&&BACK[id]!==undefined){cutShow(id,BACK[id])}else{BACK[id]=CUR[id]??0;cutShow(id,q.film)}}
function cutSaid(q,a){if(!a||a.answer===null||a.answer===undefined)return 'Nothing recorded yet. Move the slider, then say which one.';
  const v=a.answer,last=q.pick==='last';
  if(v==='none')return 'Recorded: none of them. The row will be taken further the other way and shown again.';
  if(v==='all')return 'Recorded: all of them are fine. The row did not go far enough: it will be extended until one is not, and shown again.';
  if(v==='cannot_tell')return "Recorded: you can't see a difference along this row. It will be rebuilt or dropped, not guessed.";
  const i=v-1,n=q.clips.length,rest=last?(i<n-1?' Everything after it is too far.':''):(i>0?' Everything before it is not there yet.':'');
  return 'Recorded: '+stepName(q,i)+(last?' is the last one that still has it.':' is the first one that has it.')+rest}
function draw(){const box=document.getElementById('qs');const keep=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.note:null;
  box.innerHTML=Q.questions.map((q,n)=>{const a=A[q.id];let h=`<section><h2>${n+1}. ${esc(q.ask)}</h2>`;
    const clips=(q.clips||[]);
    if(q.kind==='cutoff'){const n=clips.length,cur=Math.max(0,Math.min(n-1,CUR[q.id]??(typeof(a||{}).answer==='number'?a.answer-1:0)));CUR[q.id]=cur;
      const picked=typeof(a||{}).answer==='number'?a.answer-1:-1,E=q.ends||['',''];
      h=`<section class="cut" id="cut-${q.id}"><h2>${n+1}. ${esc(q.ask)}</h2>`.replace(`${n+1}. `,`${Q.questions.indexOf(q)+1}. `)+(q.changes?`<div class="chg">${esc(q.changes)}</div>`:'');
      h+=`<div class="stage">`+clips.map((c,i)=>media(c).replace(/^<(img|video)/,`<$1 class="${i===cur?'cur':''}"`)).join('')+`</div>
      <input type="range" min="0" max="${n-1}" step="1" value="${cur}" oninput="cutShow('${q.id}',this.value)" aria-label="step">
      <div class="ticks">`+clips.map((c,i)=>`<span class="${i===cur?'cur ':''}${i===q.film?'film ':''}${i===picked?'picked':''}" onclick="cutShow('${q.id}',${i})">${esc(c.label||i+1)}${i===q.film?' (film)':''}</span>`).join('')+`</div>
      <div class="ends"><span>${esc(E[0])}</span><span>${esc(E[1])}</span></div>
      <div class="btns"><button class="on" data-pick onclick="save('${q.id}',CUR['${q.id}']+1)">${esc(pickLabel(q,cur))}</button>`+
      (typeof q.film==='number'?`<button onclick="cutFilm('${q.id}')">Film's version / back</button>`:'')+
      [['none','None of them'],['all','All of them'],['cannot_tell',"I can't see a difference along this row"]].map(([v,t])=>`<button class="${(a||{}).answer===v?'on':''}" onclick="save('${q.id}','${v}')">${t}</button>`).join('')+`</div>
      <div class="said">${esc(cutSaid(q,a))}</div>
      <input type="text" data-note="${q.id}" placeholder="Anything to add (optional)" value="${esc((a||{}).note||'')}" onchange="save('${q.id}',(A['${q.id}']||{}).answer??null,this.value)">`}
    else if(q.kind==='ladder'){const m=marksOf(q),R=q.right||'Looks right',W=q.wrong||"Doesn't look right";
      h+=`<div class="row ladder">`+clips.map((c,i)=>`<div class="clip ${m[i]||''}">${media(c)}<div class="lab">${esc(c.label||i+1)}</div>
        <div class="btns"><button class="${m[i]==='yes'?'on yes':''}" onclick="mark('${q.id}',${i},'yes')">${esc(R)}</button><button class="${m[i]==='no'?'on no':''}" onclick="mark('${q.id}',${i},'no')">${esc(W)}</button></div></div>`).join('')+`</div>
      <div class="btns"><button onclick="markAll('${q.id}')">They all look right</button></div>
      <div class="said">${esc(said(q,m))}</div>`}
    else{h+=`<div class="row">`+clips.map((c,i)=>`<div class="clip">${media(c)}${c.label?`<div class="lab">${esc(c.label)}</div>`:''}</div>`).join('')+`</div><div class="btns">`;
      const opts=q.kind==='yes_no'?['Yes','No']:(q.options||[]);
      h+=opts.map(o=>`<button class="${a&&a.answer===o?'on':''}" onclick="save('${q.id}',${JSON.stringify(o).replace(/"/g,'&quot;')})">${esc(o)}</button>`).join('')+`</div>`;
      if(q.assume&&!a)h+=`<div class="hint">If you leave this, I will take: ${esc(q.assume)}</div>`;
      const no=q.kind==='yes_no'&&a&&a.answer==='No';
      if(q.kind==='yes_no'&&q.close&&a&&(a.answer==='Yes'||a.answer==='No')){const L=a.answer==='Yes'?['Clearly yes','Yes, but only just']:['Clearly not','Close, but not quite'];
        h+=`<div class="hint">How clear is that?</div><div class="btns">`+['clear','close'].map((v,i)=>`<button class="${a.close===v?'on':''}" onclick="save('${q.id}','${a.answer}',undefined,undefined,undefined,'${v}')">${L[i]}</button>`).join('')+`</div>`}
      if(q.note)h+=`<input type="text" data-note="${q.id}" placeholder="${no?'What looks wrong? A few words':'A few words on why (optional)'}" value="${esc((a||{}).note||'')}" onchange="save('${q.id}',(A['${q.id}']||{}).answer??null,this.value)">`;
      if(no&&q.compare){const said=((a||{}).note||'').trim(),L=q.compare.label||"The film's version";
        h+=`<div class="cmp"><div class="clip">${media(q.compare)}<div class="lab">${esc(L)}</div></div><div class="cmpq">`+
        (said?`<div>You said this is wrong with the other one: <q>${esc(said)}</q></div><div>On that same point, what does ${esc(L.charAt(0).toLowerCase()+L.slice(1))} get right?</div>
          <input type="text" data-note="r${q.id}" placeholder="On that point, the film's version..." value="${esc((a||{}).right||'')}" onchange="save('${q.id}','No',undefined,undefined,this.value)">`
         :`<div>First say above, in a few words, what looks wrong with the other one. Then this asks what ${esc(L.charAt(0).toLowerCase()+L.slice(1))} gets right on that same point.</div>`)+`</div></div>`}}
    h+=`<div class="saved">${a&&a.ok?'Saved':a&&a.ok===false?'Not saved: is the session still running?':''}</div></section>`;return h}).join('');
  if(keep){const el=box.querySelector(`[data-note="${keep}"]`);if(el)el.focus()}
  const done=Q.questions.filter(q=>{const a=A[q.id];return a&&a.answer!==null&&a.answer!==undefined&&!(q.kind==='yes_no'&&q.compare&&a.answer==='No'&&!(a.right||'').trim())&&!(q.kind==='yes_no'&&q.close&&!a.close)}).length;
  document.getElementById('foot').textContent=done===Q.questions.length?'All answered and saved. You can close this page.':`${done} of ${Q.questions.length} answered. Each answer is saved as you give it.`}
for(const k in A)A[k].ok=true;draw();
</script>'''


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith('-'):
        sys.exit(__doc__)
    spec_path = Path(args[0]).resolve()
    port = int(args[args.index('--port') + 1]) if '--port' in args else 8765
    once = '--once' in args
    root = spec_path.parent
    out = root / 'answers.json'
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    ids = [q['id'] for q in spec['questions']]

    def answers():
        return json.loads(out.read_text(encoding='utf-8')) if out.is_file() else {}

    def complete(q, a):
        """Answered in full: a No on a clip with a "compare" also needs what the film's version gets right."""
        if a.get('answer') is None:
            return False
        if q.get('kind') == 'yes_no' and q.get('close') and a.get('close') not in ('clear', 'close'):
            return False
        return not (q.get('kind') == 'yes_no' and q.get('compare') and a['answer'] == 'No' and not (a.get('right') or '').strip())

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, kind='text/plain'):
            self.send_response(code)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ('/', '/index.html'):
                page = (PAGE.replace('__TITLE__', spec.get('title', 'Questions').replace('<', '&lt;'))
                        .replace('__QUESTIONS__', json.dumps(spec).replace('<', '\\u003c'))
                        .replace('__ANSWERS__', json.dumps(answers()).replace('<', '\\u003c')))
                return self.send(200, page.encode('utf-8'), 'text/html; charset=utf-8')
            if self.path.startswith('/file/'):
                from urllib.parse import unquote
                f = (root / unquote(self.path[6:])).resolve()
                if root in f.parents and f.is_file():
                    return self.send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or 'application/octet-stream')
            self.send(404, b'not found')

        def do_POST(self):
            if self.path != '/answer':
                return self.send(404, b'not found')
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0)) or 0) or b'{}')
            if body.get('id') not in ids:
                return self.send(400, b'unknown question')
            a = answers()
            a[body['id']] = dict(answer=body.get('answer'), note=str(body.get('note') or '')[:500],
                                 at=time.strftime('%Y-%m-%dT%H:%M:%S'))
            if isinstance(body.get('right'), str) and body['right'].strip():
                a[body['id']]['right'] = body['right'][:500]
            if body.get('close') in ('clear', 'close'):
                a[body['id']]['close'] = body['close']
            if isinstance(body.get('marks'), list):
                a[body['id']]['marks'] = [m if m in ('yes', 'no') else None for m in body['marks']][:64]
            out.write_text(json.dumps(a, indent=1, ensure_ascii=False), encoding='utf-8')
            self.send(200, b'ok')
            if once and all(complete(q, a.get(q['id'], {})) for q in spec['questions']):
                import threading
                threading.Thread(target=server.shutdown, daemon=True).start()

    server = ThreadingHTTPServer(('127.0.0.1', port), H)
    print(f'questions for the person: http://localhost:{port}   (answers: {out})', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    done = answers()
    print(f"{sum(1 for q in spec['questions'] if complete(q, done.get(q['id'], {})))} of {len(ids)} answered")


if __name__ == '__main__':
    main()
