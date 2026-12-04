#!/usr/bin/env python3
"""A page of questions with clips for the person, and their answers in a file. Works the same from any agent.

  python tools/ask-page.py <questions.json> [--port 8765] [--once]

The session writes questions.json, starts this, and gives the person the address it prints (or opens it in the
agent's own browser pane where there is one). Every answer is saved the moment it is given, to answers.json beside
questions.json. Nothing has to be copied, pasted or submitted. The session reads answers.json.
--once stops the server when every question has an answer.

questions.json:
  {"title": "...", "why": "one or two sentences: why you are being asked",
   "questions": [
     {"id": "1", "kind": "yes_no", "ask": "Would you accept this in the film, for what you asked?",
      "clips": [{"file": "clips/a.mp4"}], "note": true},
     {"id": "2", "kind": "ladder", "ask": "Where does this stop looking right?",
      "clips": [{"file": "clips/s0.mp4", "label": "1"}, {"file": "clips/s1.mp4", "label": "2"}, ...]},
     {"id": "3", "kind": "choice", "ask": "...", "options": ["only the right one", "both"], "assume": "both",
      "clips": [...]}]}

  yes_no   Yes / No, and with "note": true one short line for why
  ladder   the clips play side by side in order; the person clicks the first one that no longer looks right, or
           "All of these look right"
  choice   one of the options; "assume" is the answer the session will take if the person leaves it

Clip paths are relative to questions.json. Pictures (.png, .jpg) work in place of clips.

answers.json: {"<id>": {"answer": ..., "note": "...", "at": "<time>"}, ...}; a ladder's answer is the 1-based place
of the first clip that no longer looks right, or 0 for "all look right".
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
:root{--bg:#fbfaf7;--fg:#1c1b19;--mute:#6b675f;--line:#dcd8cf;--pick:#1f5fbf;--ok:#2e7d4f;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#171614;--fg:#eceae4;--mute:#a09b90;--line:#35322c;--pick:#7fb0ff;--ok:#6fc18f;--card:#1f1e1b}}
body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0;padding:24px max(16px,env(safe-area-inset-right)) 80px max(16px,env(safe-area-inset-left))}
main{max-width:1100px;margin:0 auto}h1{font-size:22px;margin:0 0 6px}.why{color:var(--mute);margin:0 0 28px;max-width:70ch}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:0 0 20px}
h2{font-size:17px;margin:0 0 12px;font-weight:600}.row{display:flex;flex-wrap:wrap;gap:12px}
.clip{flex:1 1 240px;min-width:0;max-width:560px;border:2px solid transparent;border-radius:8px;padding:4px}
.clip video,.clip img{width:100%;display:block;border-radius:5px;background:#000}
.clip .lab{font-size:13px;color:var(--mute);padding:4px 2px 0}
.ladder .clip{cursor:pointer}.clip.first{border-color:var(--pick)}.clip.out{opacity:.45}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
button{font:inherit;padding:8px 16px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--fg);cursor:pointer}
button.on{background:var(--pick);border-color:var(--pick);color:#fff}
input[type=text]{font:inherit;width:100%;box-sizing:border-box;margin-top:10px;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--fg)}
.saved{font-size:13px;color:var(--ok);margin-top:8px;min-height:1.3em}.hint{font-size:13px;color:var(--mute);margin-top:8px}
footer{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px;font-size:14px;color:var(--mute);text-align:center}
</style><main><h1>__TITLE__</h1><p class="why" id="why"></p><div id="qs"></div></main><footer id="foot"></footer>
<script>
const Q=__QUESTIONS__;let A=__ANSWERS__;
document.getElementById('why').textContent=Q.why||'';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function media(c){const u='/file/'+encodeURI(c.file);return /\.(png|jpe?g)$/i.test(c.file)?`<img src="${u}" alt="">`:`<video src="${u}" autoplay loop muted playsinline></video>`}
async function save(id,answer,note){A[id]={answer,note:note??(A[id]||{}).note??''};draw();
  try{const r=await fetch('/answer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,answer,note:A[id].note})});A[id].ok=r.ok}catch(e){A[id].ok=false}draw()}
function draw(){const box=document.getElementById('qs');const keep=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.note:null;
  box.innerHTML=Q.questions.map((q,n)=>{const a=A[q.id];let h=`<section><h2>${n+1}. ${esc(q.ask)}</h2>`;
    const clips=(q.clips||[]);
    if(q.kind==='ladder'){h+=`<div class="row ladder">`+clips.map((c,i)=>{const cls=a&&a.answer>0?(i+1===a.answer?'clip first':(i+1>a.answer?'clip out':'clip')):'clip';
        return `<div class="${cls}" onclick="save('${q.id}',${i+1})">${media(c)}<div class="lab">${esc(c.label||i+1)}</div></div>`}).join('')+`</div>
      <div class="hint">Click the first one that no longer looks right.</div>
      <div class="btns"><button class="${a&&a.answer===0?'on':''}" onclick="save('${q.id}',0)">All of these look right</button></div>`}
    else{h+=`<div class="row">`+clips.map((c,i)=>`<div class="clip">${media(c)}${c.label?`<div class="lab">${esc(c.label)}</div>`:''}</div>`).join('')+`</div><div class="btns">`;
      const opts=q.kind==='yes_no'?['Yes','No']:(q.options||[]);
      h+=opts.map(o=>`<button class="${a&&a.answer===o?'on':''}" onclick="save('${q.id}',${JSON.stringify(o).replace(/"/g,'&quot;')})">${esc(o)}</button>`).join('')+`</div>`;
      if(q.assume&&!a)h+=`<div class="hint">If you leave this, I will take: ${esc(q.assume)}</div>`;
      if(q.note)h+=`<input type="text" data-note="${q.id}" placeholder="A few words on why (optional)" value="${esc((a||{}).note||'')}" onchange="save('${q.id}',(A['${q.id}']||{}).answer??null,this.value)">`}
    h+=`<div class="saved">${a&&a.ok?'Saved':a&&a.ok===false?'Not saved: is the session still running?':''}</div></section>`;return h}).join('');
  if(keep){const el=box.querySelector(`[data-note="${keep}"]`);if(el)el.focus()}
  const done=Q.questions.filter(q=>A[q.id]&&A[q.id].answer!==null&&A[q.id].answer!==undefined).length;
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
            out.write_text(json.dumps(a, indent=1, ensure_ascii=False), encoding='utf-8')
            self.send(200, b'ok')
            if once and all(a.get(i, {}).get('answer') is not None for i in ids):
                import threading
                threading.Thread(target=server.shutdown, daemon=True).start()

    server = ThreadingHTTPServer(('127.0.0.1', port), H)
    print(f'questions for the person: http://localhost:{port}   (answers: {out})', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    done = answers()
    print(f"{sum(1 for i in ids if done.get(i, {}).get('answer') is not None)} of {len(ids)} answered")


if __name__ == '__main__':
    main()
