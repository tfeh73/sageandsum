import json
# voice line starts; lengths 1.36 2.63 1.95 1.49 3.35 1.79 1.19 3.15 1.43 2.44 .84
vo=[0.2,1.85,4.75,7.0,8.8,12.45,14.75,16.6,20.0,21.65,24.4]
cfg=dict(T=26.0,vo=vo,price=3.1,
 # (time, cups) stops for the tower
 stops=[[1.75,1],[3.2,1],[4.1,5],[4.75,5],[5.6,22],[6.75,22],[7.5,50],[8.55,50],[9.1,82],[9.4,82],[11.2,260],[99,260]],
 lock=12.95,zoom=14.45,wait=14.75,wipe=16.35,snip=17.75,months=18.2,mlock=20.1,split=21.45,keep=24.2,end=25.35)
json.dump(cfg,open('config.json','w'),indent=1)
