"""Regional accounting. All loop accumulators belong to the sub-region."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SKILLS = dict(d=('diplomacy','chancellor','court_poet cupbearer'),
              m=('martial','marshal','master_of_horse bodyguard'),
              i=('stewardship','steward','seneschal'),
              r=('intrigue','spymaster','food_taster'),
              e=('learning','court_chaplain','oumma_cadi oumma_mufti court_tutor court_physician chief_qadi'))
WEIGHTS = dict(head=30,council=35,vassal=20,office=15)
COEF = dict(cohesion=dict(d=7,e=3),authority=dict(d=4,r=3,m=3),
            prosperity=dict(i=7,e=3),pressure=dict(m=-6,d=-4))
MOVES = 'legitimists emirs ghazis ulema protected'.split()
V='var:oumma_soc_'
def put(k,x):
    return f'set_variable = {{ name = oumma_soc_{k} value = {x} }}\n'
def inc(k,x):
    return f'change_variable = {{ name = oumma_soc_{k} add = {x} }}\n'
def rm(k):
    return f'if = {{ limit = {{ has_variable = oumma_soc_{k} }} remove_variable = oumma_soc_{k} }}\n'
def block(name,s):
    return name+' = {\n'+s+'}\n'
def when(test,s,what='if'):
    return block(what,'limit = { '+test+' }\n'+s)
def calc(k,x):
    return put(k,'{ value = '+x+' }')
def record(g,k,skill):
    return block('scope:oumma_soc_front',inc(g+k+'_n',1)+inc(g+k+'_sum','{ value = prev.'+skill+' min = 0 max = 30 }'))
def average():
    start=landed=council=office=init_off=end_off=final=''
    for k,(skill,role,jobs) in SKILLS.items():
        test='has_council_position = councillor_'+role
        for group in WEIGHTS:
            start+=put(group+k+'_sum',0)+put(group+k+'_n',0)
        landed+=when('OR = { is_independent_ruler = yes highest_held_title_tier >= tier_kingdom }',record('head',k,skill))
        landed+=when(test,record('council',k,skill),'else_if')+block('else',record('vassal',k,skill))
        council+=when(test,record('council',k,skill))
        init_off+=put('tmp'+k+'_sum',0)+put('tmp'+k+'_n',0)
        office+=when('NOT = { '+test+' } OR = { '+' '.join('has_court_position = '+j+'_court_position' for j in jobs.split())+' }',record('tmp',k,skill))
        end_off+=when(V+'tmp'+k+'_n > 0',inc('office'+k+'_sum','{ value = '+V+'tmp'+k+'_sum divide = '+V+'tmp'+k+'_n }')+inc('office'+k+'_n',1)+inc('officers_'+k,V+'tmp'+k+'_n'))
        start+=put('officers_'+k,0)
        final+=put('weight',0)+put('sum',0)+put('n_'+k,0)
        for g,w in WEIGHTS.items():
            ref=V+g+k
            final+=when(ref+'_n > 0',inc('sum','{ value = '+ref+'_sum divide = '+ref+'_n multiply = '+str(w)+' }')+inc('weight',w)+inc('n_'+k,V+'officers_'+k if g=='office' else ref+'_n'))
        final+=calc('confidence_'+k,V+'n_'+k+' divide = 5 max = { value = '+V+'weight divide = 60 } max = 1')
        final+=calc(k,V+'sum divide = { value = '+V+'weight min = 1 } subtract = 12 multiply = '+V+'confidence_'+k+' add = 12')
        final+=calc('z_'+k,V+k+' subtract = 12 divide = 8 min = -1 max = 1')
    local='is_alive = yes highest_held_title_tier >= tier_county exists = capital_county scope:oumma_soc_front = { situation_sub_region_has_county = prev.capital_county }'
    court='limit = { is_alive = yes is_landed = no }\n'
    loop=landed+block('every_councillor',court+council)+block('scope:oumma_soc_front',init_off)+block('every_court_position_holder',court+office)+block('scope:oumma_soc_front',end_off)
    cleanup=''.join(rm(g+k+suffix) for k in SKILLS for g in [*WEIGHTS,'tmp'] for suffix in ['_n','_sum'])+''.join(rm('officers_'+k) for k in SKILLS)+rm('weight')+rm('sum')
    return 'save_scope_as = oumma_soc_front\n'+start+block('every_situation_sub_region_participant','limit = { '+local+' }\n'+loop)+final+cleanup
def equilibrium():
    vals=[V+k for k in SKILLS]
    s=calc('capacity',' add = '.join(vals)+' divide = 5')
    s+=calc('gap',' min = '.join(vals)+' subtract = { value = '+' max = '.join(vals)+' }')
    s+=put('candidate',1)
    s+=when('OR = { '+' '.join(V+'confidence_'+k+' < 0.6' for k in SKILLS)+' }',put('candidate',0))
    s+=when(V+'capacity < 10',put('candidate',2),'else_if')
    s+=when(V+'capacity >= 14 '+V+'gap <= 5',put('candidate',3),'else_if')
    for i,k in enumerate(SKILLS,4):
        s+=when(V+'gap >= 8 '+V+k+' >= 16 '+' '.join(V+k+' >= { value = '+V+j+' add = 3 }' for j in SKILLS if k!=j),put('candidate',i),'else_if')
    s+=when('NOT = { has_variable = oumma_soc_state }',put('state',0))
    s+=when(V+'candidate = 0',put('state',0))+when('has_variable = oumma_soc_old '+V+'old = '+V+'candidate',put('state',V+'candidate'),'else_if')
    return s+put('old',V+'candidate')
def changes():
    s=''
    for ind,coeff in COEF.items():
        s+=calc('impact_'+ind,'0 '+' '.join('add = { value = '+V+'z_'+k+' multiply = '+str(w)+' }' for k,w in coeff.items()))
        s+=put('prev_'+ind,'oumma_front_'+ind)
        s+=put('goal_'+ind,'oumma_front_'+ind+'_target')
    return s+put('version',1)
def history():
    s=''
    for i in range(8,1,-1):
        s+=when('has_variable = oumma_soc_year'+str(i-1),''.join(put(j+str(i),V+j+str(i-1)) for j in ['year','from','to']))
    return s+put('year1','current_year')+put('from1','var:oumma_last_phase')+put('to1','$NEXT$')
def variants():
    s=''
    for key,opts in [('holy_war_won',[(5,'command'),(3,'accord')]),('muslim_civil_war',[(3,'accord')])]:
        trig='trigger_sub_region_catalyst = oumma_catalyst_'+key
        body=''.join(when('has_variable = oumma_soc_state '+V+'state = '+str(n),trig+'_'+suffix+'\n','else_if' if ix else 'if') for ix,(n,suffix) in enumerate(opts))
        s+=block('oumma_soc_'+key+'_effect',body+block('else',trig+'\n'))
    return s
def roster():
    s=put('free',1)
    for k in MOVES:
        s+=calc('mv_change_'+k,'0')
        s+=when('has_variable = oumma_soc_mv_prev_'+k,calc('mv_change_'+k,'oumma_mv_share_'+k+' subtract = '+V+'mv_prev_'+k))
        s+=put('mv_prev_'+k,'oumma_mv_share_'+k)
        s+=f'change_variable = {{ name = oumma_soc_free subtract = oumma_mv_share_{k} }}\n'
    pick=''
    for k in MOVES:
        s+=rm('delegate_'+k+'_1')+rm('delegate_'+k+'_2')+rm('delegate_'+k+'_3')
        assign=''
        for idx in range(1,4):
            field=f'delegate_{k}_{idx}'
            assign+=when('NOT = { has_variable = oumma_soc_'+field+' }',put(field,'prev'),'if' if idx==1 else 'else_if')
        pick+=when('var:oumma_movement ?= flag:'+k,block('scope:oumma_soc_front',
            when('NOT = { var:oumma_leader_'+k+' ?= prev }',assign)))
    s+='save_scope_as = oumma_soc_front\n'
    s+=block('every_situation_sub_region_participant','limit = { is_alive = yes highest_held_title_tier >= tier_county has_variable = oumma_movement exists = capital_county scope:oumma_soc_front = { situation_sub_region_has_county = prev.capital_county } }\n'+pick)
    return s+calc('free',V+'free min = 0 max = 1')
def generate():
    text=block('oumma_soc_bilan_effect',roster()+average()+equilibrium()+changes())
    text+=block('oumma_soc_delta_effect',''.join(calc('delta_'+i,'oumma_front_'+i+' subtract = '+V+'prev_'+i) for i in COEF))
    text+=block('oumma_soc_archive_effect',history())+variants()
    text+=block('oumma_soc_reset_effect',''.join(rm(k) for k in ['old','version','state']+['impact_'+i for i in COEF]+['delta_'+i for i in COEF]+['mv_prev_'+k for k in MOVES]+['delegate_'+k+'_'+str(n) for k in MOVES for n in range(1,4)]))
    out=['\ufeff# Generated by tools/gen/gen_oumma_society.py']
    depth=0
    for line in text.splitlines():
        out.append('\t'*(depth-int(line.startswith('}')))+line)
        depth+=line.count('{')-line.count('}')
    assert depth==0
    (ROOT/'mod/common/scripted_effects/oumma_society_effects.txt').write_text('\n'.join(out)+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':
    generate()
