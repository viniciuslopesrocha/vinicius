import json,re
S='/tmp/claude-0/-home-user-vinicius/b8a44f5a-3c28-53c2-9f8c-53585d2e412f/scratchpad/build/'
T=json.load(open(S+'timeline.json'))
over={'P24':'pê vinte e quatro','R$19,90.':'dezenove e noventa','7':'sete','100':'cem','SaaS:':'sas'}
def syl(w):
    w=over.get(w,w).lower()
    n=len(re.findall(r'[aeiouáéíóúâêôãõà]+',w)); return max(1,n)+ (0.6 if re.search(r'[.,:?]$',w) else 0)
for L in T['lines']:
    words=L['cap'].split(); env=L['env']; dt=0.02; dur=L['end']-L['start']
    W=[syl(w) for w in words]; tot=sum(W); acc=0; bounds=[0]
    for w in W[:-1]:
        acc+=w; b=acc/tot*dur
        i0=max(0,int((b-0.12)/dt)); i1=min(len(env)-1,int((b+0.12)/dt))
        if i1>i0:
            j=min(range(i0,i1+1),key=lambda i:env[i]); b=j*dt
        bounds.append(max(b,bounds[-1]+0.08))
    bounds.append(dur)
    L['words']=[{'w':w,'s':round(L['start']+bounds[i],3),'e':round(L['start']+bounds[i+1],3),'hl':w in L['hl']} for i,w in enumerate(words)]
    del L['env']
json.dump(T,open(S+'timeline.json','w'),ensure_ascii=False,indent=1)
for L in T['lines']: print(L['id'],L['start'],L['end'],' '.join(f"{x['w']}@{x['s']}" for x in L['words'][:6]))
print(T['duration'])
