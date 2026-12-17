"""Protect the common axis, clearances and DDS used by the Diwan."""
from pathlib import Path
import re
from struct import unpack_from
import sys

R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tools/gen'))
from oumma_visuals import SIGIL

gui=(R/'mod/gui/window_oumma.gui').read_text('utf-8-sig')
for name,w,h in [('arcade',118,246),('seal',104,104),('frieze',496,32)]:
    path='gfx/interface/oumma/'+name+'.dds'
    data=(R/'mod'/path).read_bytes()
    assert data[:4]==b'DDS ' and unpack_from('<II',data,12)==(h,w),path
    assert len(data)==128+4*w*h and path in gui
    assert min(data[131::4])==0 and max(data[131::4])>150

def node(kind,key):
    prefix='name = "oumma_'+kind+'_'+key+'"'
    assert gui.count(prefix)==1
    before,body=gui.split(prefix,1)
    level=before.rsplit('\n',1)[1][1:]
    return body.split('\n'+level+'}',1)[0]

def coords(s,attr):
    return tuple(map(int,re.search(attr+r'\s*=\s*\{ (\d+) (\d+) \}',s).groups()))

for k,tex in SIGIL.items():
    meter,col,foot,glyph=[node(n,k) for n in ('meter','column','foot','glyph')]
    assert coords(meter,'size')==(118,246)
    for item in (col,foot,glyph):
        assert 'parentanchor = top|hcenter' in item
        assert 'alwaystransparent = yes' in item
        assert coords(item,'position')[0]==0
    assert coords(col,'size')==(44,102)
    assert coords(foot,'size')==(56,56)
    assert coords(glyph,'size')==(36,36)
    assert coords(col,'position')[1]+102==coords(foot,'position')[1]==164
    assert coords(glyph,'position')[1]==174
    assert 'oumma/seal.dds' in foot and 'icons/'+tex+'.dds' in glyph

assert gui.count('gfx/interface/oumma/arcade.dds')==4
assert gui.count('size = { 486 12 }')==1
for name in ['oumma_cycle_area','oumma_future_scene']:
    scene=gui.split('name = "'+name+'"',1)[1].split('button_standard',1)[0]
    assert scene.count('oumma/seal.dds')==1
    assert scene.index('oumma/seal.dds')<scene.index('GetIcon]')
    assert ('SituationPhase.GetType.GetIllustration' in scene)==(name=='oumma_cycle_area')
    assert ('GetSelectedOrLeadingFuturePhaseType.GetIllustration' in scene)==(name=='oumma_future_scene')
print('OK Diwan, 3 DDS, 4 aligned seals, 2 isolated scenes')
