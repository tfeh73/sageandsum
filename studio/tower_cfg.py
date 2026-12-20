import json
from datetime import date,timedelta
pay=2500;items=[('RENT',900),('GROCERIES',350),('BILLS',400),('TRANSPORT',200),('FUN',450)]
c=0;ends=[]
for n,a in items: c+=a;ends.append(round(c/pay*365))
assert ends==[131,182,241,270,336] and 365-336==29 and round(50/pay*365)==7
D=json.load(open('vo/len.json'))
vo=[0.06,2.95,7.6,10.75,13.95,15.8,18.5,21.6,23.85,26.35]
for i in range(9): assert vo[i]+D[i]<=vo[i+1]+.12,(i,vo[i]+D[i])
T=28.9; assert vo[9]+D[9]<T
acts=[[4.9,7.35],[7.75,10.1],[10.9,13.3],[14.0,15.35],[15.95,18.1]]
json.dump(dict(T=T,vo=vo,ends=ends,items=items,acts=acts,dive=2.7,you=18.45,kick=22.5,back=23.9,ny=26.2,loop=27.35),open('config.json','w'),indent=1)
print(ends,[str(date(2026,12,31)+timedelta(e)) for e in ends],[round(v+d,2) for v,d in zip(vo,D)])
