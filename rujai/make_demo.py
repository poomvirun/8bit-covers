# Builds a free demo of public/index.html for previews: /api calls are answered in the page with sample data, no AI.
import re,sys
src=open('public/index.html').read()
head=re.search(r'<head>(.*?)</head>',src,re.S).group(1)
body=re.search(r'<body>(.*?)</body>',src,re.S).group(1)
head=re.sub(r'<meta charset[^>]*>|<meta name="viewport"[^>]*>','',head)
head=head.replace('<title>8BIT สนิทใจ</title>','<title>8BIT สนิทใจ (ตัวอย่าง)</title>')
mock=r'''<script>
// DEMO MODE: no AI, no server. Questions are samples.
(function(){
const D={games:{}};
const Q=(me,you)=>[
 {q:'วันหยุดยาว 3 วัน เราจะทำอะไรดี',a:'ไปเที่ยวต่างจังหวัด',b:'นอนพักอยู่บ้านด้วยกัน',ra:['อยากเปลี่ยนบรรยากาศ','อยากมีความทรงจำใหม่'],rb:['ทำงานมาเหนื่อยแล้ว','แค่อยู่ด้วยกันก็พอ']},
 {q:'มื้อเย็นวันนี้ เธอจะเลือก',a:'ร้านเดิมที่รู้ว่าอร่อย',b:'ร้านใหม่ที่ไม่เคยลอง',ra:['ไม่อยากเสี่ยง','สบายใจกว่า'],rb:['อยากลองอะไรใหม่','ตื่นเต้นดี']},
 {q:'คืนนี้เรามีเวลาว่างแค่ชั่วโมงเดียว เธอจะ',a:'โทรคุยกันยาว ๆ',b:'ส่งข้อความแล้วรีบนอน',ra:['อยากได้ยินเสียง','คิดถึง'],rb:['พรุ่งนี้ต้องตื่นเช้า','รู้ว่าอีกคนก็เหนื่อย']},
 {q:'ถ้าเธอไม่พอใจเรื่องเล็ก ๆ เธอจะ',a:'พูดออกมาเลยตอนนั้น',b:'เก็บไว้ก่อน รอใจเย็น',ra:['ไม่อยากค้างคา','เรื่องเล็กพูดง่าย'],rb:['กลัวพูดแรง','ขอเวลาคิดก่อน']},
 {q:'ทะเลาะกันตอนดึก เธอจะ',a:'คุยให้จบคืนนี้',b:'นอนก่อน พรุ่งนี้ค่อยคุย',ra:['ไม่อยากนอนทั้งที่โกรธ','อยากเคลียร์ใจ'],rb:['เหนื่อยแล้วพูดไม่ดี','ตื่นมาใจเย็นกว่า']},
 {q:'งานยุ่งทั้งอาทิตย์ เธออยากให้อีกคน',a:'ทักมาถามบ่อย ๆ',b:'ปล่อยให้ทำงาน แล้วเจอกันวันหยุด',ra:['รู้สึกว่ามีคนห่วง','ช่วยให้หายเหนื่อย'],rb:['จะได้โฟกัสงาน','วันหยุดจะได้เต็มที่']},
 {q:'อยากมีเวลาเดตมากขึ้น เราควร',a:'ล็อกวันเดตไว้อาทิตย์ละครั้ง',b:'ว่างเมื่อไหร่ค่อยนัด',ra:['ถ้าไม่ล็อกจะไม่ได้ทำ','มีอะไรให้รอคอย'],rb:['ไม่อยากรู้สึกเป็นภาระ','แบบสบาย ๆ ดีกว่า']},
 {q:'ถ้าอีกคนเงียบไปหลังทะเลาะ เธอจะ',a:'เข้าไปง้อก่อน',b:'รอให้เขาพร้อมแล้วมาคุยเอง',ra:['ไม่อยากให้ห่างกัน','ใครง้อก่อนก็ได้'],rb:['เคารพพื้นที่ของเขา','ง้อตอนยังโกรธไม่ได้ผล']}];
const json=(o,s)=>new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});
const real=window.fetch.bind(window);
const tok=()=>Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);
window.DEMO=D;
window.fetch=async(url,opt)=>{
  const u=new URL(url,location.href);if(!u.pathname.startsWith('/api/'))return real(url,opt);
  const b=opt&&opt.body?JSON.parse(opt.body):{};
  if(u.pathname==='/api/config')return json({needPass:false,ready:true});
  await new Promise(r=>setTimeout(r,b.action==='kit'?1800:250));
  if(b.action==='create'){const code='DEMO'+String(Math.floor(Math.random()*90)+10);
    D.games[code]={topic:b.topic,names:{a:b.nameA,b:b.nameB},keyA:tok(),keyB:null,claim:tok(),info:{},ans:{},game:null,seen:{}};return json({code,key:D.games[code].keyA,claim:D.games[code].claim})}
  const g=D.games[b.code];if(!g)return json({error:'not_found'},404);
  if(b.action==='claim'){if(g.keyB||b.claim!==g.claim)return json({error:'used'},409);g.keyB=tok();return json({key:g.keyB})}
  const role=b.key===g.keyA?'a':g.keyB&&b.key===g.keyB?'b':null;if(!role)return json({error:'key'},403);
  const both=!!(g.ans.a&&g.ans.b);
  const S={headline:'ตัวอย่างสรุป: สองคนคิดคล้ายกันเรื่องเวลาพัก แต่ต่างกันเรื่องวิธีจัดการตอนไม่พอใจ',same:['อยากมีเวลาอยู่ด้วยกันแบบสบาย ๆ'],talk:[{topic:'เวลาไม่พอใจ ใครอยากพูดเลย ใครอยากรอ',ask:'ถ้าเราไม่พอใจกัน อยากให้อีกคนทำยังไงก่อน'},{topic:'วันเดต',ask:'อาทิตย์นี้ว่างวันไหนบ้าง'}],ideas:['ตกลงกันว่าถ้าไม่พอใจ ขอเวลาพักได้ 1 ชั่วโมง แล้วค่อยกลับมาคุย','ล็อกวันเดตไว้เดือนละ 2 ครั้ง ที่เหลือแล้วแต่ว่าง']};
  if(b.action==='status'&&b.stage)g.seen[role]={stage:b.stage,n:b.n||0,at:Date.now()};
  const on=x=>x&&Date.now()-x.at<15000?{stage:x.stage,n:x.n}:{};
  if(b.action==='status')return json({live:{a:on(g.seen.a),b:on(g.seen.b)},role,topic:g.topic,names:g.names,claimed:!!g.keyB,info:{a:!!g.info.a,b:!!g.info.b},kit:!!g.game,kitBusy:false,done:{a:!!g.ans.a,b:!!g.ans.b},mine:g.game?null:g.info[role]||null,game:g.game,answers:both?g.ans:null,summary:both?S:null});
  if(b.action==='relink'){if(g.info.b)return json({error:'b_done'},409);g.keyB=null;g.claim=tok();return json({claim:g.claim})}
  if(b.action==='info'){if(g.game)return json({error:'locked'},409);g.info[role]=b.form;return json({ok:true})}
  if(b.action==='kit'){g.game={title:'เกมของ'+g.names.a+'กับ'+g.names.b,questions:Q()};return json({ok:true})}
  if(b.action==='answer'){if(g.ans[role])return json({error:'already_answered'},409);g.ans[role]=b.picks;return json({ok:true})}
  if(b.action==='summary')return json({summary:S});
  return json({error:'x'},404)};
})();
</script>
<div style="background:#E82A2A;color:#fff;text-align:center;font:600 14px Kanit,sans-serif;padding:6px">เวอร์ชันตัวอย่าง: คำถามเป็นตัวอย่าง ไม่ได้ตั้งจากเรื่องของคุณจริง</div>
'''
# demo helper: let one person also answer as the partner (button under step 5 while waiting)
mock=mock.replace('})();\n</script>',"""window.demoHook=()=>{};
addEventListener('load',()=>{const b=document.createElement('button');b.id='demo-sw';b.style.cssText='position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:99;background:#F0BA3C;color:#0C0E1A;border:0;border-radius:999px;padding:8px 14px;font:600 13px Mitr,sans-serif;box-shadow:0 0 0 3px #0C0E1A';
 b.textContent='(ตัวอย่าง) สลับเป็นอีกคน';b.onclick=()=>{if(!R||!code)return;const g=DEMO.games[code];if(!g)return;
 if(R.role==='a'){if(!g.keyB)g.keyB='demoB';store.set('k-'+code,g.keyB)}else store.set('k-'+code,g.keyA);R=null;waitKind=null;home()};document.body.appendChild(b)});
})();
</script>""",1)
body=body.replace('href="/privacy.html"','href="#"')
out=head+mock+body
open(sys.argv[1],'w').write(out)
