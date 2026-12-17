"""Chantier C (0.6.1) : quatre quartiers islamiques (districts du jeu de base, sans DLC).

Chaque quartier a un bâtiment principal à 4 niveaux (comme les districts vanilla) et 3 bâtiments à 3 niveaux.
Chaque année, chaque front éveillé compte les niveaux construits dans ses comtés : 1 point d'indicateur
pour 3 niveaux, au plus 15 points par indicateur (la Pression baisse au lieu de monter).

Écrit : mod/common/districts/oumma_v06_districts.txt, mod/common/buildings/oumma_v06_buildings.txt,
mod/common/script_values/oumma_v06_district_values.txt, mod/common/scripted_effects/oumma_v06_district_effects.txt,
mod/common/on_action/oumma_v06_c_on_actions.txt et les textes (loc.py).
"""
import pathlib

from loc import Loc, write_loc

ROOT = pathlib.Path(__file__).resolve().parents[3]
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_v06_c.py : ne pas modifier à la main.\n"
POINTS_PER_LEVELS = 3  # 3 niveaux construits = 1 point d'indicateur
CAP = 15

# Les modificateurs ont été vérifiés dans l'export moteur 1.21.0 et dans les bâtiments vanilla.
# "x" = valeur multipliée par le niveau ; (bloc, nom, valeur par niveau)
DISTRICTS = [
    dict(key="madrasa", indicator="authority", track="urban",
         icon="special_buildings/al-azhar_university.dds",
         bg="gfx/interface/illustrations/event_scenes/bp2_university_mena.dds",
         ai="ai_pious_building_preference_modifier",
         pb=[("character", "monthly_piety", 0.1), ("province", "control_baseline_add", 2)],
         fr=("Quartier des madrasas", "Madrasa", "Les étudiants viennent de loin écouter les maîtres : leurs ijâzas portent le nom de la ville dans toute l'Oumma.",
             "l'#V Autorité#! du front"),
         en=("Madrasa Quarter", "Madrasa", "Students travel from afar to hear the masters: their ijazas carry the city's name across the Ummah.",
             "the front's #V Authority#!"),
         buildings=[
             dict(key="oumma_madrasa_hall", icon="special_buildings/al_qarawiyyin_university.dds",
                  mods=[("character", "monthly_piety", 0.1), ("province", "control_baseline_add", 1)],
                  fr=("Salle d'enseignement", "Le maître s'assoit contre une colonne, ses élèves en cercle autour de lui : c'est la halqa, le cercle du savoir."),
                  en=("Teaching Hall", "The master sits against a pillar with his students in a circle around him: the halqa, the circle of learning.")),
             dict(key="oumma_library", icon="regular_buildings/library.dds",
                  mods=[("character", "monthly_lifestyle_xp_gain_mult", 0.03)],
                  fr=("Maison des livres", "Copistes et relieurs travaillent sans relâche : chaque traité copié ici part enrichir une autre bibliothèque."),
                  en=("House of Books", "Copyists and binders work without rest: every treatise copied here goes on to enrich another library.")),
             dict(key="oumma_observatory", icon="special_buildings/dengfeng_observatory.dds",
                  mods=[("character", "monthly_prestige", 0.1)],
                  fr=("Observatoire", "Les astronomes y fixent l'heure des prières et la direction de la qibla, et dressent des tables que l'on recopie jusqu'en Occident."),
                  en=("Observatory", "Astronomers fix the hours of prayer and the direction of the qibla here, and draw up tables that are copied as far as the West.")),
         ]),
    dict(key="souk", indicator="prosperity", track="urban",
         icon="district_buildings/market_district.dds",
         bg="gfx/interface/illustrations/event_scenes/market_east_crowd.dds",
         ai="ai_economical_building_preference_modifier",
         pb=[("province", "monthly_commerce_tax", 0.4), ("province", "commerce_tax_mult", 0.02),
             ("province", "prosperity_per_province_size_level", 0.01)],
         fr=("Quartier du souk", "Souk", "Sous les voûtes du souk, chaque métier a sa rue et le muhtasib veille sur les poids et les prix.",
             "la #V Prospérité#! du front"),
         en=("Souk Quarter", "Souk", "Beneath the vaults of the souk, every trade has its street and the muhtasib watches over weights and prices.",
             "the front's #V Prosperity#!"),
         buildings=[
             dict(key="oumma_qaysariyya", icon="regular_buildings/wholesale_market.dds",
                  mods=[("province", "monthly_artisan_tax", 0.3), ("province", "artisan_tax_mult", 0.02)],
                  fr=("Qaysariyya", "Ce marché couvert et fermé la nuit abrite les étoffes précieuses, les bijoux et les parfums."),
                  en=("Qaysariyya", "This covered market, locked at night, shelters precious cloth, jewels and perfumes.")),
             dict(key="oumma_caravanserai", icon="regular_buildings/caravanserai.dds",
                  mods=[("province", "prosperity_growth", 0.01)],
                  fr=("Caravansérail", "Les caravanes y déchargent leurs bêtes, et les marchands de dix pays y dorment sous le même toit."),
                  en=("Caravanserai", "Caravans unload their beasts here, and merchants from ten lands sleep under the same roof.")),
             dict(key="oumma_dar_al_darb", icon="resource_buildings/mint.dds",
                  mods=[("province", "monthly_commerce_tax", 0.3)],
                  fr=("Dâr al-darb", "L'atelier monétaire frappe dinars et dirhams au nom du souverain : une monnaie sûre attire le commerce."),
                  en=("Dar al-Darb", "The mint strikes dinars and dirhams in the ruler's name: sound coin draws trade.")),
         ]),
    dict(key="waqf", indicator="cohesion", track="urban",
         icon="special_buildings/the_friday_mosque.dds",
         bg="gfx/interface/illustrations/event_scenes/mosque.dds",
         ai="ai_pious_building_preference_modifier",
         pb=[("province", "popular_opinion_add", 3), ("character", "monthly_piety", 0.1)],
         fr=("Quartier de la mosquée et des waqfs", "Mosquée du vendredi", "Autour de la grande mosquée, les fondations pieuses nourrissent, soignent et instruisent les croyants.",
             "la #V Cohésion#! du front"),
         en=("Mosque and Waqf Quarter", "Friday Mosque", "Around the great mosque, pious foundations feed, heal and teach the faithful.",
             "the front's #V Cohesion#!"),
         buildings=[
             dict(key="oumma_bimaristan", icon="resource_buildings/local_hospital.dds",
                  mods=[("county", "epidemic_resistance", 2.5)],
                  fr=("Bîmâristân", "Cet hôpital soigne riches et pauvres sans distinction, aux frais d'une fondation pieuse."),
                  en=("Bimaristan", "This hospital treats rich and poor alike, paid for by a pious foundation.")),
             dict(key="oumma_waqf_foundation", icon="regular_buildings/guild_charities.dds",
                  mods=[("province", "popular_opinion_add", 2), ("character", "monthly_piety", 0.05)],
                  fr=("Fondation pieuse", "Des boutiques et des terres données à perpétuité : leurs revenus entretiennent la mosquée, l'école et la soupe des pauvres."),
                  en=("Pious Foundation", "Shops and lands given in perpetuity: their income keeps up the mosque, the school and the poor's kitchen.")),
             dict(key="oumma_sabil", icon="special_buildings/bath_house.dds",
                  mods=[("province", "popular_opinion_add", 2)],
                  fr=("Sabil et hammam", "Une fontaine publique et des bains : offrir de l'eau au passant est une aumône qui ne s'épuise pas."),
                  en=("Sabil and Hammam", "A public fountain and baths: offering water to passers-by is a charity that never runs dry.")),
         ]),
    dict(key="ribat", indicator="pressure", track="standard",
         icon="district_buildings/barracks_district.dds",
         bg="gfx/interface/illustrations/event_scenes/armory.dds",
         ai="ai_general_building_modifier",
         pb=[("province", "levy_size", 0.05), ("province", "garrison_size", 0.05)],
         fr=("Quartier du ribat et des casernes", "Ribat", "Mi-couvent, mi-forteresse, le ribat accueille les volontaires qui gardent la frontière de l'Islam.",
             "la #V Pression#! du front"),
         en=("Ribat and Barracks Quarter", "Ribat", "Half convent, half fortress, the ribat houses the volunteers who guard the frontier of Islam.",
             "the front's #V Pressure#!"),
         buildings=[
             dict(key="oumma_barracks", icon="regular_buildings/barracks.dds",
                  mods=[("province", "levy_size", 0.05)],
                  fr=("Caserne", "Les soldats de métier y vivent et s'y entraînent, prêts à partir dès l'appel."),
                  en=("Barracks", "Professional soldiers live and drill here, ready to march at the first call.")),
             dict(key="oumma_maydan", icon="regular_buildings/cavalry_stables.dds",
                  mods=[("character", "knight_effectiveness_mult", 0.05)],
                  fr=("Maydân", "Sur ce grand terrain, cavaliers et archers montés s'exercent à la furusiyya sous l'œil des maîtres."),
                  en=("Maydan", "On this great field, horsemen and mounted archers practise furusiyya under the masters' eye.")),
             dict(key="oumma_manar", icon="regular_buildings/watchtowers.dds",
                  mods=[("province", "hostile_raid_time", 0.25), ("province", "defender_holding_advantage", 2)],
                  fr=("Tours de guet", "Des feux allumés de tour en tour annoncent l'ennemi en une nuit sur toute la côte."),
                  en=("Watchtowers", "Fires lit from tower to tower announce the enemy along the whole coast in a single night.")),
         ]),
]

IND_FR = {"authority": "Autorité", "prosperity": "Prospérité", "cohesion": "Cohésion", "pressure": "Pression"}
IND_EN = {"authority": "Authority", "prosperity": "Prosperity", "cohesion": "Cohesion", "pressure": "Pressure"}
ROMAN = {1: "", 2: " II", 3: " III", 4: " IV"}

L = Loc()


def fmt(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s


def modblocks(mods, level, extra=None):
    blocks = {}
    for block, name, val in mods:
        blocks.setdefault(block, []).append((name, fmt(val * level)))
    for block, name, val in (extra or []):
        blocks.setdefault(block, []).append((name, val))
    o = []
    for block in ("character", "province", "county"):
        if block in blocks:
            o.append(f"\t{block}_modifier = {{\n" + "".join(f"\t\t{n} = {v}\n" for n, v in blocks[block]) + "\t}\n")
    return "".join(o)


def ai_lines(d):
    """Préférence IA du quartier, sans doubler ai_general_building_modifier."""
    lines = [d["ai"]] if d["ai"] != "ai_general_building_modifier" else []
    return "".join(f"\t\t{x} = yes\n" for x in lines + ["ai_general_building_modifier"])


def is_muslim_holder():
    return "\t\tscope:holder ?= { oumma_is_muslim_trigger = yes }\n"


def districts():
    o = [HEAD, "# Quartiers islamiques : construits comme les districts vanilla, dans un comté tenu par un musulman.\n\n"]
    for d in DISTRICTS:
        k = d["key"]
        o.append(f"oumma_{k}_district = {{\n\tprimary_building = pb_oumma_{k}_01\n\tdistrict_track = {d['track']}\n\n"
                 f"\tbackground = {{\n\t\treference = \"{d['bg']}\"\n\t}}\n\n\tcan_be_replaced = yes\n\n"
                 f"\tcan_construct_potential = {{\n{is_muslim_holder()}\t}}\n\n\tbuildings = {{\n")
        for b in d["buildings"]:
            o.append(f"\t\t{b['key']}_1\n")
        o.append("\t}\n}\n\n")
    (MOD / "common" / "districts").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "districts" / "oumma_v06_districts.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def buildings():
    o = [HEAD]
    for d in DISTRICTS:
        k = d["key"]
        o.append(f"\n### {d['fr'][0]} ###\n\n")
        for t in range(1, 5):
            extra = [("province", "building_slots_for_host_district", str(t))]
            o.append(f"pb_oumma_{k}_0{t} = {{\n\tconstruction_time = district_tier_{t}_construction_time\n"
                     f"\tcost_gold = district_tier_{t}_cost\n")
            if t == 1:
                o.append(f"\ttype_icon = \"{d['icon']}\"\n\tcan_construct_potential = {{\n{is_muslim_holder()}\t}}\n")
            else:
                o.append(f"\tcan_construct_showing_failures_only = {{\n\t\tholding_district_level_{t}_trigger = yes\n\t}}\n")
            o.append(modblocks(d["pb"], t, extra))
            if t < 4:
                o.append(f"\tnext_building = pb_oumma_{k}_0{t + 1}\n")
            ai_tail = "\t\tai_regular_new_district_modifier = yes\n" if t == 1 else f"\t\tai_regular_district_upgrade_modifier = {{ LEVEL = {t} }}\n"
            o.append(f"\tai_value = {{\n\t\tbase = 10\n{ai_lines(d)}"
                     f"\t\tai_capital_preference_modifier = yes\n{ai_tail}\t}}\n}}\n\n")
        for b in d["buildings"]:
            bk = b["key"]
            for lv in range(1, 4):
                o.append(f"{bk}_{lv} = {{\n")
                if lv == 1:
                    o.append(f"\ttype_icon = \"{b['icon']}\"\n")
                if lv < 3:
                    o.append(f"\tnext_building = {bk}_{lv + 1}\n")
                o.append(f"\tcost_gold = regular_building_cost_tier_{lv}\n"
                         f"\tconstruction_time = construction_time_{[6, 9, 12][lv - 1]}_months\n")
                if lv > 1:
                    o.append(f"\tdistrict_level_requirement = {lv}\n")
                o.append(modblocks(b["mods"], lv))
                ai_tail = "\t\tai_regular_new_building_modifier = yes\n" if lv == 1 else ""
                o.append(f"\tai_value = {{\n\t\tbase = 10\n{ai_lines(d)}{ai_tail}\t}}\n}}\n\n")
    (MOD / "common" / "buildings").mkdir(parents=True, exist_ok=True)
    (MOD / "common" / "buildings" / "oumma_v06_buildings.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def values():
    """Niveaux construits dans un front (scope : sous-région), puis points d'indicateur."""
    o = [HEAD, f"# Un quartier complet compte 4 + 3 x 3 = 13 niveaux. {POINTS_PER_LEVELS} niveaux = 1 point, au plus {CAP}.\n\n"]
    for d in DISTRICTS:
        k = d["key"]
        checks = [f"pb_oumma_{k}_0{t}" for t in range(1, 5)]
        for b in d["buildings"]:
            checks += [f"{b['key']}_{lv}" for lv in range(1, 4)]
        o.append(f"oumma_v06_district_levels_{k} = {{\n\tvalue = 0\n\tevery_situation_sub_region_county = {{\n"
                 f"\t\tevery_county_province = {{\n\t\t\tlimit = {{ province_has_district = oumma_{k}_district }}\n")
        for c in checks:
            o.append(f"\t\t\tif = {{ limit = {{ has_building_or_higher = {c} }} add = 1 }}\n")
        o.append("\t\t}\n\t}\n}\n\n")
        o.append(f"oumma_v06_district_points_{k} = {{\n\tvalue = oumma_v06_district_levels_{k}\n"
                 f"\tdivide = {POINTS_PER_LEVELS}\n\tfloor = yes\n\tmax = {CAP}\n}}\n\n")
    (MOD / "common" / "script_values" / "oumma_v06_district_values.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")


def effects():
    o = [HEAD, "# Chaque année : les quartiers de chaque front éveillé poussent la cible de leur indicateur.\n",
         "# Lu par oumma_front_<indicateur>_target (retouche patch_054.py) : var oumma_dist_<indicateur>.\n",
         "oumma_v06_district_tally_effect = {\n\tsituation:oumma_situation ?= {\n\t\tevery_situation_sub_region = {\n"
         "\t\t\tlimit = { has_variable = oumma_awake }\n"]
    for d in DISTRICTS:
        o.append(f"\t\t\tset_variable = {{ name = oumma_dist_{d['indicator']} value = oumma_v06_district_points_{d['key']} }}\n")
    o.append("\t\t}\n\t}\n}\n")
    (MOD / "common" / "scripted_effects" / "oumma_v06_district_effects.txt").write_text("\ufeff" + "".join(o), encoding="utf-8")
    on = [HEAD, "\nyearly_global_pulse = {\n\ton_actions = { oumma_v06_c_yearly_global }\n}\n\n",
          "oumma_v06_c_yearly_global = {\n\teffect = {\n\t\toumma_v06_district_tally_effect = yes\n\t}\n}\n"]
    (MOD / "common" / "on_action" / "oumma_v06_c_on_actions.txt").write_text("\ufeff" + "".join(on), encoding="utf-8")


def texts():
    for d in DISTRICTS:
        k = d["key"]
        dk = f"oumma_{k}_district"
        fr_name, fr_pb, fr_flavor, fr_ind = d["fr"]
        en_name, en_pb, en_flavor, en_ind = d["en"]
        verb_fr = "fait baisser" if d["indicator"] == "pressure" else "renforce"
        verb_en = "lowers" if d["indicator"] == "pressure" else "strengthens"
        L.add(dk, fr_name, en_name)
        L.add(dk + "_desc",
              f"$DISTRICT_FOCUS_HEADING$#indent_newline:6 $BULLET_WITH_TAB$Chaque année, {verb_fr} {fr_ind} : 1 point pour {POINTS_PER_LEVELS} niveaux construits dans le front, au plus {CAP}#!",
              f"$DISTRICT_FOCUS_HEADING$#indent_newline:6 $BULLET_WITH_TAB$Every year, {verb_en} {en_ind}: 1 point per {POINTS_PER_LEVELS} levels built in the front, up to {CAP}#!")
        L.add(dk + "_desc_flavor", fr_flavor, en_flavor)
        for t in range(1, 5):
            pk = f"pb_oumma_{k}_0{t}"
            L.add(f"building_type_{pk}", f"${dk}$" if t == 1 else fr_pb + ROMAN[t], f"${dk}$" if t == 1 else en_pb + ROMAN[t])
            L.add(f"building_type_{pk}_desc", f"${dk}_desc_flavor$", f"${dk}_desc_flavor$")
            L.add(pk, fr_pb + ROMAN[t], en_pb + ROMAN[t])
        for b in d["buildings"]:
            for lv in range(1, 4):
                key = f"{b['key']}_{lv}"
                L.add(f"building_type_{key}", b["fr"][0] + ROMAN[lv], b["en"][0] + ROMAN[lv])
                L.add(f"building_type_{key}_desc", b["fr"][1], b["en"][1])
                L.add(key, b["fr"][0] + ROMAN[lv], b["en"][0] + ROMAN[lv])
    write_loc(L, "oumma_v06_c")


if __name__ == "__main__":
    districts()
    buildings()
    values()
    effects()
    texts()
    print("chantier C écrit :", len(DISTRICTS), "quartiers,", sum(len(d["buildings"]) for d in DISTRICTS) * 3 + 16, "bâtiments")
