import json
S='/tmp/claude-0/-home-user-vinicius/b8a44f5a-3c28-53c2-9f8c-53585d2e412f/scratchpad/build/'
T=json.load(open(S+'timeline.json')); L={l['id']:l for l in T['lines']}
def w(lid,word,n=0):
    c=[x for x in L[lid]['words'] if x['w'].lower().strip('.,:?!')==word.lower()]
    return c[n]['s']
C={}
C['end']=round(L['L12']['end']+1.0,3)
C['hook']=0.0
C['q']=L['L2']['start']; C['passo']=w('L2','passo')
C['chips']=[w('L3','tráfego'),w('L3','lançamento'),w('L3','afiliado'),w('L3','funil')]
C['chaos']=w('L3','cada'); C['normal']=L['L3']['start']
C['info']=w('L4','muita'); C['nodir']=w('L4','nenhuma')
C['collapse']=L['L5']['start']; C['caminho']=w('L5','caminho')
C['brand']=w('L6','método'); C['zero']=w('L6','zero')
C['step1']=L['L7']['start']; C['saas']=w('L7','micro'); C['assin']=w('L7','assinatura')
C['step2']=L['L8']['start']; C['ia']=w('L8','inteligência'); C['semprog']=w('L8','sem')
C['step3']=L['L9']['start']; C['lista']=w('L9','lista'); C['afiliar']=w('L9','afiliar')
C['phone']=L['L10']['start']; C['celular']=w('L10','celular'); C['imediato']=w('L10','imediato')
C['price']=L['L11']['start']; C['valor']=w('L11','r$19,90'); C['garantia']=w('L11','garantia')
C['cta']=L['L12']['start']; C['conheca']=w('L12','conheça'); C['bio']=w('L12','bio')
C['ctaEnd']=L['L12']['end']
json.dump(C,open(S+'cues.json','w'),indent=1); print(C)
