"""Deterministic model and generated-file checks. No CK3 engine emulation."""
from pathlib import Path
import sys, re, random
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/gen'))
from gen_oumma_society import SKILLS, WEIGHTS, COEF, MOVES
from gen_situation import CAT
from gen_loc import L
from gen_movements import window

def sample(groups):
    weight=total=count=0
    for g,w in WEIGHTS.items():
        people=groups.get(g,[])
        if not people:continue
        count+=len(people)
        weight+=w
        total+=w*sum(min(30,max(0,x)) for x in people)/len(people)
    confidence=min(1,count/5,weight/60)
    return 12+(total/max(1,weight)-12)*confidence,confidence

def classify(values,confidence):
    avg=sum(values)/5
    top,second,*_,low=sorted(values,reverse=True)
    if confidence<.6:return 0
    if avg<10:return 2
    if avg>=14 and top-low<=5:return 3
    if top>=16 and top-low>=8 and top-second>=3:return 4+values.index(top)
    return 1

def conditions(c,a,p,t,great,phase):
    return (a>=65 and c>=50,p>=60 and t<40,c<35,t>=55 and great,t>=75 or p<25,
            phase in ('crisis','fragmentation') and (a>=50 or p>=50))

def check():
    assert sample({})==(12,0)
    assert sample({'head':[30]})==(15.6,.2)
    assert round(sample(dict(head=[14,14],council=[18],vassal=[12],office=[16]))[0],3)==15.3
    assert round(sample(dict(head=[14,14],council=[18,18],vassal=[12]))[0],2)==15.18
    assert classify([15,16,14,13,17],1)==3
    assert classify([8,24,11,19,7],1)==5
    assert classify([9]*5,1)==2 and classify([15]*5,.59)==0
    assert round(59+(60+3.5-59)*.35,3)==60.575
    assert conditions(50,65,60,39,True,'crisis')==(True,True,False,False,False,True)
    assert conditions(49,64,59,40,False,'renewal')==(False,False,False,False,False,False)
    assert conditions(34,49,24,55,True,'crisis')==(False,False,True,True,True,False)
    assert conditions(35,49,25,54,True,'fragmentation')==(False,False,False,False,False,False)
    assert conditions(35,49,50,75,False,'fragmentation')==(False,False,False,False,True,True)
    assert not conditions(50,60,50,74,True,'sultans')[4]
    assert [CAT['oumma_catalyst_holy_war_won'+x]['sultans'] for x in ('_accord','','_command')]==[15,20,25]
    assert CAT['oumma_catalyst_muslim_civil_war_accord']==dict(fragmentation=15,crisis=10)
    mod=ROOT/'mod'
    gui=window()
    assert gui==(mod/'gui/window_oumma.gui').read_text('utf8')
    for symbol in ['GetCatalystsForSelectedPhase','GetLatestCatalystHistoryFor','oumma_future_scene','oumma_compact','oumma_current_effects','oumma_preview_effects']:
        assert symbol in gui,symbol
    assert all('GetNumCompletionsOfCatalystForPhase' in x for x in L['OUMMA_TIMES'])
    effects=(mod/'common/scripted_effects/oumma_society_effects.txt').read_text('utf-8-sig')
    assert effects.count('value = current_year')==1
    for n in range(1,9):
        assert f'OUMMA_LOG_{n}' in gui and f'name = oumma_soc_year{n} value' in effects
    for k in MOVES:
        assert f'oumma_soc_delegate_{k}_3' in effects and f'oumma_soc_delegate_{k}_3' in gui
    for k in COEF:
        assert f'name = oumma_soc_impact_{k} value' in effects
    for p in (mod/'common').rglob('*.txt'):
        assert '\\n' not in p.read_text('utf-8-sig'),p
    for lang in [0,1]:
        def visit(k,parents):
            assert k not in parents,parents+[k]
            assert k in L,k
            for dep in re.findall(r'\$([Oo][Uu][Mm][Mm][Aa]_\w+)\$',L[k][lang]):
                visit(dep,parents+[k])
        for k in re.findall(r'"(OUMMA_\w+)"',gui):visit(k,[])
    run=0
    for speed in [.5,1,1.5]:
        rng=random.Random(501)
        for region in range(45):
            current=[50]*4
            old=None
            state=0
            for year in range(50):
                pairs=[sample({g:[rng.randrange(0,36) for _ in range(rng.randrange(5))] for g in WEIGHTS}) for _ in SKILLS]
                values=[x[0] for x in pairs]
                candidate=classify(values,min(x[1] for x in pairs))
                if not candidate or candidate==old:state=candidate
                old=candidate
                assert 0<=state<=8
                z={k:min(1,max(-1,(v-12)/8)) for k,v in zip(SKILLS,values)}
                for i,coef in enumerate(COEF.values()):
                    bonus=sum(z[k]*w for k,w in coef.items())
                    assert abs(bonus)<=10.00001
                    goal=min(100,max(0,rng.randrange(-20,121)+bonus))
                    current[i]+=(goal-current[i])*.35*speed
                    assert 0<=current[i]<=100
                run+=1
    print(f'OK {run} synthetic annual reviews; 45 independent regions, 50 years, 3 speeds')
if __name__=='__main__':check()
