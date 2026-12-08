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
   overview:[pg('รักที่ไม่ต้องพูดเยอะ\nแต่รู้สึกได้ทุกวัน',['ไม่ว่าจะดึกแค่ไหน\nบอสก็ขับรถไปรับมิ้นท์เสมอ\nพร้อม**ข้าวหนึ่งกล่องที่อุ่นใจ**','ส่วนมิ้นท์ก็จำไว้ไม่เคยลืม\nว่าจานของบอสต้องไม่มีผัก','รักของสองคนนี้\nซ่อนอยู่ในเรื่องเล็กๆ แบบนี้แหละ'])],
   relation:[pg('วันหยุดที่ดีที่สุด\nคือวันที่มีกันและกัน',['วันว่างของทั้งคู่\nไม่ต้องไปไหนไกล\nแค่**นอนดูซีรีส์ด้วยกันที่บ้าน**','ขนมสักถุง กับผ้าห่มผืนเดียว\nก็อุ่นพอสำหรับสองคนแล้ว']),
    pg('งอนกันได้ไม่นาน\nเพราะคิดถึงกันก่อน',['หลังงอนกันทุกครั้ง\nแค่**กอดกันสักที**\nใจที่ร้อนก็เย็นลงทันที','แล้วก็จูงมือกันไปหาของอร่อย\nเหมือนไม่เคยมีอะไรเกิดขึ้น'])],
   love:[pg('รักที่บอสคิดว่าธรรมดา\nแต่มิ้นท์เก็บไว้หมด',['บอสอาจคิดว่าตัวเอง\n**ไม่ค่อยโรแมนติก**','แต่ทุกเรื่องเล็กๆ ที่บอสทำให้\nมิ้นท์**เก็บไว้ในใจทุกเรื่อง**\nไม่เคยมีเรื่องไหนหล่นหาย']),
    pg('วันที่ใจเหนื่อย\nแค่มีคนฟังก็พอ',['วันที่มิ้นท์เหนื่อยจากงาน\nแค่บอส**ฟังจนจบ**\nใจก็เบาลงเยอะแล้ว','ส่วนบอสขอเวลาเงียบๆ สักพัก\nแล้วค่อยกลับมาเล่าให้มิ้นท์ฟัง'])],
   memory:[pg('ความทรงจำที่อุ่นที่สุด\nมีของกินเสมอ',['คืนที่บอสขับรถมารับตอนตีสอง\nพร้อม**ข้าวมันไก่ที่ซื้อไว้ให้**\nคือคืนที่มิ้นท์ไม่เคยลืม','ส่วน**หมูกระทะคืนฝนตก**\nกับเสียงหัวเราะคืนนั้น\nยังอยู่ในใจบอสเสมอ'])],
   differ:[pg('จังหวะไม่เท่ากัน\nแต่หัวใจไปทางเดียวกัน',['คืนที่มีเรื่องค้างใจ\nมิ้นท์อยาก**คุยให้จบก่อนหลับตา**','ส่วนบอสขอเงียบสักพัก\nแล้วค่อยกลับมาคุยตอนใจเย็นลง','สุดท้ายทั้งคู่\nก็เดินกลับมาหากันเสมอ']),
    pg('ห่างกันแค่ไหน\nก็ยังอยากได้ยินกัน',['วันที่ไม่ได้เจอกัน\nแค่**ทักกันระหว่างวัน**\nมิ้นท์ก็ยิ้มได้ทั้งวัน','ส่วนบอสรอโทรยาวๆ ก่อนนอน\nให้เสียงของกันและกัน\nเป็นเรื่องสุดท้ายของวัน'])],
   future:[pg('ทะเลแห่งแรก\nที่อยากกลับไปด้วยกัน',['ทะเลครั้งแรกของเรา\nยังเป็น**ความทรงจำที่พูดถึงเสมอ**','วันหยุดยาวครั้งหน้า\nลองกลับไปที่เดิม\nแล้วกิน**หมูกระทะร้านเดิม**อีกรอบ']),
    pg('บ้านหลังเล็กๆ\nที่มีเราสองคน',['อีกสามปีข้างหน้า\nฝันของสองคนตรงกันพอดี\nคือ**บ้านหลังเล็กๆ ของเรา**','ทุกบาทที่เก็บร่วมกัน\nตั้งแต่สัปดาห์นี้\nคือก้าวแรกที่พาไปถึงบ้านหลังนั้น'])],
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
