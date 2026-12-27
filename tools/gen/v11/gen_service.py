"""Vie des charges du Dar : titres portés, alertes, évènements des caïds, cadis et gouverneurs (0.11.0).

Modèles du jeu de base :
- common/flavorization/00_title_holders.txt et 00_flavorization.txt (…_administrative_…) : les titres des
  gouverneurs. Ces entrées nomment les gouvernements un par un : sans copie, les gouverneurs du Dar perdaient
  les leurs. Le drapeau de personnage suit cardinal_flag et republic_appointed_senator ;
- common/important_actions/tgp_actions.txt et 00_realm_actions.txt : une alerte par action possible ;
- events/dlc/ep3/ep3_governor_yearly_events.txt : la vie annuelle d'un gouverneur.
Propre au mod : les trois carrières, et ce que chaque choix vaut en mérite.

    python3 tools/gen/v11/gen_service.py
"""
import re

import gen_great_emir as g
import gen_siyasa as s
from loc import Loc, write_loc

L = g.L = Loc()
g.HEAD = "\ufeff# FICHIER GÉNÉRÉ par tools/gen/v11/gen_service.py : ne pas modifier à la main.\n"
g.EV = EV = []
g.NS = "oumma_service"
put, ev, ind, op_, duel, cmod = g.put, g.ev, g.ind, g.op_, s.duel, s.cmod
BASE = g.MOD.parent / "base/game"
OURS = "oumma_caliphal_government oumma_caliphal_service_government"
SEP = "title:h_dar_al_islam = { has_variable = oumma_caliphal_separation_ratified }\n"


###############################################################################
# Titres portés
###############################################################################

# rang : (homme fr, femme fr, homme en, femme en, titre fr, titre en)
GOVERNORS = {
    "county": ("Amil", "Amila", "Amil", "Amila", None, None),
    "duchy": ("Wali", "Waliyya", "Wali", "Waliyya", "Wilaya", "Wilayah"),
    "kingdom": ("Grand wali", "Grande waliyya", "Grand Wali", "Grand Waliyya", "Grande wilaya", "Grand Wilayah"),
    "empire": ("Naïb", "Naïba", "Na'ib", "Na'iba", "Niyaba", "Niyabah"),
}
OFFICERS = {
    "command": {
        "duchy": ("Caïd", "Caïda", "Qa'id", "Qa'ida"),
        "kingdom": ("Grand caïd", "Grande caïda", "Grand Qa'id", "Grand Qa'ida"),
        "empire": ("Haut caïd", "Haute caïda", "High Qa'id", "High Qa'ida"),
    },
    "justice": {
        "duchy": ("Cadi", "Cadie", "Qadi", "Qadiya"),
        "kingdom": ("Cadi supérieur", "Cadie supérieure", "Senior Qadi", "Senior Qadiya"),
        "empire": ("Haut cadi", "Haute cadie", "High Qadi", "High Qadiya"),
    },
}


def titles():
    out = []
    # Tout ce que le jeu donne à n'importe quel gouvernement administratif : enfants, conjoints, domaines.
    own = re.compile(r"\b(heritages|name_lists|cultures|titles|religions|faiths|flag|domicile_type) = |tier = (county|duchy|kingdom)")
    n = 0
    for f in ("00_title_holders.txt", "00_flavorization.txt", "10_tgp_flavorization.txt"):
        t = (BASE / "common/flavorization" / f).read_text(encoding="utf-8-sig")
        for m in re.finditer(r"^(\w+) = \{[^\n]*\n(.*?)^\}", t, re.S | re.M):
            key, body = m.groups()
            gov = re.search(r"^\tgovernments = \{([^}]*)\}", body, re.M)
            if not gov or " administrative_government " not in gov[1] or own.search(body.replace("special = ruler_child\n\ttier = kingdom", "")):
                continue
            body = re.sub(r"\s*#.*", "", body)
            body = body.replace(gov[0], "\tgovernments = { %s }" % OURS)
            out.append(f"oumma_dar_{key} = {{\n{body}}}\n\n")
            L.add("oumma_dar_" + key, f"${key}$", f"${key}$")
            n += 1
    assert n >= 5, n
    rules = "\tflavourization_rules = {\n\t\ttop_liege = yes\n\t\tignore_top_liege_government = yes\n\t\tonly_vassals = yes\n%s\t}\n"
    for tier, (mf, ff, me, fe, tf, te) in GOVERNORS.items():
        for sex, fr, en in (("male", mf, me), ("female", ff, fe)):
            k = f"oumma_dar_governor_{tier}_{sex}"
            out.append(f"{k} = {{\n\ttype = character\n\tgender = {sex}\n\tspecial = holder\n\ttier = {tier}\n\tpriority = 120\n"
                       f"\tgovernments = {{ {OURS} }}\n" + rules % "\t\tspouse_takes_title = no\n" + "}\n\n")
            L.add(k, fr, en)
        if tf:
            k = f"oumma_dar_governor_{tier}"
            out.append(f"{k} = {{\n\ttype = title\n\ttier = {tier}\n\tpriority = 120\n\tgovernments = {{ {OURS} }}\n" + rules % "" + "}\n\n")
            L.add(k, tf, te)
    # Sous les ministres du Dar (priorité 500), au-dessus des gouverneurs
    for office, tiers in OFFICERS.items():
        for tier, (mf, ff, me, fe) in tiers.items():
            for sex, fr, en in (("male", mf, me), ("female", ff, fe)):
                k = f"oumma_dar_{office}_{tier}_{sex}"
                out.append(f"{k} = {{\n\ttype = character\n\tgender = {sex}\n\tspecial = holder\n\ttier = {tier}\n\tpriority = 480\n"
                           f"\tflag = oumma_dar_{office}_flag\n\tflavourization_rules = {{\n\t\ttop_liege = no\n\t\tonly_holder = yes\n\t\tspouse_takes_title = no\n\t}}\n}}\n\n")
                L.add(k, fr, en)
    put("common/flavorization/oumma_caliphal_service.txt", "".join(out))
    eff = "# scope = personnage. Le drapeau choisit le titre porté : caïd ou cadi.\noumma_service_style_effect = {\n"
    for office in OFFICERS:
        eff += f"""	if = {{
		limit = {{
			primary_title ?= {{
				has_variable = oumma_caliphal_office_career
				var:oumma_caliphal_office_career = flag:{office}
			}}
		}}
		if = {{
			limit = {{ NOT = {{ has_character_flag = oumma_dar_{office}_flag }} }}
			hidden_effect = {{ add_character_flag = oumma_dar_{office}_flag }}
		}}
	}}
	else_if = {{
		limit = {{ has_character_flag = oumma_dar_{office}_flag }}
		hidden_effect = {{ remove_character_flag = oumma_dar_{office}_flag }}
	}}
"""
    eff += """}

# Trace d'essai.
oumma_service_log_effect = {
	if = {
		limit = { oumma_test_log_on_trigger = yes }
		error_log = "OUMMA|v=0.11.0|event=service_event|id=$EVENT$|who=[ROOT.Char.GetLogName]"
		oumma_log_date_effect = yes
	}
}
"""
    for office in OFFICERS:
        eff += f"""
# scope = {'caïd' if office == 'command' else 'cadi'}. Un comté de son ressort.
oumma_service_fetch_{office}_county_effect = {{
	random_held_title = {{
		limit = {{ oumma_service_{office}_seat_trigger = yes }}
		var:oumma_caliphal_territory = {{
			random_de_jure_county = {{
				limit = {{ oumma_service_{office}_county_trigger = yes }}
				save_scope_as = county
				holder = {{ save_scope_as = emir }}
			}}
		}}
	}}
}}
"""
    put("common/scripted_effects/oumma_service_effects.txt", eff)
    trig = ""
    for office in OFFICERS:
        trig += f"""
# scope = titre d'une charge, puis comté : le maître du comté est un autre que l'officier.
oumma_service_{office}_county_trigger = {{
	holder ?= {{
		oumma_caliphal_administrative_ruler_in_dar_trigger = yes
		is_adult = yes
		is_imprisoned = no
		this != root
	}}
}}

oumma_service_{office}_seat_trigger = {{
	has_variable = oumma_caliphal_territory
	has_variable = oumma_caliphal_office_career
	var:oumma_caliphal_office_career = flag:{office}
	var:oumma_caliphal_territory = {{
		any_de_jure_county = {{ oumma_service_{office}_county_trigger = yes }}
	}}
}}
"""
    put("common/scripted_triggers/oumma_service_triggers.txt", trig)
    put("common/script_values/oumma_service_values.txt", """
# Une bonne année de service, comparée à une mission réussie (oumma_merit_mission_success = 750)
oumma_service_merit_minor = 100
oumma_service_merit_medium = 250
oumma_service_merit_loss = -200
""")


###############################################################################
# Alertes
###############################################################################

VIEW_INTERACTION = """open_interaction_window = {{
	interaction = {}
	actor = scope:actor
	recipient = scope:recipient
}}"""
HEG = "has_title = title:h_dar_al_islam\n"


def alerts():
    out = []

    def al(k, body, effect, name, label, desc, click, kind="action", icon="action_take_decision", prio=500, danger=False, combined=None):
        k = "oumma_action_" + k
        out.append(f"{k} = {{\n\ttype = {kind}\n\ticon = {icon}\n\tpriority = {prio}\n"
                   + ("\tis_dangerous = yes\n" if danger else "") + ("\tcombine_into_one = yes\n" if combined else "")
                   + f"\n\tcheck_create_action = {{\n{ind(body.replace('KEY', k), 2)}\t}}\n\n\teffect = {{\n{ind(effect, 2)}\t}}\n}}\n\n")
        for suf, txt in (("", name), ("_label", label), ("_desc", desc), ("_click", click)):
            L.add(k + suf, *txt)
        if combined:
            L.add(k + "_combined_label", *combined[0])
            L.add(k + "_combined_group_label", *combined[1])
            L.add(k + "_combined_group_name", f"${k}_combined_group_label$", f"${k}_combined_group_label$")
            L.add(k + "_combined_group_description", *desc)

    def simple(limit, extra=""):
        return f"if = {{\n\tlimit = {{\n{ind(limit, 2)}\t}}\n\ttry_create_important_action = {{\n\t\timportant_action_type = KEY\n\t\tactor = root\n{ind(extra, 2) if extra else ''}\t}}\n}}"

    def each(limit, loop, cond):
        return (f"if = {{\n\tlimit = {{\n{ind(limit, 2)}\t}}\n\t{loop} = {{\n\t\tlimit = {{\n{ind(cond, 3)}\t\t}}\n"
                "\t\ttry_create_important_action = {\n\t\t\timportant_action_type = KEY\n\t\t\tactor = root\n\t\t\trecipient = this\n\t\t}\n\t}\n}")

    clk_d = ("Cliquer pour ouvrir la décision", "Click to open the decision")
    clk_i = ("Cliquer pour agir", "Click to act")
    dec = "decision:%s = { open_view_data = decision_detail }"
    k = "oumma_caliphal_open_localities_consultation_decision"
    al("reform_ready", simple(HEG + f"can_execute_decision = {k}"), dec % k,
       ("Soumettre une réforme", "Submit a Reform"), ("Une réforme du Dar est prête", "A reform of the Dar is ready"),
       ("Les conditions de la prochaine réforme du Dar sont réunies. Les grandes familles peuvent voter.", "The conditions for the next reform of the Dar are met. The great houses can vote."),
       clk_d, kind="alert", prio=900)
    k = "oumma_caliphal_cast_localities_ballot_decision"
    al("cast_ballot", simple(f"can_execute_decision = {k}"), dec % k,
       ("Voter la réforme", "Vote on the Reform"), ("Votre maison doit voter", "Your house has a vote"),
       ("Une réforme du Dar est soumise au vote, et votre maison ne s'est pas encore prononcée.", "A reform of the Dar is put to the vote, and your house has not spoken yet."),
       clk_d, kind="alert", prio=950)
    k = "oumma_caliphal_mandate_localities_decision"
    al("reform_voted", simple(f"can_execute_decision = {k}"), dec % k,
       ("$oumma_caliphal_mandate_localities_decision$", "$oumma_caliphal_mandate_localities_decision$"), ("La réforme a assez de voix", "The reform has enough votes"),
       ("Assez de grandes familles soutiennent la réforme du Dar. Il ne manque que votre sceau.", "Enough great houses support the reform of the Dar. Only your seal is missing."),
       clk_d, kind="alert", prio=940)
    al("vacant_office", f"""if = {{
	limit = {{
		{HEG}		any_held_title = {{ has_variable = oumma_caliphal_territory }}
	}}
	random_held_title = {{
		limit = {{ has_variable = oumma_caliphal_territory }}
		weight = {{
			base = 1
			modifier = {{
				add = 100
				tier >= tier_kingdom
			}}
		}}
		try_create_important_action = {{
			important_action_type = KEY
			actor = root
			landed_title = this
		}}
	}}
}}""", "scope:landed_title = {\n\topen_view_data = { view = title_view_window }\n}",
       ("Pourvoir une charge vacante", "Fill a Vacant Office"), ("Des charges du Dar sont vacantes", "Offices of the Dar are vacant"),
       ("Personne ne tient cette charge : [landed_title.GetName]. Une charge vacante n'aide plus les provinces.\\n\\n#help Pour nommer quelqu'un, choisissez « $oumma_grant_office_interaction$ » dans le menu de ce personnage.#!",
        "Nobody holds this office: [landed_title.GetName]. A vacant office no longer helps the provinces.\\n\\n#help To name someone, choose \"$oumma_grant_office_interaction$\" in that character's menu.#!"),
       ("Cliquer pour voir la charge", "Click to see the office"), kind="alert", icon="action_empty_council_position", prio=700)
    officers = """any_held_title = { has_variable = oumma_caliphal_territory }
save_temporary_scope_as = oumma_alert_officer
root = {
	is_character_interaction_valid = {
		recipient = scope:oumma_alert_officer
		interaction = oumma_caliphal_promote_officer_interaction
	}
}"""
    sep = HEG + SEP
    al("promote_officer", each(sep, "every_vassal", officers), VIEW_INTERACTION.format("oumma_caliphal_promote_officer_interaction"),
       ("Promouvoir un officier", "Promote an Officer"), ("[recipient.GetShortUIName|U] mérite une promotion", "[recipient.GetShortUIName|U] deserves a promotion"),
       ("Le [merit|E] de cet officier lui ouvre la charge au-dessus de la sienne, et elle est libre.", "This officer's [merit|E] opens the office above theirs, and it is free."),
       clk_i, icon="generic_reactive_advice", prio=450,
       combined=(("[recipient.GetShortUINameNoTooltip|U]", "[recipient.GetShortUINameNoTooltip|U]"), ("Des officiers méritent une promotion", "Officers deserve a promotion")))
    al("dismiss_officer", each(sep, "every_vassal", "any_held_title = { has_variable = oumma_caliphal_territory }\noumma_caliphal_blamed_twice_trigger = yes"),
       VIEW_INTERACTION.format("oumma_caliphal_dismiss_officer_interaction"),
       ("Juger un officier fautif", "Judge a Failing Officer"), ("[recipient.GetShortUIName|U] a reçu deux blâmes", "[recipient.GetShortUIName|U] has been blamed twice"),
       ("Après deux blâmes, cet officier peut être renvoyé sans que sa famille vous en veuille.", "After two blames, this officer can be dismissed without their family resenting you."),
       clk_i, icon="generic_reactive_advice", prio=440,
       combined=(("[recipient.GetShortUINameNoTooltip|U]", "[recipient.GetShortUINameNoTooltip|U]"), ("Des officiers ont reçu deux blâmes", "Officers have been blamed twice")))
    al("mission", """if = {
	limit = {
		has_variable = oumma_mission_type
		has_variable = oumma_mission_county
	}
	var:oumma_mission_county = {
		try_create_important_action = {
			important_action_type = KEY
			actor = root
			landed_title = this
		}
	}
}""", "scope:landed_title.title_province = {\n\topen_view_data = { view = holding_view }\n}",
       ("Remplir votre mission", "Carry Out Your Mission"), ("Vous avez une mission : [landed_title.GetName]", "You have a mission: [landed_title.GetName]"),
       ("Vos supérieurs attendent un résultat à [landed_title.GetName].\\n\\n#help Une mission réussie rapporte beaucoup de [merit|E]. Deux échecs peuvent vous coûter votre charge.#!",
        "Your superiors expect a result in [landed_title.GetName].\\n\\n#help A successful mission brings much [merit|E]. Two failures may cost you your office.#!"),
       ("Cliquer pour voir le comté", "Click to see the county"), icon="generic_reactive_advice", prio=600)
    al("policy", simple("""oumma_siyasa_ruler_trigger = yes
is_at_war = no
NOT = { has_variable = oumma_siyasa_cooldown }
prestige >= 1000"""), "root = {\n\topen_view_data = {\n\t\tview = my_realm\n\t\tdata = flag:bookmark_laws\n\t}\n}",
       ("Changer de politique", "Change Policy"), ("Vous pouvez changer la politique du royaume", "You can change the realm policy"),
       ("La politique du royaume peut être changée. Chaque politique contente certains et en fâche d'autres.", "The realm policy can be changed. Each policy pleases some and angers others."),
       ("Cliquer pour voir les lois", "Click to see the laws"), icon="generic_reactive_advice", prio=100)
    demand = "oumma_demand_great_emirate_interaction"
    al("demand_emirate", f"""if = {{
	limit = {{
		is_landed = yes
		is_independent_ruler = no
		liege ?= {{ oumma_is_caliph_trigger = yes }}
		is_character_interaction_valid = {{
			recipient = liege
			interaction = {demand}
		}}
	}}
	try_create_important_action = {{
		important_action_type = KEY
		actor = root
		recipient = liege
	}}
}}""", VIEW_INTERACTION.format(demand),
       (f"${demand}$", f"${demand}$"), ("Le calife est faible : vous pouvez prendre ses armées", "The caliph is weak: you can take over their armies"),
       ("[recipient.GetShortUIName|U] ne peut plus vous tenir tête. Exigez de commander ses armées et de partager son pouvoir.", "[recipient.GetShortUIName|U] can no longer stand up to you. Demand command of the armies and a share of power."),
       clk_i, kind="alert", prio=800)
    al("emir_threat", each("oumma_is_caliph_trigger = yes\nis_independent_ruler = yes", "every_vassal", f"""highest_held_title_tier >= tier_duchy
is_character_interaction_valid = {{
	recipient = root
	interaction = {demand}
}}"""),
       "scope:recipient = {\n\topen_view_data = { view = character }\n}",
       ("Un émir trop puissant", "An Overmighty Emir"), ("[recipient.GetShortUIName|U] peut exiger vos armées", "[recipient.GetShortUIName|U] can demand your armies"),
       ("Cet émir est assez fort pour devenir votre grand émir, avec ou sans votre accord.\\n\\n#help Gagnez de la [legitimacy|E], remboursez vos dettes, finissez vos guerres ou renforcez votre armée.#!",
        "This emir is strong enough to become your Great Emir, with or without your consent.\\n\\n#help Gain [legitimacy|E], pay off your debts, end your wars or strengthen your army.#!"),
       ("Cliquer pour voir ce personnage", "Click to see this character"), kind="alert", icon="action_dangerous_faction_targeting_me", prio=850, danger=True,
       combined=(("[recipient.GetShortUINameNoTooltip|U]", "[recipient.GetShortUINameNoTooltip|U]"), ("Des émirs peuvent exiger vos armées", "Emirs can demand your armies")))
    put("common/important_actions/oumma_caliphal_actions.txt", "".join(out))


###############################################################################
# Évènements
###############################################################################

def M(n):
    return f"oumma_caliphal_change_merit_effect = {{ ADD = oumma_service_merit_{n} }}\n"


def ctl(n):
    return f"scope:county = {{ change_county_control = {n} }}\n"


GOLD = "remove_short_term_gold = minor_gold_value\n"
AIG = "modifier = {\n\tfactor = 0\n\tshort_term_gold < medium_gold_value\n}\n"
HON, GRE = "ai_value_modifier = { ai_honor = %s }\n", "ai_value_modifier = { ai_greed = %s }\n"


def stress(t, n, way="gain"):
    return f"stress_and_fulfillment_impact = {{ {t} = {n}_stress_impact_{way} }}\n"


def events():
    base = "is_available_adult = yes\n" + SEP
    com = base + "any_held_title = { oumma_service_command_seat_trigger = yes }\n"
    jus = base + "any_held_title = { oumma_service_justice_seat_trigger = yes }\n"
    gov = base + "oumma_caliphal_is_governor_trigger = yes\nany_sub_realm_county = { count >= 1 }\n"
    fc, fj = "oumma_service_fetch_command_county_effect = yes\n", "oumma_service_fetch_justice_county_effect = yes\n"
    fg = "random_sub_realm_county = { save_scope_as = county }\ntop_liege = { save_scope_as = hegemon }\n"
    hg = base + HEG
    k = "oumma_service.%04d"
    T = lambda n, ok, ko: (L.add(k % n + ".success", *ok), L.add(k % n + ".failure", *ko))

    # Caïds
    T(100, ("L'émir ouvre ses greniers", "The governor opens the granaries"), ("L'émir vous rit au nez", "The governor laughs in your face"))
    ev(100, ("Les greniers fermés", "The Locked Granaries"),
       ("Ma garnison de [county.GetNameNoTier] mange du pain moisi depuis dix jours. Les greniers sont pleins, mais [emir.GetTitledFirstName] garde la clef : le grain est civil, et je ne suis que soldat.",
        "My garrison in [county.GetNameNoTier] has eaten moldy bread for ten days. The granaries are full, but [emir.GetTitledFirstName] keeps the key: the grain is civil, and I am only a soldier."),
       ("root", "anger"), [
           (("Enfoncez la porte. Mes hommes d'abord.", "Break the door down. My men come first."), ctl(10) + cmod("scope:county", "oumma_siyasa_flight_modifier", 2) + op_("emir", "angry", -30) + M("minor"), 30, "ai_value_modifier = { ai_boldness = 0.5 }\n"),
           (("Je vais lui parler, sans témoin.", "I will talk to them, without witnesses."), duel("diplomacy", k % 100, M("medium") + op_("emir", "respect", 15), "add_prestige = minor_prestige_loss\n" + op_("emir", "annoyed", -10)), 60),
           (("J'achèterai le grain de ma bourse.", "I will buy the grain out of my own purse."), GOLD + M("medium") + "add_prestige = minor_prestige_gain\n" + stress("generous", "minor", "loss") + stress("greedy", "medium"), 40, AIG),
       ], right=("scope:emir", "personality_cynical"), bg="army_camp", theme="war", cooldown=10, trigger=com, immediate=fc)
    T(101, ("Vous les surprenez au matin", "You catch them at dawn"), ("Le guide vous a vendus", "The guide sold you out"))
    ev(101, ("Des traces dans le wadi", "Tracks in the Wadi"),
       ("Trente chevaux, peut-être quarante, passés cette nuit près de [county.GetNameNoTier]. Le guide jure qu'ils dorment à une heure d'ici. Mes meilleurs hommes sont à trois jours de marche.",
        "Thirty horses, perhaps forty, passed near [county.GetNameNoTier] last night. The guide swears they sleep an hour away. My best men are three days' march off."),
       ("root", "marshal"), [
           (("En selle ! Nous les prendrons endormis.", "To horse! We will take them asleep."), duel("martial", k % 101, ctl(20) + M("medium") + "add_prestige = medium_prestige_gain\n", ctl(-10) + "increase_wounds_effect = { REASON = fight }\n" + M("loss")), 60, "ai_value_modifier = { ai_boldness = 1 }\n"),
           (("Armons les villageois et tenons les puits.", "Arm the villagers and hold the wells."), ctl(10) + cmod("scope:county", "oumma_siyasa_relief_modifier", 1) + GOLD, 50, AIG),
           (("J'attends mes hommes.", "I will wait for my men."), ctl(-10) + stress("brave", "medium") + stress("impatient", "minor"), 30, "ai_value_modifier = { ai_boldness = -0.5 }\n"),
       ], bg="army_camp", theme="war", cooldown=8, trigger=com, immediate=fc)
    ev(102, ("La solde n'est pas venue", "The Pay Has Not Come"),
       ("Le courrier est arrivé, le coffre non. Devant ma tente, les hommes ne crient pas : ils se taisent, et c'est pire. [emir.GetTitledFirstName|U] m'écrit de patienter jusqu'à la récolte.",
        "The courier has come, the chest has not. Outside my tent the men do not shout: they are silent, which is worse. [emir.GetTitledFirstName|U] writes to me to be patient until the harvest."),
       ("root", "worry"), [
           (("Je paierai de ma poche.", "I will pay out of my own pocket."), "remove_short_term_gold = medium_gold_value\n" + M("medium") + "add_martial_lifestyle_xp = 200\n" + stress("greedy", "medium"), 40, AIG),
           (("Qu'ils se servent dans les villages.", "Let them help themselves in the villages."), cmod("scope:county", "oumma_siyasa_flight_modifier", 3) + op_("emir", "angry", -25) + M("loss") + "add_dread = minor_dread_gain\n" + stress("compassionate", "major") + stress("just", "medium"), 20, HON % -1),
           (("Je resterai avec eux, sans solde moi aussi.", "I will stay with them, unpaid as well."), "add_stress = medium_stress_gain\nadd_prestige = medium_prestige_gain\n" + M("minor"), 40, HON % "0.5"),
       ], bg="army_camp", theme="war", cooldown=10, trigger=com, immediate=fc)
    T(103, ("Il tombe au premier fossé, et chacun a vu", "The rider falls at the first ditch, and everyone saw it"), ("Son cheval vole au-dessus des fossés", "The horse flies over the ditches"))
    ev(103, ("Un cousin à placer", "A Cousin to Place"),
       ("[emir.GetTitledFirstName|U] me recommande un cousin pour commander l'escadron de [county.GetNameNoTier]. Le cousin a de très belles bottes. La bourse posée à côté de la lettre est plus belle encore.",
        "[emir.GetTitledFirstName|U] recommends a cousin to command the squadron of [county.GetNameNoTier]. The cousin has very fine boots. The purse beside the letter is finer still."),
       ("root", "personality_cynical"), [
           (("Ce cousin fera un excellent officier.", "The cousin will make an excellent officer."), "add_gold = minor_gold_value\n" + op_("emir", "pleased", 20) + M("loss") + stress("just", "medium") + stress("honest", "minor"), 30, GRE % 1 + HON % -1),
           (("Un escadron se gagne, il ne s'achète pas.", "A squadron is earned, not bought."), op_("emir", "angry", -20) + M("medium"), 50, HON % 1),
           (("Qu'il monte d'abord ce cheval-là.", "Let the cousin ride this horse first."), duel("prowess", k % 103, M("medium") + "add_prestige = minor_prestige_gain\n", op_("emir", "pleased", 10) + "add_prestige = minor_prestige_loss\n"), 40),
       ], right=("scope:emir", "personality_greedy"), bg="army_camp", theme="war", cooldown=12, trigger=com, immediate=fc)

    # Cadis
    ev(110, ("L'émir au banc des accusés", "The Governor in the Dock"),
       ("Le plaignant est un potier de [county.GetNameNoTier]. L'accusé est [emir.GetTitledFirstName], et douze gardes sont entrés avec. Le potier a un acte, deux témoins, et les mains qui tremblent.",
        "The plaintiff is a potter of [county.GetNameNoTier]. The accused is [emir.GetTitledFirstName], who came with twelve guards. The potter has a deed, two witnesses, and trembling hands."),
       ("root", "thinking"), [
           (("Le potier a raison. Qu'on lui rende sa maison.", "The potter is right. Give back the house."), op_("emir", "angry", -35) + cmod("scope:county", "oumma_siyasa_relief_modifier", 2) + M("medium") + "add_piety = medium_piety_gain\n" + stress("craven", "medium"), 60, HON % 1),
           (("Une compensation contentera tout le monde.", "A compensation will satisfy everyone."), op_("emir", "annoyed", -5) + M("minor"), 50),
           (("L'acte est mal écrit. Affaire classée.", "The deed is badly written. Case closed."), op_("emir", "grateful", 30) + cmod("scope:county", "oumma_siyasa_flight_modifier", 2) + M("loss") + "add_piety = medium_piety_loss\n" + stress("just", "major") + stress("honest", "medium"), 20, HON % -1),
       ], right=("scope:emir", "disapproval"), bg="council_chamber", theme="faith", cooldown=8, trigger=jus, immediate=fj)
    T(111, ("Le mensonge éclate devant tous", "The lie comes out before everyone"), ("La sentence tombe sur un innocent", "The sentence falls on an innocent"))
    ev(111, ("Deux témoins, deux vérités", "Two Witnesses, Two Truths"),
       ("Le premier jure que le mouton était blanc. Le second jure qu'il était noir. Tous deux ont juré sur le Livre, et l'un des deux va perdre une main. Dans la salle, on ne respire plus.",
        "The first swears the sheep was white. The second swears it was black. Both swore on the Book, and one of them stands to lose a hand. In the hall, nobody breathes."),
       ("root", "reading"), [
           (("Je les interrogerai séparément, toute la nuit.", "I will question them separately, all night long."), duel("learning", k % 111, M("medium") + "add_piety = minor_piety_gain\nadd_learning_lifestyle_xp = 200\n", M("loss") + "add_stress = medium_stress_gain\n"), 60),
           (("Le doute profite à l'accusé.", "Doubt favors the accused."), "add_piety = medium_piety_gain\n" + stress("arbitrary", "minor") + stress("compassionate", "minor", "loss"), 50, "ai_value_modifier = { ai_compassion = 0.5 }\n"),
           (("Le plus pauvre des deux ment.", "The poorer of the two is lying."), "add_dread = minor_dread_gain\n" + ctl(5) + M("loss") + stress("just", "major"), 10, HON % -1),
       ], bg="council_chamber", theme="faith", cooldown=8, trigger=jus, immediate=fj)
    ev(112, ("Le vin du voisin", "The Neighbor's Wine"),
       ("Un tanneur chrétien de [county.GetNameNoTier] a vu ses jarres brisées par des jeunes gens pieux. Il demande le prix de son vin. Les jeunes gens demandent le paradis. Leurs pères demandent mon indulgence.",
        "A Christian tanner of [county.GetNameNoTier] had his jars smashed by pious youths. He asks for the price of his wine. The youths ask for paradise. Their fathers ask for my leniency."),
       ("root", "eyeroll"), [
           (("Sa protection est écrite. Qu'on le rembourse.", "His protection is written down. Pay him back."), cmod("scope:county", "oumma_siyasa_relief_modifier", 1) + M("medium") + stress("zealous", "minor"), 60, HON % "0.5"),
           (("Qu'ils réparent ses jarres de leurs mains.", "Let them mend his jars with their own hands."), "add_prestige = minor_prestige_gain\n" + M("minor"), 50),
           (("On ne paie pas du vin avec l'argent des croyants.", "One does not pay for wine with believers' money."), "add_piety = medium_piety_gain\n" + cmod("scope:county", "oumma_siyasa_preacher_modifier", 1) + stress("just", "minor"), 30, "ai_value_modifier = { ai_zeal = 0.5 }\n"),
       ], bg="market", theme="faith", cooldown=12, trigger=jus, immediate=fj)
    ev(113, ("Un cercle autour de moi", "A Circle Around Me"),
       ("Ils étaient trois à m'attendre après la prière. Puis dix. Ce soir la cour est pleine d'étudiants assis par terre, et leurs questions valent mieux que celles des plaideurs.",
        "There were three of them waiting for me after prayers. Then ten. Tonight the courtyard is full of students sitting on the ground, and their questions are better than the litigants'."),
       ("root", "debating"), [
           (("J'enseignerai chaque soir.", "I will teach every evening."), "add_learning_lifestyle_xp = 400\nadd_piety = medium_piety_gain\nadd_stress = minor_stress_gain\n", 50, "ai_value_modifier = { ai_zeal = 0.5 }\n"),
           (("Nous irons entendre les plaintes des villages ensemble.", "Together we will go and hear the villages' complaints."), cmod("scope:county", "oumma_siyasa_relief_modifier", 2) + M("medium") + "add_stress = minor_stress_gain\n", 50),
           (("Qu'ils aillent étudier à la madrasa.", "Let them go and study at the madrasa."), "add_stress = medium_stress_loss\n", 40),
       ], bg="courtyard", theme="learning", cooldown=12, trigger=jus, immediate=fj)

    # Gouverneurs
    ev(120, ("Les arpenteurs du kharaj", "The Surveyors of the Kharaj"),
       ("À [county.GetNameNoTier], la moitié du blé a brûlé sur pied. Les arpenteurs du Dar mesurent quand même, corde en main. Les paysans ne protestent pas. Ils regardent leurs charrettes, et la route.",
        "In [county.GetNameNoTier], half the wheat burned where it stood. The surveyors of the Dar measure all the same, rope in hand. The peasants do not protest. They look at their carts, and at the road."),
       ("root", "worry"), [
           (("Écrivez la vérité : la moitié, pas plus.", "Write the truth: half, no more."), cmod("scope:county", "oumma_siyasa_relief_modifier", 2) + "remove_short_term_gold = miniscule_gold_value\n" + stress("honest", "minor", "loss"), 50, HON % "0.5"),
           (("L'impôt entier est dû.", "The full tax is due."), "add_gold = minor_gold_value\n" + cmod("scope:county", "oumma_siyasa_flight_modifier", 3) + M("minor") + stress("compassionate", "medium"), 30, GRE % 1),
           (("Je paierai la semence de l'an prochain.", "I will pay for next year's seed."), GOLD + "scope:county = { change_prosperity_level = 5 }\n" + M("medium") + stress("greedy", "medium"), 40, AIG),
       ], bg="market", theme="stewardship", cooldown=8, trigger=gov, immediate=fg)
    T(121, ("Les comptes tombent juste", "The accounts add up"), ("Il manque une colonne, et cela se voit", "A column is missing, and it shows"))
    ev(121, ("L'homme du barid", "The Man from the Barid"),
       ("Il dit qu'il est de passage. Il a compté mes gardes, goûté l'eau de mes puits et salué mes scribes par leur nom. Dans son sac, il y a une lettre qui commence par le mien.",
        "He says he is only passing through. He has counted my guards, tasted the water of my wells and greeted my scribes by name. In his bag there is a letter that begins with mine."),
       ("root", "scheme"), [
           (("Apportez-lui tous mes registres.", "Bring him all my ledgers."), duel("stewardship", k % 121, M("medium") + "change_influence = minor_influence_gain\n", M("loss") + "change_influence = minor_influence_loss\n"), 60),
           (("Un banquet, des présents, et bon voyage.", "A banquet, some gifts, and a good journey."), GOLD + "change_influence = minor_influence_gain\n" + stress("honest", "minor") + stress("greedy", "minor"), 40, AIG),
           (("Que l'on m'apporte ce sac pendant qu'il dort.", "Bring me that bag while he sleeps."), duel("intrigue", k % 121 + ".bag", M("minor") + "change_influence = medium_influence_gain\n", M("loss") + "scope:hegemon = { add_opinion = { target = root modifier = suspicion_opinion opinion = -25 } }\n") + stress("honest", "medium"), 20, HON % -1),
       ], bg="study", theme="intrigue", cooldown=10, trigger=gov, immediate=fg)
    L.add("oumma_service.0121.bag.success", "La lettre part plus aimable qu'elle n'était venue", "The letter leaves kinder than it came")
    L.add("oumma_service.0121.bag.failure", "Le sac était vide, et l'homme ne dormait pas", "The bag was empty, and the man was not asleep")
    ev(122, ("Le cadi réclame mon percepteur", "The Qadi Wants My Tax Collector"),
       ("Mon percepteur de [county.GetNameNoTier] a la main lourde, et l'autre main dans la caisse. Le cadi l'attend demain à l'aube. Sans lui, qui lèvera l'impôt cet automne ?",
        "My tax collector in [county.GetNameNoTier] has a heavy hand, and the other in the till. The qadi expects him at dawn. Without him, who will raise the tax this autumn?"),
       ("root", "thinking"), [
           (("Livrez-le. La loi vaut pour mes gens aussi.", "Hand him over. The law binds my people too."), cmod("scope:county", "oumma_siyasa_relief_modifier", 2) + ctl(-5) + M("medium"), 60, HON % 1),
           (("Il rendra l'argent, et gardera son poste.", "He will return the money, and keep his post."), "add_gold = minor_gold_value\n" + M("loss") + stress("just", "minor"), 30, GRE % 1),
           (("Quel percepteur ? Il est parti hier.", "What tax collector? He left yesterday."), ctl(10) + cmod("scope:county", "oumma_siyasa_flight_modifier", 1) + stress("honest", "medium") + "add_dread = minor_dread_gain\n", 20, HON % -1),
       ], bg="council_chamber", theme="stewardship", cooldown=12, trigger=gov + "title:h_dar_al_islam = { has_variable = oumma_caliphal_justice_ratified }\n", immediate=fg)
    T(123, ("L'eau arrive jusqu'aux dernières terrasses", "The water reaches the last terraces"), ("La digue cède à la première crue", "The dike gives way at the first flood"))
    ev(123, ("L'eau de l'ancien canal", "The Water of the Old Canal"),
       ("Un vieil homme me montre une ligne de pierres dans la poussière de [county.GetNameNoTier]. « Mon grand-père pêchait ici. » Mon ingénieur s'agenouille, creuse un peu, et relève la tête en souriant.",
        "An old man shows me a line of stones in the dust of [county.GetNameNoTier]. \"My grandfather used to fish here.\" My engineer kneels, digs a little, and looks up smiling."),
       ("root", "interested"), [
           (("Rouvrons ce canal, et bien.", "Let us reopen this canal, and do it well."), "remove_short_term_gold = medium_gold_value\n" + "scope:county = { change_prosperity_level = 10 }\n" + M("medium"), 50, AIG),
           (("Chaque village donnera dix jours de travail.", "Each village will give ten days of labor."), duel("stewardship", k % 123, "scope:county = { change_prosperity_level = 8 }\n" + M("medium"), cmod("scope:county", "oumma_siyasa_flight_modifier", 2) + M("loss")), 50),
           (("Belle histoire. Au dossier suivant.", "A fine story. Next matter."), "change_influence = miniscule_influence_gain\n", 30),
       ], bg="courtyard", theme="stewardship", cooldown=15, trigger=gov, immediate=fg)

    # L'hégémon et ses officiers
    any_off = "any_vassal = {\n\toumma_caliphal_serves_career_trigger = { OFFICE = %s }\n\tis_available_adult = yes\n}\n"
    get_off = "random_vassal = {\n\tlimit = {\n\t\toumma_caliphal_serves_career_trigger = { OFFICE = %s }\n\t\tis_available_adult = yes\n\t}\n\tsave_scope_as = officer\n}\n"
    any_gov = "any_vassal = {\n\toumma_caliphal_is_governor_trigger = yes\n\tis_available_adult = yes\n}\n"
    get_gov = "random_vassal = {\n\tlimit = {\n\t\toumma_caliphal_is_governor_trigger = yes\n\t\tis_available_adult = yes\n\t}\n\tsave_scope_as = emir\n}\n"

    def om(who, n):
        return f"scope:{who} = {{ {M(n).strip()} }}\n"
    ev(130, ("L'épée et le registre", "The Sword and the Ledger"),
       ("[officer.GetTitledFirstName|U] et [emir.GetTitledFirstName] ne se sont pas salués. L'armée veut les chevaux de la province, la province répond qu'ils tirent les charrues. Il faut que je tranche, et chacun attend de voir l'autre humilié.",
        "[officer.GetTitledFirstName|U] and [emir.GetTitledFirstName] did not greet each other. The army wants the horses of the province, the province answers that they pull the plows. Both expect me to decide, and the other to be humbled."),
       ("scope:officer", "anger"), [
           (("L'armée passe avant les charrues.", "The army comes before the plows."), op_("officer", "pleased", 25) + op_("emir", "angry", -25) + "add_prestige = minor_prestige_gain\n", 40, "ai_value_modifier = { ai_boldness = 0.5 }\n"),
           (("Sans blé, il n'y a pas d'armée.", "Without wheat there is no army."), op_("emir", "pleased", 25) + op_("officer", "angry", -25) + g.LEG.format("minor_legitimacy_gain"), 40),
           (("Vous partagerez, et vous dînerez ensemble ce soir.", "You will share, and you will dine together tonight."), duel("diplomacy", k % 130, op_("officer", "respect", 15) + op_("emir", "respect", 15), op_("officer", "annoyed", -15) + op_("emir", "annoyed", -15)), 50),
       ], right=("scope:emir", "disapproval"), cooldown=8, trigger=hg + any_off % "command" + any_gov, immediate=get_off % "command" + get_gov)
    T(130, ("Le dîner finit en rires", "The dinner ends in laughter"), ("Le dîner finit en silence", "The dinner ends in silence"))
    ev(131, ("Un cadi trop riche", "Too Rich a Qadi"),
       ("Trois lettres sans nom, trois écritures, une seule histoire : [officer.GetTitledFirstName] vend ses jugements. Le palais neuf que l'on bâtit près du tribunal ne prouve rien. Il a pourtant de très belles colonnes.",
        "Three unsigned letters, three hands, one story: [officer.GetTitledFirstName] sells judgments. The new palace going up by the court proves nothing. Yet its columns are very fine."),
       ("root", "thinking"), [
           (("Un blâme public, au nom du Dar.", "A public blame, in the name of the Dar."), "scope:officer = { oumma_caliphal_add_blame_effect = yes }\ncustom_tooltip = oumma_service.0131.blame\n" + om("officer", "loss") + op_("officer", "angry", -30), 40),
           (("Que l'on examine ses jugements un par un.", "Have the judgments examined one by one."), duel("learning", k % 131, "scope:officer = { oumma_caliphal_add_blame_effect = yes }\ncustom_tooltip = oumma_service.0131.blame\n" + g.LEG.format("medium_legitimacy_gain"), op_("officer", "angry", -20) + g.LEG.format("minor_legitimacy_loss")), 50),
           (("Je ne lis pas les lettres sans nom.", "I do not read unsigned letters."), op_("officer", "grateful", 25) + g.LEG.format("minor_legitimacy_loss") + stress("paranoid", "medium") + stress("just", "minor"), 30),
       ], right=("scope:officer", "personality_greedy"), cooldown=10, bg="study", trigger=hg + any_off % "justice", immediate=get_off % "justice")
    T(131, ("Sept jugements achetés, sept preuves", "Seven bought judgments, seven proofs"), ("On ne trouve rien, et cela se sait", "Nothing is found, and word gets out"))
    L.add("oumma_service.0131.blame", "[officer.GetShortUIName|U] reçoit un blâme : au deuxième, son renvoi sera juste", "[officer.GetShortUIName|U] receives a blame: after a second, dismissal will be lawful")
    ev(132, ("Une province sans plainte", "A Province Without Complaints"),
       ("Pas une lettre, pas un plaignant, l'impôt arrivé en avance. On a d'abord cru à une erreur. Non : [emir.GetTitledFirstName] fait son travail. À la cour, on commence à trouver cela suspect.",
        "Not one letter, not one plaintiff, the tax arrived early. At first it was thought a mistake. No: [emir.GetTitledFirstName] does the work. At court, some begin to find that suspicious."),
       ("root", "admiration"), [
           (("Une robe d'honneur, devant toute la cour.", "A robe of honor, before the whole court."), GOLD + op_("emir", "grateful", 35) + om("emir", "medium"), 50, AIG),
           (("Que les autres prennent exemple.", "Let the others follow this example."), op_("emir", "pleased", 15) + om("emir", "minor") + "every_vassal = {\n\tlimit = {\n\t\toumma_caliphal_is_governor_trigger = yes\n\t\tthis != scope:emir\n\t}\n\tcustom = oumma_service_other_governors\n\tadd_opinion = { target = root modifier = annoyed_opinion opinion = -5 }\n}\n" + g.LEG.format("minor_legitimacy_gain"), 40),
           (("Personne n'est aussi propre. Gardons un œil sur cette province.", "Nobody is that clean. Keep an eye on that province."), "add_dread = minor_dread_gain\n" + op_("emir", "annoyed", -15) + stress("trusting", "minor"), 20, HON % "-0.5"),
       ], right=("scope:emir", "personality_honorable"), cooldown=10, trigger=hg + any_gov, immediate=get_gov)
    L.add("oumma_service_other_governors", "Tous les autres gouverneurs", "All other governors")
    # Le jeu de base met tous les traits d'une option dans un seul bloc.
    line = r"\t\tstress_and_fulfillment_impact = \{ (\w+ = \w+) \}\n"
    text = re.sub(f"(?:{line}){{2,}}", lambda m: "\t\tstress_and_fulfillment_impact = {\n" + "".join(f"\t\t\t{x}\n" for x in re.findall(line, m[0])) + "\t\t}\n", "".join(EV))
    # Trace pour les parties d'essai : quels évènements arrivent vraiment
    text = re.sub(r"^oumma_service\.(\d+) = \{.*?\timmediate = \{\n", lambda m: m[0] + f"\t\toumma_service_log_effect = {{ EVENT = {m[1]} }}\n", text, flags=re.S | re.M)
    put("events/oumma_service_events.txt", "namespace = oumma_service\n\n" + text)
    put("common/on_action/oumma_service_on_actions.txt", """
yearly_playable_pulse = { on_actions = { oumma_service_style oumma_service_yearly } }

oumma_service_style = {
	trigger = {
		OR = {
			oumma_caliphal_in_service_trigger = yes
			has_character_flag = oumma_dar_command_flag
			has_character_flag = oumma_dar_justice_flag
		}
	}
	effect = { oumma_service_style_effect = yes }
}

oumma_service_yearly = {
	trigger = {
		title:h_dar_al_islam = { has_variable = oumma_caliphal_separation_ratified }
		is_available_adult = yes
		OR = {
			has_title = title:h_dar_al_islam
			oumma_caliphal_in_service_trigger = yes
		}
	}
	random_events = {
		chance_to_happen = 40
""" + "".join(f"\t\t100 = oumma_service.{n:04d}\n" for n in (100, 101, 102, 103, 110, 111, 112, 113, 120, 121, 122, 123, 130, 131, 132)) + "\t}\n}\n")


def main():
    titles()
    alerts()
    events()
    write_loc(L, "oumma_service")
    print("service du Dar écrit :", len(EV), "évènements,", len(L.rows), "textes")


if __name__ == "__main__":
    main()
