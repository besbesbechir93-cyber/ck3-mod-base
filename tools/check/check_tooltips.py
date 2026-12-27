"""Conditions techniques visibles par le joueur.

Repère, dans les décisions et interactions du mod, les conditions d'état interne
(variables, scopes, règles de partie) placées hors d'un custom_tooltip : le jeu
affiche alors leur nom brut dans la raison du refus. Usage :
    python3 tools/check/check_tooltips.py
"""
import glob
import pathlib
import re
import sys

root = str(pathlib.Path(__file__).resolve().parents[2] / "mod" / "common") + "/"
tok=re.compile(r'"[^"]*"|[{}]|[<>!?=]=|[<>=]|[^\s{}<>=!?"]+')
def parse(path):
    s=open(path,encoding='utf-8-sig').read(); out=[]
    for n,l in enumerate(s.split('\n'),1):
        q=False;c=''
        for ch in l:
            if ch=='"':q=not q
            if ch=='#' and not q:break
            c+=ch
        out+=[(t,n) for t in tok.findall(c)]
    pos=0
    def block():
        nonlocal pos
        r=[]
        while pos<len(out) and out[pos][0]!='}':
            k,n=out[pos];pos+=1
            if pos<len(out) and out[pos][0] in('=','==','?=','<','>','<=','>=','!='):
                op=out[pos][0];pos+=1
                if pos<len(out) and out[pos][0]=='{':
                    pos+=1;v=block();pos+=1
                else: v=out[pos][0];pos+=1
                r.append((k,op,v,n))
            elif k=='{': block();pos+=1
        return r
    return block()
trig={}
for f in glob.glob(root+'scripted_triggers/*.txt'):
    for k,op,v,n in parse(f): trig[k]=v
RAW={'has_variable','is_alive','has_game_rule','exists','has_global_variable','has_character_flag','is_in_list','has_variable_list','is_target_in_variable_list','is_target_in_global_variable_list','is_ai','this','primary_title'}
def raw(b,seen=()):
    hit=set()
    for k,op,v,n in b:
        if k in('custom_tooltip','custom_description','desc','text','limit','hidden_trigger'): continue
        kk=k.split(':')[0]
        if k in RAW: 
            if isinstance(v,str): hit.add(k)
        if k.startswith('var:') or 'oumma_' in k and k not in trig and not k.startswith(('scope:','title:')) and isinstance(v,str): hit.add(k)
        if k in trig and k not in seen and not(isinstance(trig[k],str)): hit|={h for h in raw(trig[k],seen+(k,))}
        if isinstance(v,list): hit|=raw(v,seen)
    return hit
tot=0
for d in('decisions','character_interactions'):
    for f in sorted(glob.glob(root+d+'/*oumma*.txt')):
        if 'v06_bridge' in f: continue
        for k,op,v,n in parse(f):
            if not isinstance(v,list): continue
            for kk,o,vv,nn in v:
                fields=[]
                if kk in('is_valid','is_valid_showing_failures_only','can_send','has_valid_target_showing_failures_only'): fields=[(kk,vv,nn)]
                if kk=='send_option': fields=[('send_option.is_valid',y,z) for x,_,y,z in vv if x=='is_valid']
                for a,b,c in fields:
                    h=raw(b)
                    if h: tot+=1;print(f"{f.split('/')[-1]}:{c} {k} {a}: {', '.join(sorted(h))[:150]}")
print(f"{tot} condition(s) brute(s)")
sys.exit(1 if tot else 0)
