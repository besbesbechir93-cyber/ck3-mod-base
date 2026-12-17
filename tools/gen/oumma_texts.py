"""Paired text for the regional situation."""
SCENES={
'caliphate':("Les émissaires du calife trouvent les portes des palais ouvertes. Au prône du vendredi, un même nom résonne des villes du littoral aux bourgs de l’intérieur. Encore faut-il que les émirs obéissent au retour des messagers.",
"The caliph’s envoys find the palace gates open. At Friday prayers the same name rings out in distant towns. Whether the emirs obey once the messengers have gone is another matter."),
'coexistence':("Dans les souks, les marchands se querellent sur le prix de la soie. De part et d’autre des remparts, leurs protecteurs ont trop à perdre à laisser une querelle de voisinage tourner à la guerre.",
"In the souks, merchants quarrel over the price of silk. On either side of the walls, their patrons stand to lose too much to let a neighbour’s quarrel turn to war."),
'fragmentation':("On reçoit les envoyés du calife avec tous les honneurs. Quant aux ordres qu’ils apportent, chaque émir entend en juger lui-même. Déjà, dans les ateliers monétaires, on prépare de nouveaux coins.",
"The caliph’s envoys are received with every honour. As for the orders they bear, each emir means to judge for himself. Already the mints are cutting new dies."),
'sultans':("Les cavaliers qui gardaient hier les marches campent aujourd’hui aux portes du palais. Avant de donner son avis au conseil, chacun attend que le maître de l’armée ait parlé.",
"The horsemen who guarded the marches yesterday now camp at the palace gates. In council, all wait for the commander of the host to speak first."),
'crisis':("Aux portes de la ville, des familles attendent qu’on leur ouvre. Le grain se fait rare et les soldats réclament leur solde. À qui le prince sacrifiera-t-il ses dernières réserves ?",
"Families wait outside the city gates. Grain grows scarce and the soldiers clamour for their pay. On whom will the ruler spend the last of the treasury?"),
'renewal':("Un maître a rouvert son école. Parmi les premiers à lui confier leurs fils figurent deux émirs dont les pères se faisaient la guerre. Dans la cour, les maçons posent déjà les fondations d’une bibliothèque.",
"A teacher has reopened his school. Among the first to entrust their sons to him are two emirs whose fathers fought each other. In the courtyard, masons are laying the foundations of a library.")}
STORIES={
'legitimists':("Pour ces fidèles du calife, le serment prêté par les pères oblige encore les fils. Ils demandent aux princes de reconnaître un arbitre commun.","To the caliph’s loyalists, the oath sworn by the fathers still binds the sons. They call upon the princes to accept a common arbiter."),
'emirs':("Lever l’impôt, choisir son héritier, rendre la justice… Les émirs entendent exercer chez eux les droits que la cour leur conteste.","To levy taxes, choose an heir and dispense justice… The emirs claim for themselves the rights the court would deny them."),
'ghazis':("Ils connaissent les cols où l’ennemi peut passer. En échange de leur service aux frontières, les ghazis réclament voix au conseil des princes.","They know the passes an enemy might take. In return for guarding the frontier, the ghazis demand a voice in the councils of princes."),
'ulema':("Qui instruira le fils du marchand et qui jugera son litige ? Les oulémas cherchent des protecteurs capables de doter les écoles et de défendre les juges.","Who will teach the merchant’s son and hear his case? The scholars seek patrons willing to endow schools and stand by their judges."),
'protected':("Les anciens des communautés ont conservé les chartes scellées par les princes d’autrefois. Ils viennent en demander la confirmation à leurs héritiers.","The elders have kept the charters sealed by rulers long dead. Now they come to ask their heirs to honour those promises.")}
def val(k,fmt='1'):
    return "[SituationSubRegion.MakeScope.Var('oumma_soc_"+k+"').GetValue|"+fmt+"]"
def ready(k):
    return "[SelectLocalization( SituationSubRegion.MakeScope.Var('oumma_soc_version').IsSet, '"+k+"', 'OUMMA_PENDING' )]"
def install(L,PH,MOVEMENTS):
    def t(k,fr,en): L['OUMMA_'+k]=(fr,en)
    for k,fr,en in [
        ('TAB_DETAILS','Phases','Phases'),('TAB_HISTORY','Chronique','Chronicle'),('TAB_CATALYSTS','Catalyseurs','Catalysts'),
        ('VISION','Issue possible','Possible outcome'),('RETURN','Revenir au présent','Back to the present'),
        ('FOLD','Refermer','Close'),('VIEW','Détails','View movement'),
        ('PENDING','En attente du bilan régional','Awaiting the regional review'),
        ('UI_JOIN_TT','Soutenez un mouvement dans le front de votre capitale ou retirez votre appui.','Back a movement in your capital’s region or withdraw your support.'),
        ('WINDOW_JOIN_MOVEMENT','Choisir mon allégeance','Choose my allegiance'),
        ('HOME_NOTE','Seuls les dirigeants éligibles peuvent changer d’allégeance sur le front de leur capitale.','Eligible rulers can change allegiance in the region of their capital.'),
        ('LEDGER','Les annales de [SituationSubRegion.GetNameNoTooltip]','Annals of [SituationSubRegion.GetNameNoTooltip]'),
        ('CHRONICLE_HINT','Les huit derniers changements de phase, du plus récent au plus ancien.','The last eight changes of phase, most recent first.'),
        ('NO_HISTORY','Les chroniqueurs n’ont encore consigné aucun changement de phase dans cette région.','The chroniclers have yet to record a change of phase in this region.'),
        ('POSSIBLE','Ce qui peut faire basculer la région','What may turn the tide'),
        ('CATALYST_HINT','À gauche, les points par occurrence. À droite, le nombre de faits recensés. Les variantes d’un même fait sont exclusives.','Points per occurrence appear on the left and recorded occurrences on the right. Only one variant applies per event.'),
        ('EMPTY','Aucun catalyseur répertorié pour cette issue.','No catalysts are listed for this outcome.'),
        ('SCORE','[FutureSituationPhase.GetProgress] / [FutureSituationPhase.GetTakeoverPoints] points','[FutureSituationPhase.GetProgress] / [FutureSituationPhase.GetTakeoverPoints] points'),
        ('FAVOURITE','En tête · [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetName]','Leading · [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetName]'),
        ('DESTINATION','Vers [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetName]','Towards [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetName]'),
        ('UI_CURRENT','En cours · [SituationPhaseType.GetName]','In progress · [SituationPhaseType.GetName]'),
        ('UI_FORECAST','Si cette phase l’emporte','If this phase prevails'),
        ('INSTITUTIONS',ready('OUMMA_STATE_1'),ready('OUMMA_STATE_1')),
        ('FREE','Poids politique sans affiliation  '+val('free','0%'),'Unaffiliated political weight  '+val('free','0%'))]:
        t(k,fr,en)
    count='×[SituationPhase.GetNumCompletionsOfCatalystForPhase( SituationWindow.GetSelectedOrLeadingFuturePhaseType, SituationCatalystEntry.GetCatalyst )]'
    t('TIMES',count,count)
    for i in range(1,9):
        def phase(field):return "[Localize( Concatenate( 'oumma_phase_', SituationSubRegion.MakeScope.Var('oumma_soc_"+field+str(i)+"').GetFlagName ) )]"
        line='#V '+val('year'+str(i),'0')+'#!   '+phase('from')+'  →  #high '+phase('to')+'#!'
        t('LOG_'+str(i),line,line)
    states=[('Bilan provisoire','Provisional assessment'),('Pouvoirs partagés','Shared power'),('Institutions fragiles','Frail institutions'),('Institutions harmonieuses','Institutions in harmony'),('Ascendant diplomatique','Diplomatic ascendancy'),('Ascendant militaire','Military ascendancy'),('Ascendant administratif','Administrative ascendancy'),('Ascendant des réseaux de cour','Court networks prevail'),('Ascendant des savants','Scholarly ascendancy')]
    for i,(fr,en) in enumerate(states):
        t('BAL_'+str(i),fr,en)
        if i:
            other='OUMMA_STATE_'+str(i+1) if i<8 else 'OUMMA_BAL_0'
            link=f"[SelectLocalization( EqualTo_CFixedPoint( SituationSubRegion.MakeScope.Var('oumma_soc_state').GetValue, '(CFixedPoint){i}' ), 'OUMMA_BAL_{i}', '{other}' )]"
            t('STATE_'+str(i),link,link)
    names=[['Diplomatie','Martialité','Intendance','Intrigue','Érudition'],['Diplomacy','Martial','Stewardship','Intrigue','Learning']]
    def line(lang):
        return '  ·  '.join(n+' #V '+val(k,'0')+'#!' for k,n in zip('dmire',names[lang]))
    t('SKILLS',line(0),line(1))
    def cov(i):
        return '\n'.join(n+'  '+val(k)+'   ('+val('n_'+k,'0')+' • '+val('confidence_'+k,'0%')+')' for k,n in zip('dmire',names[i]))
    t('COVERAGE','Capacité '+val('capacity')+'  ·  Écart '+val('gap')+'\nContributeurs et fiabilité par discipline\n'+cov(0),'Capacity '+val('capacity')+'  ·  Spread '+val('gap')+'\nContributors and confidence by skill\n'+cov(1))
    t('INSTITUTIONS_TT','#T Le juste milieu#!\nDirigeants 30 %, conseillers 35 %, autres seigneurs 20 %, officiers 15 %. Les charges vacantes sont exclues. Deux bilans concordants confirment un nouvel équilibre.\n\n'+ready('OUMMA_COVERAGE'),'#T The middle path#!\nRulers 30%, councillors 35%, other lords 20%, officers 15%. Vacant offices are excluded. Two consecutive reviews confirm a shift in the balance.\n\n'+ready('OUMMA_COVERAGE'))
    for k,fr,en in [('cohesion','Diplomatie et érudition','Diplomacy and learning'),('authority','Diplomatie, intrigue et martialité','Diplomacy, intrigue and martial skill'),('prosperity','Intendance et érudition','Stewardship and learning'),('pressure','Résistance militaire et diplomatique','Military and diplomatic resistance')]:
        delta=val('delta_'+k,'1' if k=='pressure' else '+=1')
        t('CHANGE_'+k,'Dernier bilan  '+delta,'Last review  '+delta)
        if k=='pressure':
            fr+=' (une baisse est favorable)'
            en+=' (lower is better)'
        t('FACT_'+k,fr+'  '+val('impact_'+k,'+=1')+'\nCible  '+val('goal_'+k)+' / 100\nVariation observée  '+delta,en+'  '+val('impact_'+k,'+=1')+'\nTarget  '+val('goal_'+k)+' / 100\nObserved change  '+delta)
        key='OUMMA_IND_TT_'+k
        L[key]=tuple(x+'\n\n'+ready('OUMMA_FACT_'+k) for x in L[key])
    for m in MOVEMENTS:
        k=m['key']
        t('STORY_'+k,*STORIES[k])
        t('WEIGHT_'+k,'Évolution  '+val('mv_change_'+k,'+=1%'),'Change  '+val('mv_change_'+k,'+=1%'))
        def impact(i):
            return '  ·  '.join('$OUMMA_IND_NAME_'+code+'$ '+f'{v:+}' for code,v in m['push'].items())
        t('INFLUENCE_'+k,'#high $oumma_phase_'+m['phase']+'$#!\nÀ plein soutien, effet sur les cibles\n'+impact(0)+'\nL’effet est proportionnel au poids politique.','#high $oumma_phase_'+m['phase']+'$#!\nTarget effects at full support\n'+impact(1)+'\nScales with political weight.')
        L['OUMMA_MV_TT_'+k]=tuple(x+'\n\n$OUMMA_INFLUENCE_'+k+'$\n$OUMMA_MV_LEADER_LINE_'+k+'$' for x in STORIES[k])
    t('VIEW','Détails','Details')
    t('RECENT','Dernières contributions','Recent contributions')
    t('NO_RECORDS','Aucun fait consigné pour cette issue.','No entries for this outcome yet.')
    t('COMPACT','Réduire','Collapse')
    t('EXPAND','Les fronts','Show fronts')
    t('UNMEASURED','Aucun soutien mesurable','No measurable support')
    t('FREE_VALUE',*L['OUMMA_FREE'])
    free="[SelectLocalization( GreaterThan_CFixedPoint( SituationSubRegion.MakeScope.Var('oumma_mv_total').GetValue, '(CFixedPoint)0' ), 'OUMMA_FREE_VALUE', 'OUMMA_UNMEASURED' )]"
    t('FREE',free,free)
    for k,fr,en in [('holy_war_won_command','Victoire sous l’ascendant des chefs de guerre','Victory under military ascendancy'),('holy_war_won_accord','Victoire sous des institutions harmonieuses','Victory under harmonious institutions'),('muslim_civil_war_accord','Guerre fratricide contenue par les institutions','Civil strife tempered by strong institutions')]:
        L['oumma_catalyst_'+k]=(fr,en)
        L['oumma_catalyst_'+k+'_desc']=(fr,en)
    t('FUTURE_PHASE_TT',*[f"#T [FutureSituationPhase.GetType.GetNameNoTooltip]#!\n$OUMMA_SCORE$\n\n[FutureSituationPhase.GetType.GetDesc]\n\n#weak {msg}#!" for msg in ('Cliquez pour examiner cette issue.','Click to examine this outcome.')])
