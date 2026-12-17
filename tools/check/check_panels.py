"""Régressions d'interface observées dans la partie de référence de la 0.5.0."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/gen'))
from gen_movements import window, MOVEMENTS
from gen_loc import L
from gen_situation import EFFECTS

def check():
    gui = window()
    assert gui == (ROOT/'mod/gui/window_oumma.gui').read_text('utf8')
    assert 'SituationPhaseType.GetDesc' not in gui
    assert all('GetDesc' not in x for x in L['OUMMA_FUTURE_PHASE_TT'])
    assert 'GetSelectedFuturePhaseType.IsValid' in gui
    assert gui.index('name = "oumma_tabs"') < gui.index('name = "oumma_successors"')
    assert gui.index('name = "oumma_causes"') < gui.index('GetLatestCatalystHistoryFor')
    assert gui.count('icon_situation_phase_effect_item = { parentanchor = center') == 0
    assert gui.count('icon_situation_phase_effect_item = { parentanchor = left|vcenter size = { 44 44 }') == 2
    assert gui.count('name = "oumma_meter_') == 4
    # An immediate layout child may not supply its own position.
    stack = []
    for line_no,line in enumerate(gui.splitlines(),1):
        line = re.sub(r'"[^"]*"', '""', line)
        for x in re.finditer(r'(\w+)\s*=\s*\{|(position)\s*=|[{}]',line.split('#')[0]):
            if x[2]:
                assert stack[-2] not in ('hbox','vbox','fixedgridbox'), (line_no, stack)
            elif x[0]=='}':
                stack.pop()
            else:
                stack.append(x[1] or 'block')
    assert not stack
    assert len(EFFECTS) == 6
    for phase,sets in EFFECTS.items():
        assert len(sets)==3
        for field in ('SCENE','SHORT','SUPPORT','RULE','EFFECT'):
            row = L[f'OUMMA_{field}_oumma_phase_{phase}']
            assert len(row)==2 and all(row)
            for value in row:
                for dep in re.findall(r'\$(\w+)\$',value):
                    assert dep in L,dep
        assert L['situation_parameter_oumma_param_'+phase]==L['OUMMA_EFFECT_oumma_phase_'+phase]
    vals = (ROOT/'mod/common/script_values/oumma_movement_values.txt').read_text('utf8')
    for m in MOVEMENTS:
        k = m['key']
        for ind,n in m['push'].items():
            ident = f'oumma_contribution_{k}_{ind}'
            assert f'{ident} = {{ value = oumma_mv_share_{k} multiply = {n} }}' in vals
            assert all(ident in x for x in L['OUMMA_PUSH_'+k])
    ai=(ROOT/'mod/common/scripted_effects/oumma_movement_effects.txt').read_text('utf8')
    assert 'has_trait = scholar' not in ai and 'has_trait = lifestyle_scholar' in ai
    assert "saved_scopes = { oumma_view }" in (ROOT/'mod/common/scripted_guis/oumma_scripted_guis.txt').read_text('utf8')
    if len(sys.argv)>1:
        game=Path(sys.argv[1])
        assert re.search(r'(?m)^lifestyle_scholar\s*=', (game/'common/traits/00_traits.txt').read_text('utf-8-sig'))
        for asset in set(re.findall(r'"(gfx/[^"]+\.dds)"',gui)):
            assert any((base/asset).exists() for base in (game,ROOT/'mod')),asset
    print("OK - 6 phases, 5 mouvements, 4 jauges, 2 langues et contrôles de disposition")

if __name__=='__main__':
    check()
