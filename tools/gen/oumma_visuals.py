"""Regional iconography, using existing textures and texticons from CK3."""
from gen_situation import ICON
from oumma_texts import val

# One symbol for each indicator across all panels.
SIGIL = {
    'cohesion':'currencies/house_unity/harmonious',
    'authority':'kingdom_crown',
    'prosperity':'modifiers/county_modifier_prosperity_positive',
    'pressure':'character_interactions/declare_war_interaction',
}
RULES = {
    'caliphate': [('authority','≥',65),('cohesion','≥',50)],
    'coexistence': [('prosperity','≥',60),('pressure','<',40)],
    'fragmentation': [('cohesion','<',35)],
    'sultans': [('pressure','≥',55)],
    'crisis': [('pressure','≥',75),('prosperity','<',25)],
    'renewal': [('authority','≥',50),('prosperity','≥',50)],
}
# Catalyst names use a single inline symbol, both in the list and in history.
SYMBOLS = {
    'alliance_icon':'arbitration peaceful_exchange front_aided',
    'kingdom_icon':'caliph_strong dar_al_islam_founded cond_caliphate',
    'death_icon':'caliph_died hegemon_lost',
    'dynasty_house_unity_harmonious':'front_consolidated unity_high',
    'dynasty_house_unity_divided':'front_divided unity_low cond_fragmentation caliph_weak',
    'struggle_persia_phase_unrest':'cond_crisis front_collapse',
    'struggle_iberia_phase_compromise':'cond_coexistence dhimmi_charter',
    'struggle_persia_phase_ending_foundation':'cond_renewal',
    'war_icon':'cond_sultans conquest_by_outsider infidel_pressure holy_war_lost steppe_invasion',
    'skill_martial_icon':'holy_war_won holy_war_won_command holy_war_won_accord',
    'faction_icon':'dhimmi_unrest mamluk_revolt muslim_civil_war muslim_civil_war_accord',
    'skill_learning_icon':'scholar_patronage',
    'gold_icon':'trade_flourish',
    'building_icon':'waqf_founded',
    'time_icon':'phase_fatigue',
    'camp_travel_short_icon':'hajj_caravan',
}
# Two legible examples and the full participant-group tooltip below.
SAMPLES = {
    'caliphate': [('kingdom_icon','Dirigeants musulmans','Muslim rulers','Opinion des vassaux','Vassal opinion','#P +5#!'),
                  ('opinion_icon','Communautés protégées','Protected communities','Opinion générale','General opinion','#N −5#!')],
    'coexistence':[('religious_icon','Musulmans et protégés','Muslims and protected subjects','Autres fois','Other faiths’ opinion','#P +10#!'),
                   ('gold_icon','Musulmans et protégés','Muslims and protected subjects','Taxes commerciales','Commerce taxes','#P +10%#!')],
    'fragmentation':[('kingdom_icon','Dirigeants musulmans','Muslim rulers','Opinion des vassaux','Vassal opinion','#N −10#!'),
                     ('gold_icon','Dirigeants musulmans','Muslim rulers','Coût des mercenaires','Mercenary hire cost','#P −15%#!')],
    'sultans':[('skill_martial_icon','Sultans et hégémon','Sultans and hegemon','Efficacité des chevaliers','Knight effectiveness','#P +10%#!'),
               ('kingdom_icon','Émirs','Emirs','Opinion des vassaux','Vassal opinion','#N −5#!')],
    'crisis':[('stress_icon','Dirigeants musulmans','Muslim rulers','Gain de stress','Stress gain','#N +10%#!'),
              ('gold_icon','Musulmans et protégés','Muslims and protected subjects','Impôts','Taxes','#N −10%#!')],
    'renewal':[('skill_learning_icon','Dirigeants musulmans','Muslim rulers','Expérience de mode de vie','Lifestyle experience','#P +5%#!'),
               ('agricultural_tax_icon','Dirigeants musulmans','Muslim rulers','Croissance de la prospérité','Prosperity growth','#P +15%#!')],
}
def install(L,moves):
    def t(k,fr,en=None):
        L['OUMMA_'+k]=(fr,fr if en is None else en)
    # Short public mottos. The longer account is available on hover.
    t('STORY_legitimists','« Le serment de nos pères lie encore leurs fils. »','“The oath our fathers swore still binds their sons.”')
    t('STORY_emirs','« Que chaque émir rende justice en ses terres. »','“Let each emir dispense justice in his own lands.”')
    t('STORY_ghazis','« Qui garde les marches doit être entendu au conseil. »','“Those who guard the marches deserve a voice in council.”')
    t('STORY_ulema','« Donnez au juge son siège et au maître son école. »','“Give the judge his seat and the teacher his school.”')
    t('STORY_protected','« Que le prince renouvelle les chartes de ses aïeux. »','“Let the prince renew the charters of his forebears.”')
    t('PERIOD','Depuis le [SituationPhase.GetStartDate.GetStringLong]','Since [SituationPhase.GetStartDate.GetStringLong]')
    t('ANNALS','Changements de phase','Changes of phase')
    t('NO_HISTORY','Ici commence la chronique de ce front.','Here begins the chronicle of this land.')
    t('RECENT_REGION','Au fil des jours','Deeds of this age')
    t('NO_FACTS','La plume du chroniqueur demeure au repos.','The chronicler’s pen lies idle.')
    t('RECENT','Faits récents','Recent deeds')
    t('CONTRIBUTION','Influence du mouvement','Movement influence')
    t('SHIFT_TT','Variation du poids politique depuis le dernier bilan.','Change in political weight since the last review.')
    t('FACES','Partisans','Supporters')
    t('FACT','Fait déclencheur','Catalyst')
    t('CATALYST_HINT','Chaque fait rapporte les points indiqués. Le trait doré marque ceux qui se sont déjà produits. Survolez une ligne pour en connaître les conditions.',
      'Each occurrence earns the points shown. A gold mark denotes deeds already recorded. Hover over a row to see its conditions.')
    t('REQUIREMENTS','Conditions de progression','Conditions for progress')
    t('ORIGINS','Fondements de la phase','What sustains this phase')
    t('NOW','Valeur','Current')
    t('NEED','Seuil','Target')
    t('OUTCOME','Effets attendus','Expected effects')
    t('IN_FORCE','Effets en vigueur','Effects in force')
    t('MET','Condition remplie','Condition met')
    t('UNMET','Condition non remplie','Condition unmet')
    t('RULE_NOTE_renewal','Après une crise ou une fragmentation, un seul seuil suffit.','After Crisis or Fragmentation, either threshold suffices.')
    t('RULE_NOTE_crisis','Un seul des deux seuils suffit.','Either threshold suffices.')
    t('RULE_NOTE_sultans','Il faut aussi un souverain musulman indépendant de rang royal ou supérieur.','An independent Muslim ruler of king rank or higher is also required.')
    for k in SIGIL:
        delta=val('delta_'+k,'=1' if k=='pressure' else '+=1')
        t('CHANGE_'+k,delta)
    for phase,conds in RULES.items():
        for i,(k,op,threshold) in enumerate(conds):
            key=('ALT_' if i else 'RULE_')+'oumma_phase_'+phase
            t(key,"[SituationSubRegion.MakeScope.Var('oumma_"+k+"').GetValue|1]")
            t('TEST_'+phase+str(i),op+' '+str(threshold))
        for i,(ic,gfr,gen,fr,en,amt) in enumerate(SAMPLES[phase]):
            suffix=str(i)+'_oumma_phase_'+phase
            t('BENEFIT_'+suffix,'@'+ic+'!  '+fr,'@'+ic+'!  '+en)
            t('WHO_'+suffix,gfr,gen)
            t('AMOUNT_'+suffix,amt)
    for i in range(1,9):
        t('YEAR_'+str(i),val('year'+str(i),'0'))
        def ph(side):
            return "[Localize( Concatenate( 'oumma_phase_', SituationSubRegion.MakeScope.Var('oumma_soc_"+side+str(i)+"').GetFlagName ) )]"
        t('LOG_'+str(i),ph('from')+'   →   #high '+ph('to')+'#!')
    for m in moves:
        k=m['key']
        t('SHIFT_'+k,val('mv_change_'+k,'+=1%'))
        for ind in m['push']:
            fmt='=1' if ind=='pressure' else '+=1'
            t('IMPACT_'+k+'_'+ind,"[SituationSubRegion.MakeScope.ScriptValue('oumma_contribution_"+k+"_"+ind+"')|"+fmt+"]")
        t('GOAL_'+k,'$oumma_phase_'+m['phase']+'$')
    for phase in RULES:
        m=next((m for m in moves if m['phase']==phase),None)
        t('SUPPORT_oumma_phase_'+phase, 'Soutiens    #high '+m['fr']+'#!' if m else 'Aucun mouvement ne réclame la crise.',
          'Backed by    #high '+m['en']+'#!' if m else 'No movement calls for a crisis.')
    compact={
        'cond_caliphate':('Les émirs se rallient au calife','Emirs rally to the caliph'),
        'cond_coexistence':('Les souks prospèrent en paix','Markets prosper in peace'),
        'cond_fragmentation':('Les serments se défont','Oaths unravel'),
        'cond_sultans':('Les marches réclament un défenseur','The marches call for a defender'),
        'cond_crisis':('La région vacille','The region falters'),
        'cond_renewal':('Les cités se relèvent','The cities recover'),
        'phase_fatigue':('Une époque touche à sa fin','An age draws to a close'),
        'holy_war_won_command':('Victoire des chefs de guerre','The commanders triumph'),
        'holy_war_won_accord':('Victoire dans la concorde','Victory in concord'),
        'muslim_civil_war_accord':('Guerre civile contenue','Civil war contained'),
    }
    from movements import PHASE_RULES
    for phase,(_,fr,en) in PHASE_RULES.items():
        key='oumma_catalyst_cond_'+phase+'_desc'
        L[key]=('#T Bilan annuel#!\n'+fr+'\n\nSi ces conditions sont réunies, la région progresse vers la phase #high $oumma_phase_'+phase+'$#!.',
                '#T Annual review#!\n'+en+'\n\nMeeting these conditions brings the region closer to #high $oumma_phase_'+phase+'$#!.')
    for ic,items in SYMBOLS.items():
        for item in items.split():
            key='oumma_catalyst_'+item
            prev=L[key]
            L[key]=tuple('@'+ic+'!  '+s for s in compact.get(item,prev))

def rules(render):
    rows=[]
    for phase,conds in RULES.items():
        body=[]
        for i,(k,op,threshold) in enumerate(conds):
            cmp='LessThan_CFixedPoint' if op=='<' else 'GreaterThanOrEqualTo_CFixedPoint'
            test=cmp+"( SituationSubRegion.MakeScope.Var('oumma_"+k+"').GetValue, '(CFixedPoint)"+str(threshold)+"' )"
            body.append(render("criterion",ind=k,tex=SIGIL[k],compare=test,threshold=phase+str(i),
                               value=('ALT_' if i else 'RULE_')+'oumma_phase_'+phase))
        if phase in ['crisis','renewal','sultans']:
            body.append('text_multi = { text = "OUMMA_RULE_NOTE_'+phase+'" layoutpolicy_horizontal = expanding max_width = 464 autoresize = yes using = Font_Size_Small }')
        rows.append('vbox = {\nlayoutpolicy_horizontal = expanding\nspacing = 4\nvisible = "[EqualTo_string( SituationPhaseType.GetKey, \'oumma_phase_'+phase+'\' )]"\n'+'\n'.join(body)+'\n}')
    return '\n'.join(rows)
def contributions(render,m):
    return '\n'.join(render('impact',ind=ind,key=m['key'],tex=SIGIL[ind]) for ind in m['push'])
def transition(render,i):
    seals=[]
    for k,tex in ICON.items():
        test="EqualTo_string( SituationSubRegion.MakeScope.Var('oumma_soc_to"+str(i)+"').GetFlagName, '"+k+"' )"
        seals.append('icon = { parentanchor = center size = { 31 31 } texture = "'+tex+'" visible = "['+test+']" alwaystransparent = yes }')
    return render('transition',index=str(i),seals='\n'.join(seals))
