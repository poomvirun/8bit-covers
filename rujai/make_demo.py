# Builds a free demo of public/index.html for previews: /api calls are answered in the page with sample data, no AI.
import re,sys
src=open('public/index.html').read()
head=re.search(r'<head>(.*?)</head>',src,re.S).group(1)
body=re.search(r'<body>(.*?)</body>',src,re.S).group(1)
head=re.sub(r'<meta charset[^>]*>|<meta name="viewport"[^>]*>','',head)
head=head.replace('<title>Better Together</title>','<title>Better Together (ตัวอย่าง)</title>')
bank=open('api/_lib/bank.js').read().replace('export const ','const ').replace('export function ','function ')
mock=r'''<script>
// DEMO MODE: no AI, no server. Same question bank as the real site; the summary is a fixed sample.
(function(){
/*BANK*/
const D={games:{}};
const json=(o,s)=>new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});
const real=window.fetch.bind(window);
const tok=()=>Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);
const qs=g=>g.qs.map(id=>{const q=qById(id);return {id,type:q.type,cat:q.category,catName:CATEGORIES[q.category],q:q.q,opts:q.opts||null,placeholder:q.placeholder||'',max:q.max||300}});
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
  if(b.action==='claim'){if(b.claim!==g.claim)return json({error:'used'},403);if(!g.keyB)g.keyB=tok();return json({key:g.keyB})}
  const role=b.key===g.keyA?'a':g.keyB&&b.key===g.keyB?'b':null;if(!role)return json({error:'key'},403);
  const other=role==='a'?'b':'a',both=!!(g.info.a&&g.info.b);
  const S={v:3,
   overview:{icon:'heart',headline:'คู่ที่ดูแลกัน\nผ่านของกินเสมอ',paras:['ความรักของสองคนนี้ซ่อนอยู่ใน**เรื่องเล็กๆ ที่ทำให้กัน** มากกว่าคำหวาน','รถที่มารับตอนดึก กับจานข้าวที่ไม่มีผักสักชิ้น คือวิธีบอกรักแบบของเขา'],refs:[]},
   same:[{icon:'bowl',headline:'ความทรงจำที่ยิ้มได้\nมีของกินทุกครั้ง',paras:['คืนที่บอสขับรถมารับตอนตีสอง พร้อม**ข้าวมันไก่ที่ซื้อไว้ให้** คือคืนที่พิเศษที่สุดของมิ้นท์','ส่วน**หมูกระทะคืนฝนตก** กับเสียงหัวเราะคืนนั้น ถูกใจบอสสุดๆ','และทุกครั้งที่บอสเขี่ยผักออกก่อนยื่นจาน มิ้นท์ก็**จำได้เสมอ**'],refs:[]},
    {icon:'house',headline:'วันว่างของเรา\nอยากอยู่บ้านด้วยกัน',paras:['วันหยุดที่ดีที่สุดของทั้งคู่ คือได้**นอนดูซีรีส์ด้วยกันที่บ้าน**','ขนมสักถุงกับผ้าห่มผืนเดียว ก็อุ่นพอแล้ว ไม่ต้องไปไหนไกล'],refs:[]}],
   differ:[{icon:'talk',headline:'ตอนไม่เข้าใจกัน\nจังหวะไม่เท่ากัน',paras:['คืนที่มีเรื่องค้างใจ มิ้นท์อยาก**คุยให้จบก่อนนอน**','บางคืนบอสขอเงียบสักพัก ก่อนกลับมาคุย ด้วยใจที่เย็นลง','ถ้าสัญญากันว่าเงียบได้ แต่กลับมาคุยภายในวันเดียว ทั้งคู่ก็สบายใจ'],refs:[]},
    {icon:'phone',headline:'วันที่ไม่ได้เจอ\nอยากคุยไม่เท่ากัน',paras:['วันที่ไม่ได้เจอกัน ข้อความ**ทักกันระหว่างวัน** ทำให้มิ้นท์ยิ้มได้ทั้งวัน','ส่วนบอสรอเวลาโทรยาวๆ ก่อนนอน ที่ได้ยินเสียงกันจริงๆ','สองแบบนี้ไปด้วยกันได้ ถ้ารู้ว่าอีกคนกำลังรออะไร'],refs:[]}],
   unknown:[{icon:'gift',headline:'สิ่งที่บอสทำให้\nมิ้นท์เห็นทุกอย่าง',paras:['บอสอาจคิดว่าตัวเอง**ไม่ค่อยโรแมนติก**','แต่ทุกเรื่องเล็กๆ ที่บอสทำโดยไม่ต้องพูด มิ้นท์**เก็บไว้ในใจหมดเลย**'],refs:[]}],
   try_together:[{icon:'tent',headline:'กลับไปทะเล\nที่ไปครั้งแรก',paras:['ทะเลครั้งแรกยังเป็น**ความทรงจำที่ทั้งคู่พูดถึง**เหมือนกัน','วันหยุดยาวครั้งหน้า ลองกลับไปที่เดิม แล้วกิน**หมูกระทะร้านเดิม**อีกสักรอบ'],refs:[]},
    {icon:'letter',headline:'เขียนขอบคุณ\nเรื่องเล็กๆ ให้กัน',paras:['มีหลายเรื่องที่อยากขอบคุณกัน แต่**ยังไม่เคยพูดออกมา**','สัปดาห์นี้ลองส่งข้อความสั้นๆ วันละเรื่อง ให้อีกคนได้รู้ว่า**เราเห็นนะ**'],refs:[]}],
   analysis_metadata:{data_quality:'enough',limits:''}};
  if(b.action==='status'&&b.stage)g.seen[role]={stage:b.stage,at:Date.now()};
  if(b.action==='status'&&Number.isInteger(b.n))(g.prog=g.prog||{})[role]=b.n;
  const cnt=x=>g.info[x]?g.qs.length:((g.prog||{})[x]||0);
  const on=x=>x&&Date.now()-x.at<15000?{stage:x.stage}:{};
  if(b.action==='status')return json({role,names:g.names,claimed:!!g.keyB,questions:qs(g),info:{a:!!g.info.a,b:!!g.info.b},mine:g.info[role]||null,
    answers:both?{[role]:g.info[role],[other]:forPartner(g.info[other])}:null,summary:both?S:null,live:{a:on(g.seen.a),b:on(g.seen.b)},progress:{a:cnt('a'),b:cnt('b'),total:g.qs.length}});
  if(b.action==='relink'){if(g.info.b)return json({error:'b_done'},409);g.keyB=null;g.claim=tok();return json({claim:g.claim})}
  if(b.action==='info'){if(both)return json({error:'locked'},409);if(!b.consent||g.qs.some(id=>b.a[id]===undefined||b.a[id]===''))return json({error:'missing'},400);g.info[role]={a:b.a,hide:(b.hide||[]).filter(id=>g.qs.includes(id))};return json({ok:true})}
  if(b.action==='summary'){await new Promise(r=>setTimeout(r,1500));return json({summary:S})}
  return json({error:'x'},404)};
})();
</script>
<div style="background:#E82A2A;color:#fff;text-align:center;font:600 14px Kanit,sans-serif;padding:6px">เวอร์ชันตัวอย่าง: บทวิเคราะห์เป็นข้อความตัวอย่าง ไม่ได้คิดจากคำตอบจริง</div>
'''.replace('/*BANK*/',bank)
# demo helper: let one person also answer as the partner (button under step 5 while waiting)
mock=mock.replace('})();\n</script>',"""window.demoHook=()=>{};
addEventListener('load',()=>{const b=document.createElement('button');b.id='demo-sw';b.style.cssText='position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:99;background:#F0BA3C;color:#0C0E1A;border:0;border-radius:999px;padding:8px 14px;font:600 13px Mitr,sans-serif;box-shadow:0 0 0 3px #0C0E1A';
 b.textContent='(ตัวอย่าง) สลับเป็นอีกคน';b.onclick=()=>{if(!R||!code)return;const g=DEMO.games[code];if(!g)return;
 if(R.role==='a'){if(!g.keyB)g.keyB='demoB';store.set('k-'+code,g.keyB)}else store.set('k-'+code,g.keyA);R=null;resetDraft();openGame(code)};document.body.appendChild(b)});
})();
</script>""",1)
body=body.replace('href="/privacy.html"','href="#"')
out=head+mock+body
open(sys.argv[1],'w').write(out)
