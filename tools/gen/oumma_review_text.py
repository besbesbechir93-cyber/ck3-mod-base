"""Bilingual front and movement copy, evaluated on the regional widget."""
from oumma_display import V, STEPS, OBSERVED, CONFIRMED
from oumma_texts import val

SKILLS = {
'd': ('Diplomatie','Diplomacy','Resserre les liens, affermit l’autorité et réduit la pression.','Strengthens cohesion and authority and eases pressure.'),
'm': ('Martialité','Martial','Les chefs de guerre renforcent l’autorité et contiennent la pression.','Commanders bolster authority and hold pressure in check.'),
'i': ('Intendance','Stewardship','Les intendants avisés favorisent la prospérité.','Able stewards foster prosperity.'),
'r': ('Intrigue','Intrigue','Les réseaux de cour renforcent l’autorité.','Court networks bolster authority.'),
'e': ('Érudition','Learning','Les savants favorisent la cohésion et la prospérité.','Scholars foster cohesion and prosperity.')}
GRADES = [('Terrible','Terrible'),('Faible','Poor'),('Moyen','Average'),('Bon','Good'),('Excellent','Excellent')]
BANNERS = {'legitimists':('Légitimistes','Legitimists'),'emirs':('Émirs','Emirs'),'ulema':('Oulémas','Ulema'),
           'ghazis':('Ghazis','Ghazis'),'protected':('Protégés','Protected')}
METRICS = {
'cohesion': ('La paix entre les émirs unit le front. Les luttes intestines le divisent.',
             'Peace among the emirs binds the region together. Civil wars divide it.',
             'Sous 35, la fragmentation progresse. À partir de 50, une autorité de 65 permet au califat de progresser.',
             'Below 35, Fragmentation advances. At 50 or more, Authority of at least 65 also lets the Caliphate advance.'),
'authority':('Le prestige du calife et les charges de cadi et de mufti donnent force à ses arrêts.',
             'The caliph’s standing and the service of qadis and muftis lend weight to his decrees.',
             'Dès 65 avec au moins 50 de cohésion, le califat progresse.',
             'At 65 or more with at least 50 Cohesion, the Caliphate advances.'),
'prosperity':('Les fondations pieuses enrichissent les villes. Les invasions ruinent les campagnes.',
              'Charitable endowments enrich the towns. Invasions ravage the countryside.',
              'Sous 25, la crise progresse. Dès 60, une pression inférieure à 40 favorise la coexistence.',
              'Below 25, Crisis advances. At 60 or more, Pressure below 40 favours Coexistence.'),
'pressure':('Les guerres et les invasions éprouvent les marches. Une baisse est favorable.',
            'Wars and invasions strain the marches. Lower pressure is favourable.',
            'Dès 55, un souverain musulman indépendant de rang royal ou supérieur favorise les sultans. Dès 75, la crise progresse.',
            'At 55 or more, an independent Muslim king or emperor favours the Sultans. At 75 or more, Crisis advances.')}
def sel(test,yes,no):
    return "[SelectLocalization( "+test+", 'OUMMA_"+yes+"', 'OUMMA_"+no+"' )]"
def review_text(L,movements):
    def t(key,a,b=None):
        L['OUMMA_'+key]=(a,a if b is None else b)
    t('PENDING','Le conseil n’a pas encore siégé.','The council has yet to convene.')
    t('FIRST_TT','Le premier bilan annuel révélera les talents des cours du front.',
      'The first annual review will reveal the talents of the region’s courts.')
    t('BAL_0','Témoignages insuffisants','Too few reports')
    t('CANDIDATE','$OUMMA_NOM_1$')
    for i in range(1,9):
        t('NOM_'+str(i),sel(f"EqualTo_CFixedPoint( {V.format('candidate')}, '(CFixedPoint){i}' )",'BAL_'+str(i),'NOM_'+str(i+1) if i<8 else 'BAL_0'))
    t('CONFIRM',sel(OBSERVED,'EVIDENCE','INSUFFICIENT'))
    t('EVIDENCE',sel(CONFIRMED,'SETTLED','WAITING'))
    t('INSUFFICIENT','0 / 2   ·   Fiabilité insuffisante','0 / 2   ·   Insufficient confidence')
    t('WAITING','1 / 2   ·   À confirmer au prochain bilan','1 / 2   ·   Awaiting the next review')
    t('SETTLED','2 / 2   ·   Équilibre confirmé','2 / 2   ·   Confirmed by the council')
    t('WHY',sel(OBSERVED,'WHY_REVIEW','WHY_LOW'))
    t('WHY_REVIEW',sel(CONFIRMED,'WHY_DONE','WHY_ONE'))
    t('WHY_ONE','Le conseil doit rendre le même avis au prochain bilan annuel. En attendant, l’état déjà confirmé reste en vigueur.',
      'The next annual review must reach the same verdict. Any previous confirmed state remains in force until then.')
    t('WHY_DONE','Deux avis concordants ont confirmé cette orientation.','Two matching annual reviews have confirmed this outlook.')
    t('WHY_LOW','Au moins une discipline a moins de 60 % de fiabilité. Survolez chaque discipline pour repérer les charges à pourvoir.',
      'At least one skill has less than 60% confidence. Hover over each skill to see where the council lacks support.')
    t('NO_STATE','Aucun état confirmé','No confirmed state')
    t('ACTIVE',sel("GreaterThan_CFixedPoint( "+V.format("state")+", '(CFixedPoint)0' )","STATE_1","NO_STATE"))
    t('NONE','Sans données','No reports')
    t('INSTITUTIONS_TT',
      '#T $OUMMA_CANDIDATE$#!\n$OUMMA_CONFIRM$\n$OUMMA_WHY$\n\nEn vigueur    #high $OUMMA_ACTIVE$#!\nMoyenne    #V '+val('capacity')+'#!    Écart    #V '+val('gap')+'#!\n\n#high Le juste milieu#!\nSous 10 de moyenne, les institutions sont fragiles. À partir de 14 avec un écart maximal de 5, elles sont harmonieuses. Une discipline prend l’ascendant dès 16 avec 3 points d’avance et un écart global d’au moins 8, si la moyenne atteint 10.\n\nL’harmonie atténue les effets des guerres civiles. L’ascendant militaire renforce les sultans après une victoire en guerre sainte.',
      '#T $OUMMA_CANDIDATE$#!\n$OUMMA_CONFIRM$\n$OUMMA_WHY$\n\nIn force    #high $OUMMA_ACTIVE$#!\nAverage    #V '+val('capacity')+'#!    Spread    #V '+val('gap')+'#!\n\n#high The middle path#!\nAn average below 10 means frail institutions. An average of at least 14 with a spread of at most 5 brings harmony. With an average of at least 10, a skill of 16 or more can prevail if it leads by 3 and the overall spread is at least 8.\n\nHarmony softens the effects of civil war. Military ascendancy strengthens the Sultans after a holy war victory.')
    for i,pair in enumerate(GRADES):
        t('RANK_'+str(i),*pair)
    for k,(fr,en,msgfr,msgen) in SKILLS.items():
        t('SKILL_'+k,fr,en)
        t('GRADE_'+k,sel(f"GreaterThan_CFixedPoint( {V.format('n_'+k)}, '(CFixedPoint)0' )",'RANK_'+k+'4','NONE'))
        for i in range(4,0,-1):
            t('RANK_'+k+str(i),sel(f"GreaterThanOrEqualTo_CFixedPoint( {V.format(k)}, '(CFixedPoint){STEPS[i]}' )",'RANK_'+str(i),'RANK_'+k+str(i-1) if i>1 else 'RANK_0'))
        title='#T $OUMMA_SKILL_'+k+'$   ·   $OUMMA_GRADE_'+k+'$#!\n'
        t('SKILL_TT_'+k,title+msgfr+'\n\nContributeurs    #V '+val('n_'+k,'0')+'#!    Fiabilité    #V '+val('confidence_'+k,'0%')+'#!\nDirigeants 30 % · Conseillers 35 %\nAutres seigneurs 20 % · Officiers 15 %\nLes charges vacantes sont exclues. Si les témoignages sont rares, le calcul rapproche la note de 12.\n\n#high Niveaux#!    0 · 4 · 8 · 12 · 16\nTerrible · Faible · Moyen · Bon · Excellent',
          title+msgen+'\n\nContributors    #V '+val('n_'+k,'0')+'#!    Confidence    #V '+val('confidence_'+k,'0%')+'#!\nRulers 30% · Councillors 35%\nOther lords 20% · Officers 15%\nVacant offices are excluded. When few contribute, the score is drawn towards 12.\n\n#high Levels#!    0 · 4 · 8 · 12 · 16\nTerrible · Poor · Average · Good · Excellent')
    for k,words in METRICS.items():
        fmt='1' if k=='pressure' else '+=1'
        top="#T $OUMMA_IND_NAME_"+k+"$    [SituationSubRegion.MakeScope.Var('oumma_"+k+"').GetValue|1] / 100#!\n"
        detail=sel("SituationSubRegion.MakeScope.Var('oumma_soc_version').IsSet",'BREAK_'+k,'PENDING')
        t('IND_TT_'+k,*[top+words[i]+'\n\n'+detail+'\n\n#high '+('Au bilan annuel','At the annual review')[i]+'#!\n'+words[2+i] for i in (0,1)])
        t('BREAK_'+k,*[f"{goal}    #V "+val('goal_'+k)+"#! / 100\n"+delta+"    "+val('delta_'+k,fmt)+"\n"+courts+"    "+val('impact_'+k,fmt)+"\n"+parties+"    [SituationSubRegion.MakeScope.ScriptValue('oumma_mv_push_"+k+"')|"+fmt+"]\n#weak "+note+"#!" for goal,delta,courts,parties,note in [
            ('Cible','Dernière variation','Effet des compétences','Effet des mouvements','Ces effets sont inclus dans la cible. La jauge s’en approche progressivement.'),
            ('Target','Last change','From skills','From movements','These effects are included in the target. The gauge moves towards it over time.')]])
    for m in movements:
        k=m['key']
        t('FLAG_'+k,*BANNERS[k])
        pct="[SituationSubRegion.MakeScope.Var('oumma_mv_share_"+k+"').GetValue|1%]"
        t('WEIGHT_'+k,'Poids politique    '+pct,'Political weight    '+pct)
        t('SHIFT_'+k,'Variation    '+val('mv_change_'+k,'+=1%'),'Change    '+val('mv_change_'+k,'+=1%'))
        t('PICK_'+k,*['#T $OUMMA_UI_NAME_'+k+'$#!\n$OUMMA_UI_AIM_'+k+'$\n#weak '+msg+'#!' for msg in ['Cliquez pour consulter ce mouvement.','Click to inspect this movement.']])
        t('POWER_TT_'+k,'#T $OUMMA_WEIGHT_'+k+'$#!\nLe poids de chaque seigneur dépend de la taille de son pays. Seuls les participants dont la capitale se trouve dans ce front sont comptés. Le membre qui gouverne le plus vaste territoire prend la tête du mouvement.\n\nConsulter cette fiche ne change pas votre allégeance.',
          '#T $OUMMA_WEIGHT_'+k+'$#!\nThe combined realm size of supporters is divided by that of all participating rulers with a capital here. The member with the largest realm leads the movement.\n\nViewing this movement does not change your allegiance.')
