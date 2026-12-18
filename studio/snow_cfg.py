import json
vo=[0.08,2.95,5.98,8.2,11.5,15.6,19.5,21.0,23.1,25.1,27.4]
cfg=dict(T=30.2,vo=vo,
 weeks=[[2.75,1],[5.5,1],[6.9,10],[8.3,10],[9.5,26],[11.3,26],[13.0,52],[99,52]],
 snowman=10.25,lock=13.0,chart=15.45,dec=17.1,flip=19.6,ski=20.9,dec2=23.15,same=25.0,end=27.3)
json.dump(cfg,open('config.json','w'),indent=1)
