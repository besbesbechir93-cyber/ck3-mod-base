"""Regression checks for the five movement tabs, the paired seals and the scoped phase rules."""
from pathlib import Path
import re
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/gen'))
from gen_loc import L
from gen_movements import window
from gen_situation import PHASES
from gen_oumma_society import MOVES, SKILLS
from oumma_display import STEPS
from check_oumma_society import classify

def check():
    gui=window()
    assert gui.count("layoutstretchfactor_vertical = ")==8
    assert gui.count('name = "oumma_column_')==4
    assert gui.count('name = "oumma_skill_')==5
    assert gui.count('name = "oumma_banner_')==5
    assert gui.count('name = "oumma_bloc_')==5
    assert 'OUMMA_VIEW"' not in gui and 'OUMMA_FOLD"' not in gui
    assert gui.index('name = "oumma_choices"')<gui.index('name = "oumma_tab_contents"')
    for k in MOVES:
        page=gui.split(f'name = "oumma_bloc_{k}"')[1].split('using = Animation_Tab_Switch')[0]
        assert f"visible = \"[GetVariableSystem.HasValue( 'oumma_bloc', '{k}' )]\"" in page
        assert gui.count(f"onclick = \"[GetVariableSystem.Set( 'oumma_bloc', '{k}' )]\"")>=1
        assert 'OUMMA_FLAG_'+k in L
    assert "Concatenate( 'OUMMA_RULE_" not in gui
    for p in PHASES:
        assert gui.count(f'text = "OUMMA_RULE_{p}"')==2
        assert gui.count(f"EqualTo_string( SituationPhaseType.GetKey, '{p}' )")==2
        assert all("SituationSubRegion" in x for x in L['OUMMA_RULE_'+p])
    # A key built using Localize must not require the current regional data context.
    for prefix in set(re.findall(r"Localize\( Concatenate\( '(\w+)'",gui)):
        for key,texts in L.items():
            if key.startswith(prefix):
                assert all('SituationSubRegion.' not in text for text in texts),key
    for lang in (0,1):
        def walk(key,seen):
            assert key in L and key not in seen,key
            text=L[key][lang]
            assert text.count('[')==text.count(']'),key
            for dep in re.findall(r"(?:\$|')(OUMMA_\w+)(?:\$|')",text):
                walk(dep,seen+[key])
        for key in re.findall(r'"(OUMMA_\w+)"',gui):
            walk(key,[])
    assert STEPS==(0,4,8,12,16)
    for k in SKILLS:
        for i,bound in enumerate(STEPS[1:],1):
            assert f"'(CFixedPoint){bound}'" in L['OUMMA_RANK_'+k+str(i)][0]
            assert f"oumma_soc_{k}" in L['OUMMA_RANK_'+k+str(i)][0]
    assert classify([8,8,8,8,10],0.6)==2
    assert classify([8,8,8,8,10],0.59)==0
    assert classify([14,14,14,14,14],1)==3
    assert classify([10,10,10,10,10],1)==1
    for i in range(5):
        scores=[12,12,12,12,12]
        scores[i]=20
        assert classify(scores,1)==4+i
    print('OK - movement selectors, 12 scoped rules, skill tiers, nine assessments, EN/FR dependencies')

if __name__=='__main__':
    check()
