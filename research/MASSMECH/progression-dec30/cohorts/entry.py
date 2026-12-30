import csv
rows=[
['Indonesia','2014/15',0,2850388,2632293,2961136,0,0,2825609,24779,62815],
['Indonesia','2015/16',0,3230089,2829418,2587887,0,0,3222207,7882,15283],
['Indonesia','2016/17',0,3361751,3195229,2785475,0,0,3352613,9138,17184],
['Nepal','2017/18',0,514244,456476,293927,290145,0,None,None,None],
['Nepal','2018/19',0,548976,478536,298974,332660,0,None,None,None],
['Nepal','2019/20',0,552312,488664,341291,320351,0,None,None,None],
['Türkiye','2017/18',18081,1288497,1009437,1016329,961462,1395621,None,None,None],
['Türkiye','2020/21',23819,1633281,1214167,995680,999324,1452331,None,None,None]]
def save(name,data):
    with open(name+'.csv','w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(data)
save('grades',[['country','school_year','prep','first_grade','second_grade','third_grade','fourth_grade','open_school','new_entrants','first_repeaters','all_repeaters','total']]+[r+[sum(r[2:8])] for r in rows])
out=[['country','start','end','total_growth','prep','first_grade','second_grade','third_grade','fourth_grade','open_school','first_grade_share_pct','new_entrants','all_repeaters','later_nonrepeaters']]
for i,j in [(0,2),(3,5),(6,7)]:
    a,b=rows[i],rows[j]
    delta=[v-u if v is not None else None for u,v in zip(a[2:],b[2:])]
    total=sum(delta[:6])
    assert total==[898638,147826,629175][[0,3,6].index(i)]
    out.append([a[0],a[1],b[1],total,*delta[:6],round(100*delta[1]/total,2),delta[6],delta[8],total-delta[6]-delta[8] if delta[6] is not None else None])
save('changes',out)
def initial(p,r):
    return (456476-r*958502)/(p-r)
x=initial(.925,.021)
n1=514244-.037*x
n2=552312-.032*548976
save('nepal_estimates',[['measure','value'],['2016/17 grade 9 implied',round(x)],['2016/17 grade 9 low from rounding',round(initial(.9255,.0215))],['2016/17 grade 9 high from rounding',round(initial(.9245,.0205))],['2016/17 total grade 9 to 12',1451486],['2019/20 total grade 9 to 12',1702618],['2016/17 to 2019/20 first grade change',round(552312-x)],['2017/18 estimated repeaters grade 9',round(514244-n1)],['2019/20 estimated repeaters grade 9',round(552312-n2)],['2017/18 estimated new entrants',round(n1)],['2019/20 estimated new entrants',round(n2)],['2017/18 to 2019/20 new entrant change',round(n2-n1)]])
print(out)
