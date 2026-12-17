import json
vo=[0.15,3.75,6.95,9.0,10.9,13.5,15.75,19.55,21.75,23.75,26.45]
# D: the old 3.5 s intro was cut to a 2.6 s cold open (flood first, then rewind); picture times below minus D = real time
D=0.8
cfg=dict(T=28.7-D,T0=28.7,D=D,vo=[0.08]+[round(v-D,2) for v in vo[1:]],
 # (time, day) stops of the bottle count
 days=[[3.55,1],[4.7,7],[6.7,7],[7.7,30],[8.75,30],[10.05,143],[10.5,143],[12.55,285],[13.3,285],[15.5,365],[99,365]],
 full=12.6,flood=13.3,lock=16.0,split=19.3,tap=20.75,tapfull=21.75,lock2=21.95,refill=23.45,home=26.2)
json.dump(cfg,open('config.json','w'),indent=1)
