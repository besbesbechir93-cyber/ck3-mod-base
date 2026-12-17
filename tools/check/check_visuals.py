"""Check the bilingual visual vocabulary against the installed game."""
from pathlib import Path
import re
import sys
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/gen'))
from gen_movements import window,MOVEMENTS
from gen_loc import L
from oumma_visuals import RULES, SIGIL, SYMBOLS, SAMPLES
from movements import PHASE_RULES

gui=window()
causes=Counter(k for group in SYMBOLS.values() for k in group.split())
assert all(n==1 for n in causes.values())
assert {'oumma_catalyst_'+k for k in causes}=={k for k in L if k.startswith('oumma_catalyst_') and not k.endswith('_desc')}
assert 'SituationCatalystEntry.GetCatalyst.GetNameNoTooltip' in gui
assert 'tooltip = "[SituationCatalystEntry.GetCatalystDescription]"' in gui
assert '[SituationCatalystHistory.GetPhase.GetIcon]' in gui
assert gui.count("GetFlagName, '")==48
for phase,conditions in RULES.items():
    assert len(SAMPLES[phase])==2
    for i,(k,op,bound) in enumerate(conditions):
        assert 'oumma_front_'+k+' '+op.replace('≥','>=')+' '+str(bound) in PHASE_RULES[phase][0]
        assert gui.count('text = "OUMMA_TEST_'+phase+str(i)+'"')==2
    for i in range(2):
        for field in ['BENEFIT','WHO','AMOUNT']:
            assert all(L['OUMMA_'+field+'_'+str(i)+'_oumma_phase_'+phase])
for ind,tex in SIGIL.items():
    n=sum(1 for m in MOVEMENTS if ind in m['push'])
    n+=2*sum(1 for rows in RULES.values() for k,op,t in rows if k==ind)
    assert gui.count('gfx/interface/icons/'+tex+'.dds')>=1+n
for m in MOVEMENTS:
    for ind in m['push']:
        k='OUMMA_IMPACT_'+m['key']+'_'+ind
        assert k in gui
        assert all('oumma_contribution_'+m['key']+'_'+ind in s for s in L[k])
for k in causes:
    assert all(x.startswith('@') for x in L['oumma_catalyst_'+k])
    assert all(L['oumma_catalyst_'+k+'_desc'])
tags=set()
for key,texts in L.items():
    fr,en=[re.findall(r'@(\w+)!',s) for s in texts]
    assert fr==en,key
    tags.update(fr)
if len(sys.argv)>1:
    game=Path(sys.argv[1])
    defs='\n'.join(p.read_text('utf-8-sig',errors='ignore') for p in (game/'gui').rglob('texticons*.gui'))
    mapping=dict(re.findall(r'texticon\s*=\s*\{\s*icon\s*=\s*([\w]+)\s*iconsize\s*=\s*\{\s*texture\s*=\s*"([^"]+)"',defs))
    for tag in tags:
        assert tag in mapping and (game/mapping[tag]).is_file(),tag
print('OK',len(causes),'catalysts,',len(tags),'texticons, 6 phases, 8 transition slots, EN/FR')
