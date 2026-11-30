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
 {q:'แฟนงอนอยู่ เธอจะ',a:'ซื้อชานมไปง้อ',b:'กอดเงียบๆ จนหายงอน',ra:['ของหวานช่วยได้ทุกอย่าง','อยากให้เห็นว่าใส่ใจ'],rb:['บางทีคำพูดไม่จำเป็น','อยากอยู่ข้างๆ เฉยๆ']},
 {q:'เดตวันเสาร์นี้ เราไปไหนดี',a:'คาเฟ่ใหม่ที่เพิ่งเปิด',b:'นอนดูซีรีส์ด้วยกันที่ห้อง',ra:['อยากถ่ายรูปคู่','ชอบลองอะไรใหม่ๆ'],rb:['อยู่ด้วยกันก็พอแล้ว','ประหยัดแรงไว้อาทิตย์หน้า']},
 {q:'แฟนทำงานดึกทั้งอาทิตย์ เธอจะ',a:'โทรหาก่อนนอนทุกคืน',b:'ส่งสติกเกอร์ฝันดีแล้วปล่อยพัก',ra:['อยากได้ยินเสียงสักนิด','กลัวเขาเหงา'],rb:['อยากให้เขาได้พักเต็มที่','เจอกันวันหยุดค่อยอ้อน']},
 {q:'วันครบรอบปีนี้ เธออยากได้',a:'เซอร์ไพรส์ที่ไม่รู้ตัว',b:'วางแผนเที่ยวด้วยกัน',ra:['ชอบความตื่นเต้น','อยากรู้ว่าเขาจำได้'],rb:['ได้ทำสิ่งที่ชอบทั้งคู่','ไม่ต้องลุ้นจนเครียด']},
 {q:'กินข้าวด้วยกัน แฟนตักของอร่อยคำสุดท้าย เธอ',a:'แย่งกินแบบขำๆ',b:'ยกให้แฟนไปเลย',ra:['แกล้งกันคือความน่ารัก','ของอร่อยต้องแบ่ง'],rb:['เห็นเขามีความสุขก็พอ','เดี๋ยวสั่งเพิ่มได้']},
 {q:'เหนื่อยมากจากงาน สิ่งแรกที่อยากได้คือ',a:'กอดแน่นๆ หนึ่งที',b:'มีคนฟังเราบ่นยาวๆ',ra:['กอดแล้วหายเหนื่อย','ไม่ต้องพูดอะไร'],rb:['ได้ระบายแล้วโล่ง','อยากให้เข้าใจวันนี้ของเรา']},
 {q:'แชตกันอยู่ แฟนหายไปชั่วโมงนึง เธอจะ',a:'ทักไปถามว่าไปไหน',b:'รอ เดี๋ยวเขาก็กลับมา',ra:['เป็นห่วงนิดนึง','อยากคุยต่อ'],rb:['เขาคงยุ่งอยู่','ไว้ใจกันอยู่แล้ว']},
 {q:'อยากบอกรักแฟนวันนี้ เธอจะ',a:'พิมพ์บอกในแชตยาวๆ',b:'ทำอะไรให้แทนคำพูด',ra:['คำพูดชัดเจนที่สุด','อยากให้เก็บไว้อ่าน'],rb:['การกระทำชัดกว่าคำพูด','เขินที่จะพูด']},
];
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
  const S={headline:'ตัวอย่างสรุป: คู่นี้ชอบอยู่ใกล้ๆ กันเหมือนกัน แค่วิธีอ้อนต่างกันนิดหน่อย',same:['เวลาเหนื่อย ทั้งคู่อยากได้กอดมากกว่าคำปลอบ'],know:['คนหนึ่งเดาว่าแฟนอยากให้ตอบแชตไวขึ้น แต่จริงๆ แฟนใจฟูกับคำพูดหวานๆ มากกว่า ลองพิมพ์ยาวขึ้นอีกนิด'],talk:[{topic:'ตอนงอน คนหนึ่งอยากให้ง้อทันที อีกคนอยากเงียบก่อน',ask:'ถ้าเรางอน อยากให้อีกคนทำอะไรเป็นอย่างแรก'},{topic:'วันครบรอบ เซอร์ไพรส์หรือวางแผนด้วยกัน',ask:'วันครบรอบที่ดีที่สุดในใจเราเป็นแบบไหน'}],ideas:['เดตหน้าลองคาเฟ่ใหม่ แล้วกลับมาดูซีรีส์ต่อที่ห้อง ได้ทั้งสองแบบ','ตั้งคำว่า "ขอกอด" ไว้ใช้ตอนเหนื่อย ไม่ต้องอธิบายอะไรเพิ่ม']};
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
