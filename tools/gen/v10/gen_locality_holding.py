"""Type de propriété « Localité » : à la fois château, cité et temple, sur cinq niveaux.

Le bâtiment principal reprend, niveau par niveau, les effets des châteaux, cités et temples
vanilla sans compter deux fois ce qu'ils ont en commun. Le quartier principal propose les
bâtiments des trois types sans doublon. Les déclencheurs, valeurs, effets, quartiers et
traditions vanilla qui testent un château, une cité ou un temple sont recopiés pour accepter
aussi une localité.

Le type lui-même est ajouté par tools/gen/v07/gen_holdings.py et les gouvernements qui
l'acceptent par tools/gen/v07/gen_governments.py.

    python3 tools/gen/v10/gen_locality_holding.py
Relancer après chaque mise à jour du jeu (base/game).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
GAME = ROOT / "base/game/common"
MOD = ROOT / "mod/common"
HOLDING = "oumma_locality_holding"
LEVEL = "oumma_locality_0"
TYPES = {"castle": "00_castle_buildings.txt", "city": "00_city_buildings.txt", "temple": "00_temple_buildings.txt"}
HEADER = "\ufeff# Généré par tools/gen/v10/gen_locality_holding.py, ne pas modifier à la main.\n"

TOKEN = re.compile(r'#[^\n]*|"[^"]*"|[{}]|[<>!?=]=|[=<>]|[^\s{}=<>#"!?]+|[!?]')
OPERATORS = {"=", "?=", ">=", "<=", "!=", "==", "<", ">"}


# ---------------------------------------------------------------- lecture

def read(path):
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def parse(text):
    """Arbre de triplets (clé, opérateur, valeur) ; la valeur est un texte ou une liste."""
    tokens = [t for t in TOKEN.findall(text) if t[0] != "#"]
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos]
            pos += 1
            if pos < len(tokens) and tokens[pos] in OPERATORS:
                op, value = tokens[pos], tokens[pos + 1]
                pos += 2
                if value == "{":
                    value = block()
                    pos += 1
                items.append((key, op, value))
            else:
                items.append((key, None, None))
        return items

    return block()


def dump(items, depth=1):
    out, tab = [], "\t" * depth
    for key, op, value in items:
        if op is None:
            out.append(tab + key)
        elif isinstance(value, list):
            out.append(f"{tab}{key} {op} {{")
            out += dump(value, depth + 1)
            out.append(tab + "}")
        else:
            out.append(f"{tab}{key} {op} {value}")
    return out


def objects(path):
    """Objets de premier niveau d'un fichier, avec leur texte d'origine."""
    lines, depth, name, start = read(path).split("\n"), 0, None, 0
    for i, line in enumerate(lines):
        code = re.sub(r'"[^"]*"', "", line.split("#")[0])
        if depth == 0:
            m = re.match(r"([\w.:]+)\s*=\s*\{", code)
            if m:
                name, start = m[1], i
        depth += code.count("{") - code.count("}")
        if depth == 0 and name:
            yield name, "\n".join(lines[start:i + 1])
            name = None


def write(rel, text):
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HEADER + text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(path.relative_to(ROOT))


def constants():
    """Valeurs chiffrées de 00_building_values.txt, constantes @ comprises."""
    at, named = {}, {}

    def number(expr):
        expr = expr.strip()
        if expr.startswith("@["):
            names = re.sub(r"[a-z_]\w*", lambda m: repr(at[m[0]]), expr[2:-1])
            return float(eval(names, {"__builtins__": {}}))
        return at[expr[1:]] if expr.startswith("@") else float(expr)

    for line in read(GAME / "script_values/00_building_values.txt").split("\n"):
        m = re.match(r"(@?)(\w+)\s*=\s*(@\[[^\]]*\]|@\w+|-?[\d.]+)\s*(#.*)?$", line)
        if m:
            try:
                (at if m[1] else named)[m[2]] = number(m[3])
            except (KeyError, ValueError):
                pass
    return named


# ---------------------------------------------------------------- bâtiment principal

ERA = {2: "early", 3: "high", 4: "late", 5: "late"}
# Avantages propres au rang, en plus de ceux des trois types réunis.
RANK = {
    1: [("supply_limit_mult", "0.1")],
    2: [("all_tax_mult", "0.05")],
    3: [("all_tax_mult", "0.05"), ("prosperity_growth_factor", "0.05")],
    4: [("all_tax_mult", "0.05"), ("prosperity_growth_factor", "0.1")],
    5: [("all_tax_mult", "0.1"), ("prosperity_growth_factor", "0.15")],
}
OPINION = {3: "2", 4: "3", 5: "5"}
SCALES = ("character_culture_modifier", "character_government_modifier", "county_dynasty_modifier",
          "market_culture_modifier", "market_government_modifier", "market_rite_modifier",
          "province_culture_modifier", "province_rite_modifier", "province_terrain_modifier")


def flat(item):
    return " ".join(" ".join(dump([item], 0)).split())


def merged_needs(sources):
    """Besoins des trois types. Un même besoin ne compte qu'une fois, avec tous ses effets."""
    needs = {}
    for name, src in sources.items():
        for item in src:
            if item[0] != "trade_good_need":
                continue
            # Les temples doublent les besoins alimentaires avec leurs propres interdits.
            if name == "temple" and ("amount", "=", "food_resource_need") in item[2]:
                continue
            base = [x for x in item[2] if x[0] != "modifiers"]
            mods = next((x[2] for x in item[2] if x[0] == "modifiers"), [])
            entry = needs.setdefault(repr(base), (base, {}))
            for scope, _, values in mods:
                bucket = entry[1].setdefault(scope, [])
                bucket += [v for v in values if v not in bucket]
    out = []
    for base, mods in needs.values():
        out.append(("trade_good_need", "=", base + [("modifiers", "=", [(s, "=", v) for s, v in mods.items()])]))
    return out


def main_building(n, blocks, raw_assets, values):
    top = min(n, 4)
    src = {k: blocks[k][f"{k}_0{top}"] for k in TYPES}

    def one(kind, key):
        return next(x[2] for x in src[kind] if x[0] == key)

    def beyond(name):
        """Cinquième niveau : un pas de plus que le quatrième."""
        if n < 5 or name not in values:
            return name
        m = re.match(r"(.*_tier_)(\d)$", name)
        step = values[name] - values[f"{m[1]}{int(m[2]) - 2 if int(m[2]) > 5 else int(m[2]) - 1}"]
        return f"{values[name] + step:.4f}".rstrip("0").rstrip(".")

    castle, city, temple = (dict((k, v) for k, _, v in one(t, "province_modifier")) for t in TYPES)
    province = {k: beyond(v) for k, v in castle.items()}
    province["building_slots_for_host_district"] = str(n)
    province["province_size_baseline_add"] = beyond(city["province_size_baseline_add"])
    # Les trois revenus existent ensemble, au barème commun des châteaux et des temples.
    province["monthly_urban_tax"] = beyond(castle["monthly_civic_tax"])
    province["monthly_religious_tax"] = beyond(temple["monthly_religious_tax"])
    for key in set(city) | set(temple):
        province.setdefault(key, city.get(key, temple.get(key)))
    if n == 5:
        province["supply_limit_mult"] = "0.25"
    for key, value in RANK[n]:
        province[key] = str(round(float(province.get(key, 0)) + float(value), 2)) if key == "supply_limit_mult" else value
    if n in OPINION:
        province["popular_opinion_add"] = OPINION[n]

    out = [f"{LEVEL}{n} = {{", "\tconstruction_time = slow_construction_time", raw_assets[top]]
    if n == 1:
        out += dump([("can_construct_potential", "=", [("barony_cannot_construct_holding", "=", "no"),
                                                       ("oumma_locality_can_be_founded_trigger", "=", "yes")]),
                     ("can_construct_showing_failures_only", "=", one("city", "can_construct_showing_failures_only"))])
    else:
        era = [("trigger_if", "=", [
            ("limit", "=", [("NOR", "=", [
                ("culture", "=", [("has_cultural_parameter", "=", "next_level_cities")]),
                ("culture", "=", [("has_cultural_parameter", "=", "temple_next_level")])])]),
            (f"building_holding_{ERA[n]}_medieval_trigger", "=", "yes")])]
        if n > 2:
            before = "high" if n >= 4 else "early"
            era.append(("trigger_else", "=", [(f"building_holding_{before}_medieval_trigger", "=", "yes")]))
        out += dump([("can_construct_potential", "=", [("building_requirement_tribal", "=", "no")]),
                     ("can_construct_showing_failures_only", "=", era)])
    if n == 5:
        out += ["\tcan_construct = {", "\t\tcustom_tooltip = {", "\t\t\ttext = oumma_locality_imperial_seat_tt",
                "\t\t\toumma_locality_imperial_seat_trigger = yes", "\t\t}", "\t}"]
    out.append("\tcost_gold = " + ("oumma_caliphal_imperial_city_cost" if n == 5 else f"main_building_tier_{n}_cost"))
    if n < 5:
        out.append(f"\tnext_building = {LEVEL}{n + 1}")
    for key in ("levy", "max_garrison", "garrison_reinforcement_factor"):
        out.append(f"\t{key} = {beyond(one('castle', key))}")
    out += dump([("province_modifier", "=", [(k, "=", v) for k, v in province.items()]),
                 ("county_modifier", "=", one("city", "county_modifier"))])
    if n == 5:
        out += dump([("character_modifier", "=", [("monthly_prestige", "=", "8")])])
    # Le moteur refuse deux blocs de même portée et de même paramètre : leurs effets sont réunis.
    scaled = {}
    for kind in TYPES:
        for item in src[kind]:
            if item[0] not in SCALES:
                continue
            conditions = [x for x in item[2] if x[0] in ("parameter", "terrain")]
            effects = scaled.setdefault((item[0], flat(("", "=", conditions))), (item[0], "=", list(conditions)))[2]
            effects += [x for x in item[2] if x not in effects]
    out += dump(scaled.values())
    out += dump(merged_needs(src))
    out += [f"\tflag = {f}" for f in ("castle", "city", "temple", "oumma_locality")]
    if n == 1:
        out.append('\ttype_icon = "holding_buildings/oumma_locality.dds"')
        out += dump([("ai_value", "=", [("base", "=", "100")])])
    else:
        out += dump([("ai_value", "=", one("castle", "ai_value"))])
    out += dump([("on_complete", "=", one("temple", "on_complete"))])
    out.append("}")
    return "\n".join(out)


def gen_buildings():
    folder = GAME / "buildings/holding_buildings"
    blocks = {k: {i[0]: i[2] for i in parse(read(folder / f)) if isinstance(i[2], list)} for k, f in TYPES.items()}
    text = read(folder / TYPES["city"])
    defs = [l for l in text.split("\n") if l.startswith("@")]
    raw = {}
    for name, body in objects(folder / TYPES["city"]):
        lines, depth, keep = body.split("\n"), 0, []
        inside = False
        for line in lines:
            code = re.sub(r'"[^"]*"', "", line.split("#")[0])
            if depth == 1 and re.match(r"\s*assets\s*=", code):
                inside = True
            depth += code.count("{") - code.count("}")
            if inside:
                keep.append(line)
                inside = depth > 1 or not keep[1:]
        raw[int(name[-1])] = "\n".join(keep)
    known = {"assets", "ai_value", "can_construct_potential", "can_construct_showing_failures_only", "construction_time",
             "cost_gold", "county_modifier", "flag", "garrison_reinforcement_factor", "levy", "max_garrison",
             "next_building", "on_complete", "province_modifier", "trade_good_need", "type_icon", *SCALES}
    for kind in TYPES:
        for n in range(1, 5):
            extra = {i[0] for i in blocks[kind][f"{kind}_0{n}"]} - known
            assert not extra, (kind, n, extra)  # une mise à jour du jeu a ajouté un champ
    values = constants()
    body = "\n\n".join(main_building(n, blocks, raw, values) for n in range(1, 6))
    write("buildings/oumma_locality_buildings.txt", "\n".join(defs) + "\n\n" + body)


# ---------------------------------------------------------------- quartier principal et conversion

def merged_district_buildings():
    districts = {i[0]: i[2] for i in parse(read(GAME / "districts/holding_districts.txt"))}
    out = []
    for name in ("castle_holding_district", "city_holding_district", "temple_holding_district"):
        for key, _, _ in next(i[2] for i in districts[name] if i[0] == "buildings"):
            if key not in out:
                out.append(key)
    return out


def chains(first_levels):
    nexts = {}
    for path in (GAME / "buildings").rglob("*.txt"):
        for name, _, body in parse(read(path)):
            if isinstance(body, list):
                nexts[name] = next((i[2] for i in body if i[0] == "next_building"), None)
    out = {}
    for first in first_levels:
        chain, key = [], first
        while key:
            chain.append(key)
            key = nexts[key]
        out[first] = chain
    return out


def gen_district(buildings):
    out = ["oumma_locality_holding_district = {", f"\tprimary_building = {LEVEL}1", "\tbackground = {",
           '\t\treference = "gfx/interface/illustrations/event_scenes/mosque.dds"', "\t}", "\ttype = holding",
           "\tbuildings = {"]
    out += ["\t\t" + b for b in buildings] + ["\t}", "}"]
    write("districts/oumma_locality_districts.txt", "\n".join(out))


def gen_conversion(buildings):
    """La conversion remplace le quartier principal : on note ses bâtiments, puis on les repose."""
    keep, back = [], []
    for first, chain in chains(buildings).items():
        var = "oumma_kept_" + re.sub(r"_0?1$", "", first)
        for i in range(len(chain), 0, -1):
            keep += [f"\t{'if' if i == len(chain) else 'else_if'} = {{",
                     f"\t\tlimit = {{ has_building_or_higher = {chain[i - 1]} }}",
                     f"\t\tset_variable = {{ name = {var} value = {i} }}", "\t}"]
        back += ["\tif = {", f"\t\tlimit = {{ has_variable = {var} }}"]
        for i in range(len(chain), 0, -1):
            back += [f"\t\t{'if' if i == len(chain) else 'else_if'} = {{", "\t\t\tlimit = {",
                     f"\t\t\t\tvar:{var} = {i}", f"\t\t\t\tNOT = {{ has_building_or_higher = {chain[i - 1]} }}", "\t\t\t}",
                     f"\t\t\tholding_district = {{ add_building = {chain[i - 1]} }}", "\t\t}"]
        back += [f"\t\tremove_variable = {var}", "\t}"]
    write("scripted_effects/oumma_locality_buildings_effects.txt",
          "\n".join(["# Province scope. Levels of the main district's buildings, before the conversion.",
                     "oumma_locality_remember_buildings_effect = {", *keep, "}", "",
                     "# Province scope. Puts back what the new main district lost.",
                     "oumma_locality_restore_buildings_effect = {", *back, "}"]))


# ---------------------------------------------------------------- château, cité et temple à la fois

TESTS = re.compile(r"has_holding_type\s*=\s*(?:castle|city|church)_holding\b"
                   r"|(has_building(?:_or_higher)?)\s*=\s*(?:castle|city|temple)_(0[1-4])(?!\w)")
SKIP = {
    # Listes chiffrées de l'Asie et des Mandalas, sans rapport avec le Dar.
    "serenity_third_tier_trigger", "serenity_fourth_tier_trigger", "serenity_fifth_tier_trigger",
    "temp_num_qualifying_counties_count", "hunting_eagle_sell_value",
}


def widen(text):
    def both(m):
        ours = f"{m[1]} = oumma_locality_{m[2]}" if m[1] else f"has_holding_type = {HOLDING}"
        return f"OR = {{ {m[0]} {ours} }}"
    return "\n".join(TESTS.sub(both, line) if not line.lstrip().startswith("#") else line for line in text.split("\n"))


def gen_compat(folder, name):
    out = []
    for path in sorted((GAME / folder).glob("*.txt")):
        for key, text in objects(path):
            if key == "building_requirement_castle_city_church":
                # Une branche par type : la localité a la sienne, l'infobulle reste simple.
                last = "\ttrigger_else = {"
                assert text.count(last) == 1
                text = text.replace(last, "\n".join(["\ttrigger_else_if = {", f"\t\tlimit = {{ has_holding_type = {HOLDING} }}",
                                                     "\t\thas_building_or_higher = oumma_locality_$LEVEL$", "\t}", last]))
                out.append(f"# {path.name}\n{text}")
            elif key not in SKIP and TESTS.search(text):
                out.append(f"# {path.name}\n{widen(text)}")
    assert out, folder
    write(f"{folder}/{name}", "\n\n".join(out))


def gen_compat_effects():
    base = GAME / "scripted_effects"
    get = lambda f, k: dict(objects(base / f))[k]
    clan = widen(get("00_holding_effects.txt", "clan_convert_capital_effect"))
    out = ["# 00_holding_effects.txt\n" + clan]
    ours = {
        "destroy_or_downgrade_temple_effect": [
            line for n in range(5, 1, -1) for line in (
                f"\t\t{'if' if n == 5 else 'else_if'} = {{", f"\t\t\tlimit = {{ has_building = {LEVEL}{n} }}",
                f"\t\t\tholding_district = {{", f"\t\t\t\tremove_building = {LEVEL}{n}",
                f"\t\t\t\thidden_effect = {{ add_building = {LEVEL}{n - 1} }}", "\t\t\t}", "\t\t}")],
        "add_next_temple_tier_effect": [
            "\t\tif = {", f"\t\t\tlimit = {{ NOT = {{ has_building_or_higher = {LEVEL}4 }} }}",
            "\t\t\tupgrade_holding_primary_building_effect = yes", "\t\t}"],
    }
    for key, body in ours.items():
        original = get("00_building_effects.txt", key).split("\n")
        out.append("\n".join(["# 00_building_effects.txt", f"{key} = {{", "\tif = {",
                              f"\t\tlimit = {{ has_holding_type = {HOLDING} }}", *body, "\t}", "\telse = {",
                              *("\t" + l for l in original[1:-1]), "\t}", "}"]))
    write("scripted_effects/zz_oumma_locality_compat.txt", "\n\n".join(out))


def gen_regular_districts():
    src = GAME / "districts/regular_districts.txt"
    text = widen(read(src))
    assert HOLDING in text
    write("districts/regular_districts.txt", "# Copie de base/game/common/districts/regular_districts.txt\n" + text)


def main():
    buildings = merged_district_buildings()
    gen_buildings()
    gen_district(buildings)
    gen_conversion(buildings)
    gen_regular_districts()
    for folder in ("scripted_triggers", "script_values", "culture/traditions"):
        gen_compat(folder, "zz_oumma_locality_compat.txt")
    gen_compat_effects()


if __name__ == "__main__":
    main()
