# Builds a free demo of public/index.html for previews: /api calls are answered in the page with sample data, no AI.
import re,sys
src=open('public/index.html').read()
head=re.search(r'<head>(.*?)</head>',src,re.S).group(1)
body=re.search(r'<body>(.*?)</body>',src,re.S).group(1)
head=re.sub(r'<meta charset[^>]*>|<meta name="viewport"[^>]*>','',head)
head=head.replace('<title>8Bitกระชับมิตร</title>','<title>8Bitกระชับมิตร (ตัวอย่าง)</title>')
mock=r'''<script>
// DEMO MODE: no AI, no server. Questions are samples.
(function(){
const D={games:{},ans:{}};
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
window.fetch=async(url,opt)=>{
  const u=new URL(url,location.href);if(!u.pathname.startsWith('/api/'))return real(url,opt);
  const b=opt&&opt.body?JSON.parse(opt.body):{};
  await new Promise(r=>setTimeout(r,u.pathname==='/api/create'?1500:300));
  if(u.pathname==='/api/config')return json({needPass:false,ready:true});
  if(u.pathname==='/api/create'){const code='DEMO'+String(Math.floor(Math.random()*90)+10);
    D.games[code]={title:'เกมของ'+(b.form.nick||b.form.me),p1name:b.form.me,p2name:b.form.you,questions:Q(b.form.me,b.form.you)};D.ans[code]={};return json({code,game:D.games[code]})}
  if(u.pathname==='/api/game'){const c=u.searchParams.get('code');const g=D.games[c];if(!g)return json({error:'not_found'},404);const a=D.ans[c];const both=a.p1&&a.p2;
    return json({game:g,done:{p1:!!a.p1,p2:!!a.p2},answers:both?a:null,summary:both?{headline:'ตัวอย่างสรุป: สองคนคิดคล้ายกันเรื่องเวลาพัก แต่ต่างกันเรื่องวิธีจัดการตอนไม่พอใจ',same:['อยากมีเวลาอยู่ด้วยกันแบบสบาย ๆ'],talk:[{topic:'เวลาไม่พอใจ ใครอยากพูดเลย ใครอยากรอ',ask:'ถ้าเราไม่พอใจกัน อยากให้อีกคนทำยังไงก่อน'},{topic:'วันเดต',ask:'อาทิตย์นี้ว่างวันไหนบ้าง'}]}:null})}
  if(u.pathname==='/api/answer'){D.ans[b.code][b.role]=b.picks;return json({ok:true})}
  if(u.pathname==='/api/summary')return json({pending:true},202);
  return json({error:'x'},404)};
})();
</script>
<div style="background:#E82A2A;color:#fff;text-align:center;font:600 14px Kanit,sans-serif;padding:6px">เวอร์ชันตัวอย่าง: คำถามเป็นตัวอย่าง ไม่ได้ตั้งจากเรื่องของคุณจริง</div>
'''
# demo helper: let one person also answer as the partner (button under step 5 while waiting)
mock=mock.replace('})();\n</script>',"""window.demoHook=()=>{const w=document.getElementById('s5w');if(!w||!game)return;const b=document.createElement('button');b.className='btn ghost';b.style.cssText='padding:2px 0;font-size:13px;text-align:left';b.textContent='(ตัวอย่าง) ลองตอบแทน '+game.p2name;b.onclick=()=>{store.set('role-'+code,'p2');play('p2')};w.after(b)};
})();
</script>""",1)
body=body.replace('href="/privacy.html"','href="#"')
out=head+mock+body
open(sys.argv[1],'w').write(out)
