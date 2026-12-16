import json
# All money figures of episode 5, checked here
pay,bills=2500,dict(rent=950,energy=160,insurance=150,phone=60)
left=pay-sum(bills.values()); assert left==1180 and sum(bills.values())/pay>.5
assert left-50*23==30 and left-50*24<0          # 50 a day: day 24 cannot be paid
cap=(left-200)//30; assert cap==32 and left-200-cap*30==20
assert 200*12==2400
json.dump(dict(T=28.2,vo=[.12,2.95,4.6,6.45,8.8,10.95,12.4,13.75,15.8,17.95,22.3,23.85,26.65],
 l1=2.75,hits=[3.95,4.75,5.3,5.95],punch=6.45,r1=[8.7,12.2],over=12.25,retry=13.65,hits2=[14.45,14.75,15.0,15.25],
 chest=16.95,cap=19.0,r2=[19.6,22.2],clear=22.25,score=23.8,end=26.5),open('config.json','w'),indent=1)
