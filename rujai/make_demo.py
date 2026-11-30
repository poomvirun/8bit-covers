# Builds a free demo of public/index.html for previews: /api calls are answered in the page with sample data, no AI.
import re,sys
src=open('public/index.html').read()
head=re.search(r'<head>(.*?)</head>',src,re.S).group(1)
body=re.search(r'<body>(.*?)</body>',src,re.S).group(1)
head=re.sub(r'<meta charset[^>]*>|<meta name="viewport"[^>]*>','',head)
head=head.replace('<title>8BIT สนิทใจ</title>','<title>8BIT สนิทใจ (ตัวอย่าง)</title>')
bank=open('api/_lib/bank.js').read().replace('export const ','const ').replace('export function ','function ')
mock=r'''<script>
// DEMO MODE: no AI, no server. Same question bank as the real site; the summary is a fixed sample.
(function(){
/*BANK*/
const D={games:{}};
const json=(o,s)=>new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});
const real=window.fetch.bind(window);
const tok=()=>Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);
const qs=g=>g.qs.map(id=>{const q=qById(id);return {id,kind:q.kind,cat:q.cat||'',q:q.q,opts:q.opts||null}});
const forPartner=x=>({a:Object.fromEntries(Object.entries(x.a).map(([id,v])=>[id,x.hide.includes(id)?null:v])),hide:x.hide});
window.DEMO=D;
window.fetch=async(url,opt)=>{
  const u=new URL(url,location.href);if(!u.pathname.startsWith('/api/'))return real(url,opt);
  const b=opt&&opt.body?JSON.parse(opt.body):{};
  if(u.pathname==='/api/config')return json({needPass:false,ready:true});
  await new Promise(r=>setTimeout(r,250));
  if(b.action==='create'){const code='DEMO'+String(Math.floor(Math.random()*90)+10);
    D.games[code]={names:{a:b.nameA,b:b.nameB},qs:pickSet(),keyA:tok(),keyB:null,claim:tok(),info:{},seen:{}};return json({code,key:D.games[code].keyA,claim:D.games[code].claim})}
  const g=D.games[b.code];if(!g)return json({error:'not_found'},404);
  if(b.action==='claim'){if(g.keyB||b.claim!==g.claim)return json({error:'used'},409);g.keyB=tok();return json({key:g.keyB})}
  const role=b.key===g.keyA?'a':g.keyB&&b.key===g.keyB?'b':null;if(!role)return json({error:'key'},403);
  const other=role==='a'?'b':'a',both=!!(g.info.a&&g.info.b);
  const S={headline:'ตัวอย่างสรุป: คู่นี้ชอบอยู่ใกล้ๆ กันเหมือนกัน แค่วิธีอ้อนต่างกันนิดหน่อย',same:['เวลาเหนื่อย ทั้งคู่อยากได้กอดมากกว่าคำปลอบ','วันหยุดในฝันของทั้งคู่คือได้อยู่ด้วยกันแบบไม่ต้องรีบ'],talk:[{topic:'ตอนงอน คนหนึ่งอยากให้ง้อทันที อีกคนอยากเงียบก่อน',ask:'ถ้าเรางอน อยากให้อีกคนทำอะไรเป็นอย่างแรก'},{topic:'เรื่องเงิน คนหนึ่งชอบวางแผน อีกคนชอบใช้ตามใจ',ask:'ทริปหน้าอยากตั้งงบด้วยกันไหม'}],ideas:['เดตหน้าลองคาเฟ่ใหม่ แล้วกลับมาดูซีรีส์ต่อที่ห้อง ได้ทั้งสองแบบ','ตั้งคำว่า "ขอกอด" ไว้ใช้ตอนเหนื่อย ไม่ต้องอธิบายอะไรเพิ่ม']};
  if(b.action==='status'&&b.stage)g.seen[role]={stage:b.stage,at:Date.now()};
  const on=x=>x&&Date.now()-x.at<15000?{stage:x.stage}:{};
  if(b.action==='status')return json({role,names:g.names,claimed:!!g.keyB,questions:qs(g),info:{a:!!g.info.a,b:!!g.info.b},mine:g.info[role]||null,
    answers:both?{[role]:g.info[role],[other]:forPartner(g.info[other])}:null,summary:both?S:null,live:{a:on(g.seen.a),b:on(g.seen.b)}});
  if(b.action==='relink'){if(g.info.b)return json({error:'b_done'},409);g.keyB=null;g.claim=tok();return json({claim:g.claim})}
  if(b.action==='info'){if(both)return json({error:'locked'},409);g.info[role]={a:b.a,hide:(b.hide||[]).filter(id=>g.qs.includes(id))};return json({ok:true})}
  if(b.action==='summary')return json({summary:S});
  return json({error:'x'},404)};
})();
</script>
<div style="background:#E82A2A;color:#fff;text-align:center;font:600 14px Kanit,sans-serif;padding:6px">เวอร์ชันตัวอย่าง: บทสรุปเป็นตัวอย่าง ไม่ได้สรุปจากคำตอบจริง</div>
'''.replace('/*BANK*/',bank)
# demo helper: let one person also answer as the partner (button under step 5 while waiting)
mock=mock.replace('})();\n</script>',"""window.demoHook=()=>{};
addEventListener('load',()=>{const b=document.createElement('button');b.id='demo-sw';b.style.cssText='position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:99;background:#F0BA3C;color:#0C0E1A;border:0;border-radius:999px;padding:8px 14px;font:600 13px Mitr,sans-serif;box-shadow:0 0 0 3px #0C0E1A';
 b.textContent='(ตัวอย่าง) สลับเป็นอีกคน';b.onclick=()=>{if(!R||!code)return;const g=DEMO.games[code];if(!g)return;
 if(R.role==='a'){if(!g.keyB)g.keyB='demoB';store.set('k-'+code,g.keyB)}else store.set('k-'+code,g.keyA);R=null;home()};document.body.appendChild(b)});
})();
</script>""",1)
body=body.replace('href="/privacy.html"','href="#"')
out=head+mock+body
open(sys.argv[1],'w').write(out)
