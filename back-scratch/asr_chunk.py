import numpy as np, subprocess, json, sys
from faster_whisper import WhisperModel
sr=16000
a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1] if len(sys.argv)>1 else 'voice.mp3','-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,np.float32)
hop=160; n=len(a)//hop
e=np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1))
cuts=[0]; t=0
while True:
    tgt=cuts[-1]+12*100
    if tgt>=n-300: break
    lo,hi=tgt-250,tgt+250
    j=lo+int(np.argmin(e[lo:hi])); cuts.append(j)
cuts.append(n)
m=WhisperModel('medium',device='cpu',compute_type='int8')
out=[]
for s,t in zip(cuts[:-1],cuts[1:]):
    seg=a[s*hop:t*hop]
    ss,_=m.transcribe(seg,language='th',word_timestamps=True,vad_filter=False)
    off=s*hop/sr
    for x in ss:
        for w in x.words: out.append([w.start+off,w.end+off,w.word])
    print(off, ''.join(w[2] for w in out if w[0]>=off), flush=True)
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else '_work/asr.json','w'),ensure_ascii=False)
