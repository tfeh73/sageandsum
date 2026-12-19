import json
def sim(b,apr,p):
    r=[b];it=0
    while b>.005:
        i=b*apr/1200;pay=min(p,b+i);b=b+i-pay;it+=i;r.append(round(b,2))
    return r,round(it,2)
a,ia=sim(800,19,30);b,ib=sim(800,19,80)
print(len(a)-1,ia,len(b)-1,ib,round(800*.19/12,2))
assert len(a)-1==35 and round(ia)==248 and len(b)-1==11 and round(ib)==78
vo=[0.08,2.95,5.95,9.1,11.85,15.1,19.2,21.35,25.05]
cfg=dict(T=27.5,vo=vo,A=a,Bb=b,IA=ia,IB=ib,gifts=2.8,macro=5.75,pull=6.5,pull2=8.5,knit=9.2,knit2=10.9,lapse=11.6,
 m1=[[11.9,0],[13.0,7],[14.1,7],[14.7,12],[15.15,12],[16.9,35],[99,35]],lock=17.0,redo=19.05,m2=[[20.3,0],[22.6,11],[99,11]],paid=22.65,chill=24.75,loop=26.85)
json.dump(cfg,open('config.json','w'),indent=1)
