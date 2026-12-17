"""Textes de l'interface. Les clés des phases sont celles de SituationPhaseType.GetKey."""
from oumma_texts import val

# Une conséquence par groupe. Le détail complet reste dans les infobulles natives.
IMPACT = {
    "caliphate": (
        "Dirigeants musulmans    Opinion des vassaux #P +5#!\nCommunautés protégées    Opinion générale #N −5#!",
        "Muslim rulers    Vassal opinion #P +5#!\nProtected communities    General opinion #N −5#!"),
    "coexistence": (
        "Musulmans et communautés protégées\nOpinion envers les autres fois #P +10#!    Taxes commerciales #P +10 %#!",
        "Muslim rulers and protected communities\nDifferent faith opinion #P +10#!    Commerce taxes #P +10%#!"),
    "fragmentation": (
        "Dirigeants musulmans    Opinion des vassaux #N −10#!\nCoût de recrutement des mercenaires #P −15 %#!",
        "Muslim rulers    Vassal opinion #N −10#!\nMercenary hire cost #P −15%#!"),
    "sultans": (
        "Sultans et hégémon    Efficacité des chevaliers #P +10 %#!\nÉmirs    Opinion des vassaux #N −5#!",
        "Sultans and hegemon    Knight effectiveness #P +10%#!\nEmirs    Vassal opinion #N −5#!"),
    "crisis": (
        "Dirigeants musulmans    Gain de stress #N +10 %#!\nMusulmans et communautés protégées    Impôts #N −10 %#!",
        "Muslim rulers    Stress gain #N +10%#!\nMuslim rulers and protected communities    Taxes #N −10%#!"),
    "renewal": (
        "Dirigeants musulmans    Expérience de mode de vie #P +5 %#!\nCroissance de la prospérité #P +15 %#!",
        "Muslim rulers    Lifestyle experience #P +5%#!\nProsperity growth #P +15%#!")
}
SHORT = {"caliphate": ("Califat", "Caliphate"), "coexistence": ("Concorde", "Coexistence"),
         "fragmentation": ("Division", "Division"), "sultans": ("Sultans", "Sultans"),
         "crisis": ("Crise", "Crisis"), "renewal": ("Renouveau", "Renewal")}
INDICES = {"caliphate": ("authority", "cohesion"), "coexistence": ("prosperity", "pressure"),
           "fragmentation": ("cohesion",), "sultans": ("pressure",),
           "crisis": ("pressure", "prosperity"), "renewal": ("authority", "prosperity")}

def panels(L, rules, scenes, movements):
    def t(key, fr, en):
        L["OUMMA_"+key] = (fr, en)
    for row in [
        ("BALANCE", "L’équilibre des pouvoirs", "The balance of power"),
        ("PENDING", "Le conseil doit encore rendre son avis.", "The council has yet to give its verdict."),
        ("ACTIONS", "Les affaires du front", "Affairs of the realm"),
        ("OUTCOME", "Si cette phase l’emporte", "Should this phase prevail"),
        ("IN_FORCE", "Effets en vigueur", "Effects in force"),
        ("REQUIREMENTS", "Ce qui ferait pencher la balance", "What would turn the tide"),
        ("ORIGINS", "Ce qui favorise cette phase", "What favours this phase"),
        ("CONTRIBUTION", "Influence sur les objectifs du front", "Influence on regional targets"),
        ("FACES", "Parmi leurs soutiens", "Among their supporters"),
        ("FAVOURITE", "Issue suivie  ·  [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetNameNoTooltip]", "Tracking  ·  [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetNameNoTooltip]"),
        ("DESTINATION", "Vers [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetNameNoTooltip]", "Towards [SituationWindow.GetSelectedOrLeadingFuturePhaseType.GetNameNoTooltip]"),
        ("TIDE_TT", "La première issue à 100 points l’emporte. Sélectionnez son emblème pour l’examiner.", "The first outcome to 100 points prevails. Select a seal to inspect it."),
        ("POSSIBLE", "Les causes de la bascule", "What drives this outcome"),
        ("PTS", "Points", "Points"), ("FACT", "Catalyseur", "Catalyst"), ("COUNT", "Faits", "Count"),
        ("ANNALS", "Les tournants du passé", "Turning points"),
        ("PERIOD", "Depuis le [SituationPhase.GetStartDate.GetStringLong]  ·  [SituationPhase.GetType.GetNameNoTooltip]", "Since [SituationPhase.GetStartDate.GetStringLong]  ·  [SituationPhase.GetType.GetNameNoTooltip]"),
        ("NO_HISTORY", "Nulle autre phase ne figure encore aux annales de ce front.", "No earlier change of phase is recorded in these annals."),
        ("RECENT_REGION", "Les faits de cette époque", "Deeds of this age"),
        ("NO_FACTS", "Aucun fait n’a encore fait pencher la balance.", "No deed has yet tipped the balance."),
        ("VISION", "Issue possible", "Possible outcome"),
        ("RETURN", "Phase actuelle", "Current phase"),
        ("SHORT_SCORE", "[FutureSituationPhase.GetProgress] / [FutureSituationPhase.GetTakeoverPoints]", "[FutureSituationPhase.GetProgress] / [FutureSituationPhase.GetTakeoverPoints]")]:
        t(*row)
    for k, fr, en in [("land","Terres","Land"),("politics","Pouvoir","Politics"),
                      ("war","Guerre","War"),("faith","Foi","Faith")]:
        L["oumma_set_"+k] = (fr,en)
    for code, words in scenes.items():
        key = "oumma_phase_"+code
        t("SHORT_"+key,*SHORT[code])
        t("SCENE_"+key,*words)
        t("EFFECT_"+key,*IMPACT[code])
        L["situation_parameter_oumma_param_"+code] = IMPACT[code]
        values = "   ·   ".join("$OUMMA_IND_NAME_"+k+"$ #V [SituationSubRegion.MakeScope.Var('oumma_"+k+"').GetValue|0]#!" for k in INDICES[code])
        t("RULE_"+key, rules[code][1]+"\n"+values, rules[code][2]+"\n"+values)
        faction = next((m for m in movements if m["phase"]==code),None)
        if faction:
            t("SUPPORT_"+key,"#high Soutiens#!    "+faction["fr"],"#high Supporters#!    "+faction["en"])
        else:
            t("SUPPORT_"+key,"Aucun mouvement ne réclame la crise.","No movement calls for a crisis.")
    for m in movements:
        k = m["key"]
        def term(ind):
            fmt = "1" if ind == "pressure" else "+=1"
            return "$OUMMA_IND_NAME_"+ind+"$  [SituationSubRegion.MakeScope.ScriptValue('oumma_contribution_"+k+"_"+ind+"')|"+fmt+"]"
        line = "   ·   ".join(term(ind) for ind in m["push"])
        t("PUSH_"+k,line,line)
        delta = val("mv_change_"+k,"+=1%")
        t("WEIGHT_"+k,delta,delta)
    for k in ("cohesion","authority","prosperity","pressure"):
        amount = val("delta_"+k, "1" if k=="pressure" else "+=1")
        t("CHANGE_"+k,"Bilan  "+amount, "Change  "+amount)
