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
window.DEMO=D;window.DB={pickSet,qById};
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
  const pg=(h,ps)=>({headline:h,paras:ps,refs:[]});
  const S={v:4,
   overview:[pg('คู่ที่ดูแลกัน\nผ่านของกินเสมอ',['ความรักของสองคนนี้\nซ่อนอยู่ใน**เรื่องเล็กๆ ที่ทำให้กัน**\nมากกว่าคำหวาน','บอสขับรถมารับมิ้นท์ตอนดึก\nส่วนมิ้นท์จำได้เสมอ\nว่าบอสไม่กินผัก'])],
   relation:[pg('วันว่างของเรา\nอยากอยู่บ้านด้วยกัน',['วันหยุดที่ดีที่สุดของทั้งคู่\nคือได้**นอนดูซีรีส์ด้วยกันที่บ้าน**','ขนมสักถุง กับผ้าห่มผืนเดียว\nก็อุ่นพอแล้ว ไม่ต้องไปไหนไกล']),
    pg('งอนกันแป๊บเดียว\nเดี๋ยวก็กลับมากอด',['หลังงอนกันทุกครั้ง\nแค่**กอดกันสักที**\nทั้งคู่ก็ใจเย็นลงทันที','แล้วค่อยชวนกันไปหาของอร่อยกิน\nเหมือนไม่เคยมีอะไรเกิดขึ้น'])],
   love:[pg('สิ่งที่บอสทำให้\nมิ้นท์เห็นทุกอย่าง',['บอสอาจคิดว่าตัวเอง\n**ไม่ค่อยโรแมนติก**','แต่เรื่องเล็กๆ ที่บอสทำให้\nมิ้นท์**เก็บไว้ในใจทุกเรื่อง**']),
    pg('วันที่ใจไม่โอเค\nแค่ฟังก็พอ',['วันที่มิ้นท์เหนื่อยจากงาน\nแค่บอส**ฟังจนจบ**\nโดยไม่ต้องรีบแนะนำอะไร','ส่วนบอสอยากได้เวลาเงียบๆ สักพัก\nแล้วค่อยกลับมาเล่าให้มิ้นท์ฟัง'])],
   memory:[pg('ความทรงจำที่ยิ้มได้\nมีของกินทุกครั้ง',['คืนที่บอสขับรถมารับตอนตีสอง\nพร้อม**ข้าวมันไก่ที่ซื้อไว้ให้**\nคือคืนที่พิเศษที่สุดของมิ้นท์','ส่วน**หมูกระทะคืนฝนตก**\nกับเสียงหัวเราะคืนนั้น\nถูกใจบอสสุดๆ'])],
   differ:[pg('ตอนไม่เข้าใจกัน\nจังหวะไม่เท่ากัน',['คืนที่มีเรื่องค้างใจ\nมิ้นท์อยาก**คุยให้จบก่อนนอน**','ส่วนบอสขอเงียบสักพัก\nแล้วค่อยกลับมาคุยตอนใจเย็นลง','ถ้าสัญญากันว่ากลับมาคุยภายในวันเดียว\nทั้งคู่ก็สบายใจ']),
    pg('วันที่ไม่ได้เจอ\nอยากคุยไม่เท่ากัน',['วันที่ไม่ได้เจอกัน\nแค่**ทักกันระหว่างวัน**\nมิ้นท์ก็ยิ้มได้ทั้งวัน','ส่วนบอสรอเวลาโทรยาวๆ ก่อนนอน\nให้ได้ยินเสียงกันจริงๆ'])],
   future:[pg('กลับไปทะเล\nที่ไปครั้งแรก',['ทะเลครั้งแรก\nยังเป็น**ความทรงจำที่ทั้งคู่พูดถึง**','วันหยุดยาวครั้งหน้า\nลองกลับไปที่เดิม\nแล้วกิน**หมูกระทะร้านเดิม**อีกรอบ']),
    pg('บ้านเล็กๆ\nกับแมวสักตัว',['อีกสามปีข้างหน้า\nทั้งคู่อยากเห็น**บ้านหลังเล็กๆ ของเรา**','สัปดาห์นี้ลองเริ่มจาก\nเปิดบัญชีเก็บเงินร่วมกัน\nคนละนิดก็ยังดี'])],
   analysis_metadata:{data_quality:'enough',limits:''}};
  if(b.action==='status'&&b.stage)g.seen[role]={stage:b.stage,at:Date.now()};
  if(b.action==='status'&&Number.isInteger(b.n))(g.prog=g.prog||{})[role]=b.n;
  const cnt=x=>g.info[x]?g.qs.length:((g.prog||{})[x]||0);
  const on=x=>x&&Date.now()-x.at<15000?{stage:x.stage}:{};
  if(b.action==='status')return json({role,names:g.names,claimed:!!g.keyB,questions:qs(g),info:{a:!!g.info.a,b:!!g.info.b},mine:g.info[role]||null,
    answers:both?{[role]:g.info[role],[other]:forPartner(g.info[other])}:null,summary:both&&g.sumReady?S:null,live:{a:on(g.seen.a),b:on(g.seen.b)},progress:{a:cnt('a'),b:cnt('b'),total:g.qs.length}});
  if(b.action==='rename'){g.names[role]=String(b.name||'').trim().slice(0,40)||g.names[role];return json({names:g.names})}
  if(b.action==='relink'){if(g.info.b)return json({error:'b_done'},409);g.keyB=null;g.claim=tok();return json({claim:g.claim})}
  if(b.action==='info'){if(both)return json({error:'locked'},409);if(!b.consent||g.qs.some(id=>b.a[id]===undefined||b.a[id]===''))return json({error:'missing'},400);g.info[role]={a:b.a,hide:(b.hide||[]).filter(id=>g.qs.includes(id))};return json({ok:true})}
  if(b.action==='summary'){await new Promise(r=>setTimeout(r,6000));g.sumReady=1;return json({summary:S})}
  return json({error:'x'},404)};
})();
</script>

'''.replace('/*BANK*/',bank)
# demo helper: let one person also answer as the partner (button under step 5 while waiting)
mock=mock.replace('})();\n</script>',"""window.demoHook=()=>{};
addEventListener('load',()=>{const b=document.createElement('button');b.id='demo-sw';b.style.cssText='position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:99;background:#3B2321;color:#fff;border:0;border-radius:999px;padding:8px 14px;font:500 13px Prompt,sans-serif';
 b.textContent='(ตัวอย่าง) สลับเป็นอีกคน';b.onclick=()=>{if(!R||!code)return;const g=DEMO.games[code];if(!g)return;
 if(R.role==='a'){if(!g.keyB)g.keyB='demoB';store.set('k-'+code,g.keyB)}else store.set('k-'+code,g.keyA);R=null;resetDraft();openGame(code)};document.body.appendChild(b)});
})();
</script>""",1)
body=body.replace('href="/privacy.html"','href="#"')
body=body.replace('<div class="frame">','<div class="frame"><div style="background:#3B2321;color:#fff;text-align:center;font:400 12px Prompt,sans-serif;padding:4px">เวอร์ชันตัวอย่าง: ผลลัพธ์เป็นข้อความตัวอย่าง ไม่ได้คิดจากคำตอบจริง</div>',1)
if '--results' in sys.argv:
  # results-only preview: opens straight on the results of a finished sample game
  mock+='''<script>addEventListener('load',()=>{const D=DEMO,code='DEMO77';
 const qsel=DB.pickSet(),ans={};qsel.forEach(id=>{const q=DB.qById(id);ans[id]=q.opts?q.opts[0]:'ตัวอย่าง'});
 D.games[code]={names:{a:'มิ้นท์',b:'บอส'},qs:qsel,keyA:'demoA',keyB:'demoB',claim:'x',info:{a:{a:ans,hide:[]},b:{a:ans,hide:[]}},seen:{},sumReady:1};
 const sw=document.getElementById('demo-sw');if(sw)sw.remove();
 store.set('k-'+code,'demoA');store.set('cur',code);openGame(code);
 let n=0;const t=setInterval(()=>{const s=document.getElementById('s3');if(s){clearInterval(t);s.click()}else if(++n>60)clearInterval(t)},150)});</script>'''
  body=body.replace('เวอร์ชันตัวอย่าง: ผลลัพธ์เป็นข้อความตัวอย่าง ไม่ได้คิดจากคำตอบจริง','ตัวอย่างหน้าผลลัพธ์: ข้อความเป็นตัวอย่าง ไม่ได้คิดจากคำตอบจริง')
out=head+mock+body
open(sys.argv[1],'w').write(out)
