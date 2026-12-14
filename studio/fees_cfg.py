import json
vo=[0.15,2.35,4.6,6.8,9.1,12.0,14.5,17.1,21.0,23.3]
cfg=dict(T=25.5,vo=vo,q=2.4,dive=4.1,f1=5.6,f2=7.9,f3=10.0,wait=12.45,f4=13.4,lock=14.6,pct=15.9,wipe=16.9,roll=18.6,priceLock=19.9,whip=20.9,lesson=21.1,end=23.25,drop20=23.25)
json.dump(cfg,open('config.json','w'),indent=1)
