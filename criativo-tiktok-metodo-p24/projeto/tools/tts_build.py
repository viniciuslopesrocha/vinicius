import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
S='/tmp/claude-0/-home-user-vinicius/b8a44f5a-3c28-53c2-9f8c-53585d2e412f/scratchpad/'
k=Kokoro(S+'models/kokoro-v1.0.onnx',S+'models/voices-v1.0.bin')
voice=sys.argv[1] if len(sys.argv)>1 else 'pm_alex'; speed=float(sys.argv[2]) if len(sys.argv)>2 else 1.08
lines=json.load(open(S+'build/script.json'))
SR=24000; lead=0.35; out=[np.zeros(int(lead*SR),np.float32)]; t=lead; tl=[]
for L in lines:
    a,sr=k.create(L['say'],voice=voice,speed=speed,lang='pt-br'); assert sr==SR
    # trim silence
    thr=0.01*np.abs(a).max(); idx=np.where(np.abs(a)>thr)[0]; a=a[max(0,idx[0]-240):idx[-1]+720]
    # word-level energy segmentation for caption sync (detect speech onsets)
    d=len(a)/SR; tl.append({**L,'start':round(t,3),'end':round(t+d,3)})
    # save envelope for this line
    win=int(0.02*SR); env=np.sqrt(np.convolve(a**2,np.ones(win)/win,'same'))[::win]
    tl[-1]['env']=[round(float(x),4) for x in env]
    out+= [a.astype(np.float32), np.zeros(int(L['gap']*SR),np.float32)]; t+=d+L['gap']
v=np.concatenate(out); sf.write(S+'build/voice_raw.wav',v,SR)
json.dump({'duration':round(t,3),'lines':tl},open(S+'build/timeline.json','w'),ensure_ascii=False)
for x in tl: print(x['id'],x['start'],x['end'])
print('total',t)
