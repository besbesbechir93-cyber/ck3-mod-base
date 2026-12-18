"""Chantier D (0.6.3) : traits et style de vie « Dîn », réservé aux musulmans, sans DLC.

Style de vie oumma_din_lifestyle : 3 focus (fiqh, tasawwuf, ribat) et 3 arbres de 9 avantages, sur la
disposition des arbres vanilla. Les images viennent de tools/gfx/make_din_art.py (dessinées, aucune texture du jeu).
Traits : Murabit (5 ans de service comme chevalier d'un souverain qui tient un ribat, ou arbre Ribat),
Soufi (arbre Tasawwuf), Mamelouk d'origine (affranchir un mamelouk), Mécène de waqf (3 waqfs fondés).

Écrit : mod/common/lifestyles/oumma_v06_lifestyles.txt, mod/common/focuses/oumma_v06_focuses.txt,
mod/common/lifestyle_perks/oumma_v06_din_perks.txt, mod/common/traits/oumma_v06_d_traits.txt,
mod/common/scripted_effects/oumma_v06_din_effects.txt, mod/common/decisions/oumma_v06_din_decisions.txt,
mod/common/on_action/oumma_v06_d_on_actions.txt et les textes.
"""
import pathlib

from loc import Loc, write_loc

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_v06_d.py : ne pas modifier à la main.\n"
LS = "oumma_din_lifestyle"
MUSLIM = "faith.religion = religion:islam_religion"  # pas de déclencheur scripté dans un style de vie

L = Loc()

TRAITS = [
    ("oumma_murabit", "\tprowess = 3\n\tmartial = 1\n\tknight_effectiveness_mult = 0.1\n",
     ("Murabit", "Ce personnage a monté la garde aux frontières de l'Islam, dans les ribats où l'on prie et l'on combat."),
     ("Murabit", "This character has stood guard on the frontiers of Islam, in the ribats where men pray and fight.")),
    ("oumma_sufi", "\tlearning = 2\n\tstress_loss_mult = 0.2\n\tmonthly_piety = 0.5\n",
     ("Soufi", "Disciple d'une voie mystique, ce personnage cherche Dieu dans le dhikr et le dépouillement."),
     ("Sufi", "A disciple of a mystical path, this character seeks God through dhikr and detachment.")),
    ("oumma_mamluk_origin", "\tmartial = 2\n\tprowess = 4\n\tliege_opinion = 15\n\tgeneral_opinion = -5\n",
     ("Mamelouk d'origine", "Acheté enfant, formé aux armes puis affranchi, ce personnage doit tout à son maître. Les autres s'en méfient."),
     ("Mamluk Born", "Bought as a child, trained in arms and then freed, this character owes everything to their master. Others distrust them.")),
    ("oumma_waqf_patron", "\tmonthly_piety = 1\n\tgeneral_opinion = 5\n",
     ("Mécène de waqf", "Ce personnage a fondé au moins trois fondations pieuses. Les pauvres bénissent son nom."),
     ("Waqf Patron", "This character has founded at least three pious foundations. The poor bless their name.")),
]

FOCUSES = [
    ("fiqh", "\t\tdiplomacy = 1\n\t\tvassal_opinion = 5\n\t\tmonthly_piety = 0.5\n", "diplomacy >= 10",
     ("Focus Fiqh", "Le droit est la voie : connaître la règle, c'est gouverner avec justice.", "Se concentrer sur le Fiqh donne :"),
     ("Fiqh Focus", "The law is the path: to know the rule is to govern with justice.", "Focusing on Fiqh grants:")),
    ("tasawwuf", "\t\tstress_loss_mult = 0.15\n\t\tmonthly_piety = 0.75\n", "has_trait = calm",
     ("Focus Tasawwuf", "Polir le cœur comme un miroir, jusqu'à ce qu'il reflète la lumière divine.", "Se concentrer sur le Tasawwuf donne :"),
     ("Tasawwuf Focus", "Polish the heart like a mirror, until it reflects the divine light.", "Focusing on Tasawwuf grants:")),
    ("ribat", "\t\tprowess = 2\n\t\tknight_effectiveness_mult = 0.1\n\t\tmonthly_piety = 0.3\n", "martial >= 10",
     ("Focus Ribat", "Veiller aux frontières est une prière : un jour au ribat vaut mieux que mille ailleurs.", "Se concentrer sur le Ribat donne :"),
     ("Ribat Focus", "Keeping watch on the frontier is a prayer: a day at the ribat is worth a thousand elsewhere.", "Focusing on Ribat grants:")),
]

# Disposition vanilla : racine (1,0), gauche (0,1..3), droite (2,1..3), jonction (1,4), trait (1,5)
POS = [(1, 0), (0, 1), (0, 2), (0, 3), (2, 1), (2, 2), (2, 3), (1, 4), (1, 5)]
TREES = {
    "oumma_fiqh": dict(final_trait="oumma_faqih", ind="authority", val=5, perks=[
        ("usul", "\t\tdiplomacy = 1\n", "Usûl", "Usul", "Les fondements du droit : le Coran, la Sunna, le consensus et l'analogie.", "The roots of the law: the Quran, the Sunna, consensus and analogy."),
        ("qadi", "\t\tvassal_opinion = 5\n", "Juge des juges", "Judge of Judges", "Vos cadis tranchent vite et bien. Vos vassaux vous en savent gré.", "Your qadis rule swiftly and well. Your vassals are grateful."),
        ("fatwa", "\t\tmonthly_prestige = 0.5\n", "Autorité de la fatwa", "Weight of the Fatwa", "Vos avis de droit font autorité bien au-delà de votre cour.", "Your legal opinions carry weight far beyond your court."),
        ("ijma", "\t\tgeneral_opinion = 3\n", "Ijmâʿ", "Ijma", "Vous cherchez l'accord des savants avant de trancher, et tous le savent.", "You seek the scholars' agreement before ruling, and everyone knows it."),
        ("hisba", "\t\tstewardship = 1\n", "Hisba", "Hisba", "Vos inspecteurs des marchés font respecter les poids, les mesures et les prix.", "Your market inspectors enforce weights, measures and prices."),
        ("kharaj", "\t\tdomain_tax_mult = 0.05\n", "Kharâj équitable", "Fair Kharaj", "L'impôt foncier est levé selon la loi : il rentre mieux.", "The land tax is levied according to the law: it comes in better."),
        ("shura", "\t\tstewardship = 2\n", "Shûrâ", "Shura", "Vous consultez avant de décider, et vos décisions tiennent.", "You consult before deciding, and your decisions hold."),
        ("madhhab", "\t\tlearning = 2\n\t\treligious_vassal_opinion = 10\n", "Maître d'une école", "Master of a School", "Vous connaissez les quatre écoles de droit et savez les concilier.", "You know the four schools of law and how to reconcile them."),
        ("faqih", "", "Faqih", "Faqih", "", ""),
    ]),
    "oumma_tasawwuf": dict(final_trait="oumma_sufi", ind="cohesion", val=5, perks=[
        ("dhikr", "\t\tstress_loss_mult = 0.1\n", "Dhikr", "Dhikr", "Le souvenir de Dieu, répété sans fin, apaise le cœur.", "The remembrance of God, endlessly repeated, calms the heart."),
        ("zuhd", "\t\tmonthly_piety = 0.5\n", "Zuhd", "Zuhd", "Le dépouillement : vous prenez peu du monde, et le monde vous respecte.", "Detachment: you take little from the world, and the world respects you."),
        ("tariqa", "\t\tlearning = 1\n\t\tmonthly_piety = 0.3\n", "Tarîqa", "Tariqa", "Vous suivez une voie, de maître en disciple, depuis des générations.", "You follow a path, from master to disciple, handed down for generations."),
        ("khanqah", "\t\thealth = 0.25\n", "Khânqâh", "Khanqah", "La loge soufie vous accueille pour la retraite et le jeûne.", "The Sufi lodge welcomes you for retreat and fasting."),
        ("sama", "\t\tstress_gain_mult = -0.1\n", "Samâʿ", "Sama", "L'écoute spirituelle, la musique et la poésie élèvent l'âme.", "Spiritual listening, music and poetry lift the soul."),
        ("baraka", "\t\tsame_faith_opinion = 5\n\t\tmonthly_prestige = 0.3\n", "Baraka", "Baraka", "On dit que votre présence porte bonheur. Les croyants recherchent votre bénédiction.", "They say your presence brings blessing. The faithful seek you out."),
        ("karamat", "\t\tdiplomacy = 2\n", "Karâmât", "Karamat", "On vous prête des prodiges. Les plus durs vous écoutent.", "Wonders are attributed to you. Even the hardest listen."),
        ("marifa", "\t\tlearning = 2\n\t\tstress_loss_mult = 0.1\n", "Maʿrifa", "Ma'rifa", "La connaissance intérieure de Dieu, au-delà des livres.", "Inner knowledge of God, beyond the books."),
        ("sufi", "", "Soufi", "Sufi", "", ""),
    ]),
    "oumma_ribat": dict(final_trait="oumma_murabit", ind="pressure", val=-5, perks=[
        ("niyya", "\t\tprowess = 2\n", "Niyya", "Niyya", "L'intention droite : vous combattez pour la foi, pas pour le butin.", "Right intention: you fight for the faith, not for plunder."),
        ("ghaza", "\t\tknight_effectiveness_mult = 0.1\n", "Ghazâ", "Ghaza", "Vos chevaliers ont fait la campagne de frontière et en reviennent aguerris.", "Your knights have campaigned on the frontier and return hardened."),
        ("thughur", "\t\tgarrison_size = 0.1\n", "Thughûr", "Thughur", "Les places frontières sont tenues et ravitaillées.", "The frontier strongholds are manned and supplied."),
        ("hirasa", "\t\thostile_raid_time = 0.5\n", "Hirâsa", "Hirasa", "Vos guetteurs voient venir les pillards de loin.", "Your watchmen see raiders coming from afar."),
        ("furusiyya", "\t\tmartial = 1\n", "Furusiyya", "Furusiyya", "L'art du cavalier : monter, tirer, commander.", "The horseman's art: riding, shooting, commanding."),
        ("rimaya", "\t\tknight_limit = 1\n", "Rimâya", "Rimaya", "Vos archers montés forment une élite qui attire les meilleurs.", "Your mounted archers are an elite that draws the best."),
        ("sabr", "\t\tdefender_holding_advantage = 2\n", "Sabr", "Sabr", "La patience du défenseur : tenir, encore tenir.", "The defender's patience: hold, and hold again."),
        ("murabata", "\t\tlevy_size = 0.05\n\t\tmartial = 1\n", "Murâbata", "Murabata", "Vous montez la garde avec vos hommes. Ils vous suivraient partout.", "You stand watch with your men. They would follow you anywhere."),
        ("murabit", "", "Murabit", "Murabit", "", ""),
    ]),
}


def traits():
    o = [HEAD, "\n"]
    for key, mods, fr, en in TRAITS:
        o.append(f"{key} = {{\n\tcategory = fame\n\tminimum_age = 14\n\ticon = {key}.dds\n{mods}"
                 "\tshown_in_ruler_designer = no\n}\n\n")
        L.add(f"trait_{key}", fr[0], en[0])
        L.add(f"trait_{key}_desc", fr[1], en[1])
        L.add(f"trait_{key}_character_desc", fr[1], en[1])
    (MOD / "common" / "traits" / "oumma_v06_d_traits.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def lifestyle():
    o = [HEAD, f"""
{LS} = {{
	is_valid = {{
		{MUSLIM}
	}}
	is_highlighted = {{
		OR = {{
			has_trait = oumma_hafiz
			has_trait = oumma_talib
			has_trait = oumma_faqih
			has_trait = oumma_mujtahid
		}}
	}}
	xp_per_level = 1000
	base_xp_gain = 20
}}
"""]
    (MOD / "common" / "lifestyles").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "lifestyles" / "oumma_v06_lifestyles.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")
    L.add(f"{LS}_name", "Dîn", "Din")
    L.add(f"{LS}_desc", "La voie du croyant : le droit, la mystique et la garde des frontières. Réservé aux musulmans.",
          "The believer's path: law, mysticism and the guarding of the frontiers. Muslims only.")
    L.add(f"{LS}_highlight_desc", "Vos études religieuses vous font gagner plus d'[experience|E] dans ce style de vie.",
          "Your religious studies earn you more [experience|E] in this Lifestyle.")


def focuses():
    o = [HEAD, "\n"]
    for key, mods, ai, fr, en in FOCUSES:
        fk = f"oumma_din_{key}_focus"
        o.append(f"""{fk} = {{
	lifestyle = {LS}
	is_shown = {{ {MUSLIM} }}
	is_valid = {{ {MUSLIM} }}
	desc = {{
		desc = {fk}_desc
		desc = line_break
	}}
	modifier = {{
{mods}	}}
	auto_selection_weight = {{
		value = 5
		if = {{ limit = {{ {ai} }} add = 50 }}
		if = {{ limit = {{ NOT = {{ {MUSLIM} }} }} multiply = 0 }}
	}}
}}

""")
        L.add(fk, fr[0], en[0])
        L.add(fk + "_modifier", f"[GetFocus('{fk}').GetName]", f"[GetFocus('{fk}').GetName]")
        L.add(fk + "_desc", fr[1], en[1])
        L.add(fk + "_effect_desc", fr[2], en[2])
    (MOD / "common" / "focuses").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "focuses" / "oumma_v06_focuses.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def perks():
    o = [HEAD]
    for tree, t in TREES.items():
        o.append(f"\n### Arbre {tree} ###\n\n")
        keys = [f"oumma_din_{p[0]}_perk" for p in t["perks"]]
        parents = {1: [0], 2: [1], 3: [2], 4: [0], 5: [4], 6: [5], 7: [3, 6], 8: [7]}
        for i, (pk, mods, frn, enn, frd, end) in enumerate(t["perks"]):
            key = keys[i]
            x, y = POS[i]
            final = i == 8
            icon = f"trait_{t['final_trait']}" if final else "node_oumma_din"
            o.append(f"{key} = {{\n\tlifestyle = {LS}\n\ttree = {tree}\n\tposition = {{ {x} {y} }}\n\ticon = {icon}\n")
            for p in parents.get(i, []):
                o.append(f"\tparent = {keys[p]}\n")
            if final:
                tr = t["final_trait"]
                o.append(f"\ttrait = {tr}\n\teffect = {{\n")
                if tr == "oumma_faqih":
                    o.append("\t\tif = { limit = { has_trait = oumma_talib } remove_trait = oumma_talib }\n"
                             "\t\tif = {\n\t\t\tlimit = { NOT = { has_trait = oumma_mujtahid } }\n\t\t\tadd_trait_force_tooltip = oumma_faqih\n\t\t}\n")
                else:
                    o.append(f"\t\tadd_trait_force_tooltip = {tr}\n")
                o.append(f"\t\thidden_effect = {{ oumma_front_bonus_effect = {{ IND = {t['ind']} VALUE = {t['val']} }} }}\n"
                         f"\t\tcustom_tooltip = {key}_front_tt\n\t}}\n}}\n\n")
                L.add(f"{key}_front_tt", f"Bonus ponctuel pour le front : {IND_FR[t['ind']]} {t['val']:+d}",
                      f"One-off bonus for the front: {IND_EN[t['ind']]} {t['val']:+d}")
            else:
                o.append(f"\tcharacter_modifier = {{\n{mods}\t}}\n}}\n\n")
                L.add(f"{key}_desc", frd, end)
            L.add(f"{key}_name", frn, enn)
        L.add(f"{tree}_name", {"oumma_fiqh": "Fiqh", "oumma_tasawwuf": "Tasawwuf", "oumma_ribat": "Ribat"}[tree],
              {"oumma_fiqh": "Fiqh", "oumma_tasawwuf": "Tasawwuf", "oumma_ribat": "Ribat"}[tree])
    (MOD / "common" / "lifestyle_perks").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "lifestyle_perks" / "oumma_v06_din_perks.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


IND_FR = {"authority": "Autorité", "cohesion": "Cohésion", "pressure": "Pression"}
IND_EN = {"authority": "Authority", "cohesion": "Cohesion", "pressure": "Pressure"}


def effects():
    o = [HEAD, """
# Chaque année : les chevaliers d'un souverain musulman qui tient un ribat comptent une année de garde.
# Au bout de 5 ans, ils deviennent Murabit.
oumma_v06_ribat_service_effect = {
	every_ruler = {
		limit = {
			oumma_is_muslim_trigger = yes
			oumma_v06_has_district_trigger = { DISTRICT = oumma_ribat_district }
		}
		every_knight = {
			limit = { NOT = { has_trait = oumma_murabit } }
			if = { limit = { has_variable = oumma_ribat_years } change_variable = { name = oumma_ribat_years add = 1 } }
			else = { set_variable = { name = oumma_ribat_years value = 1 } }
			if = {
				limit = { var:oumma_ribat_years >= 5 }
				add_trait = oumma_murabit
				remove_variable = oumma_ribat_years
			}
		}
	}
}
"""]
    (MOD / "common" / "scripted_effects" / "oumma_v06_din_effects.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")
    on = [HEAD, "\nyearly_global_pulse = {\n\ton_actions = { oumma_v06_d_yearly_global }\n}\n\n",
          "oumma_v06_d_yearly_global = {\n\teffect = {\n\t\toumma_v06_ribat_service_effect = yes\n\t}\n}\n",
          # 0.6.5 : un jeune musulman éduqué en érudition peut devenir Hafiz à 16 ans
          "\non_16th_birthday = {\n\ton_actions = { oumma_v06_hafiz_coming_of_age }\n}\n\n"
          "oumma_v06_hafiz_coming_of_age = {\n\ttrigger = {\n\t\toumma_is_muslim_trigger = yes\n"
          "\t\thas_focus = education_learning\n\t\tNOT = { has_trait = oumma_hafiz }\n\t}\n"
          "\teffect = {\n\t\trandom = {\n\t\t\tchance = 20\n"
          "\t\t\tmodifier = { add = 20 learning >= 10 }\n\t\t\tmodifier = { add = 20 learning >= 15 }\n"
          "\t\t\tadd_trait = oumma_hafiz\n\t\t}\n\t}\n}\n"]
    (MOD / "common" / "on_action" / "oumma_v06_d_on_actions.txt").write_text("\ufeff" + "".join(on), encoding="utf-8")


def decisions():
    o = [HEAD, """
# Affranchir un mamelouk : un soldat du régiment de mamelouks devient chevalier de la cour.
oumma_v06_free_mamluk_decision = {
	picture = { reference = "gfx/interface/illustrations/decisions/decision_knight_kneeling.dds" }
	decision_group_type = oumma
	sort_order = 55
	ai_check_interval = 60
	cooldown = { years = 3 }
	is_shown = {
		is_ruler = yes
		oumma_is_muslim_trigger = yes
		any_maa_regiment = { is_maa_type = oumma_mamluks }
	}
	is_valid = {
		gold >= 100
	}
	is_valid_showing_failures_only = {
		is_imprisoned = no
		is_capable_adult = yes
	}
	cost = { gold = 100 }
	effect = {
		custom_tooltip = oumma_v06_free_mamluk_decision_effect_tt
		hidden_effect = {
			create_character = {
				template = mercenary
				location = root.capital_province
				dynasty = none
				culture = root.culture
				faith = root.faith
				gender_female_chance = 0
				save_scope_as = oumma_freed_mamluk
			}
			scope:oumma_freed_mamluk = {
				add_trait = oumma_mamluk_origin
			}
			add_courtier = scope:oumma_freed_mamluk
			scope:oumma_freed_mamluk = { add_opinion = { target = root modifier = grateful_opinion opinion = 30 } }
		}
	}
	ai_potential = { is_ruler = yes }
	ai_will_do = {
		base = 10
		modifier = { factor = 0 gold < 300 }
	}
}
"""]
    (MOD / "common" / "decisions" / "oumma_v06_din_decisions.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")
    L.add("oumma_v06_free_mamluk_decision", "Affranchir un mamelouk", "Free a Mamluk")
    L.add("oumma_v06_free_mamluk_decision_desc", "Le meilleur soldat de votre régiment de mamelouks reçoit la liberté et une place à votre cour.",
          "The best soldier of your mamluk regiment receives his freedom and a place at your court.")
    L.add("oumma_v06_free_mamluk_decision_tooltip", "Exige un régiment de mamelouks.", "Requires a mamluk regiment.")
    L.add("oumma_v06_free_mamluk_decision_confirm", "Affranchir", "Free him")
    L.add("oumma_v06_free_mamluk_decision_effect_tt", "Un nouveau courtisan rejoint votre cour avec le trait #V Mamelouk d'origine#!. Il vous est très reconnaissant.",
          "A new courtier joins your court with the #V Mamluk Born#! trait. He is very grateful to you.")


if __name__ == "__main__":
    traits()
    lifestyle()
    focuses()
    perks()
    effects()
    decisions()
    write_loc(L, "oumma_v06_d")
    print("chantier D écrit :", len(TRAITS), "traits, 1 style de vie, 3 focus,", 9 * len(TREES), "avantages")
