import json
days={}
for i,d in enumerate(range(1,11)): days[d]=4.2+i*0.244
for i,d in enumerate(range(11,21)): days[d]=7.7+i*0.2
for i,d in enumerate(range(21,28)): days[d]=11.0+i*0.333
days[28]=13.6; days[29]=14.4; days[30]=15.2
cfg=dict(T=25.0,days=[days[d] for d in range(1,31)],
 pops=[0.15,0.45],cardsIn=0.2,vs=0.8,easy=2.0,whoosh=2.9,
 st10=6.65,st20=9.75,st27=13.05,riser=[12.0,13.6],
 reveal=15.6,lock=16.4,line1=16.9,line2=17.6,wipe=19.0,
 pct=19.4,last3=19.95,bars=[20.2,21.3],lesson=22.0,sign=22.9,question=24.0)
json.dump(cfg,open('config.json','w'),indent=1)
amts=[0.01*2**(d-1) for d in range(1,31)]
print(amts[9],amts[19],amts[26],amts[27],amts[29],(amts[29]-amts[26])/amts[29],1e6-amts[19])
