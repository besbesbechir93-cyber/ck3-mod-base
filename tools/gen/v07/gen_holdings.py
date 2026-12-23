"""Ajoute les 4 quartiers islamiques au menu de construction (0.7.3).

Le jeu ne propose dans une baronnie que les quartiers listés par son type de holding
(common/holdings/00_holdings.txt, champ districts). Sans cela, madrasa, souk, mosquée-waqfs
et ribat n'apparaissent jamais. On recopie le fichier vanilla sous le même nom (il remplace
l'original) en ajoutant nos quartiers aux holdings château, cité et temple, puis le type
« Localité » du Dar, qui réunit les quartiers de ces trois types
(bâtiments et quartier principal : tools/gen/v10/gen_locality_holding.py).

    python3 tools/gen/v07/gen_holdings.py
Relancer après chaque mise à jour du jeu (base/game).
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "base/game/common/holdings/00_holdings.txt"
DST = ROOT / "mod/common/holdings/00_holdings.txt"
OUMMA = ["oumma_madrasa_district", "oumma_souk_district", "oumma_waqf_district", "oumma_ribat_district"]
HOLDINGS = ["castle_holding", "city_holding", "church_holding"]


LOCALITY = "oumma_locality_holding"


def locality(text):
    """Le nouveau type : tous les quartiers du château, de la cité et du temple, une seule fois."""
    districts = []
    for h in HOLDINGS:
        body = text[text.index(f"\n{h} = {{"):]
        for line in body[body.index("districts = {"):body.index("\n\t}")].split("\n")[1:]:
            name = line.split("#")[0].strip()
            if name and name not in districts:
                districts.append(name)
    return "\n".join(["", "# Le Destin de l'Oumma : à la fois château, cité et temple.", f"{LOCALITY} = {{",
                      f"\tprimary_district = {LOCALITY}_district", "", "\tcan_be_inherited = yes", "",
                      "\tdistricts = {", *("\t\t" + d for d in districts), "\t}", "}", ""])


def main():
    text = SRC.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    out, current = [], None
    for line in text.split("\n"):
        s = line.strip()
        if line and not line[0].isspace() and s.endswith("= {"):
            current = s.split()[0]
        out.append(line)
        if current in HOLDINGS and s == "bureaucratic_district":
            out.append("")
            out.append("\t\t#Le Destin de l'Oumma : quartiers islamiques")
            out.extend("\t\t" + d for d in OUMMA)
    res = "\n".join(out)
    for h in HOLDINGS:
        assert res.count("oumma_madrasa_district") == len(HOLDINGS), res.count("oumma_madrasa_district")
    res = res.rstrip("\n") + "\n" + locality(res)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text("\ufeff# Copie de base/game/common/holdings/00_holdings.txt générée par tools/gen/v07/gen_holdings.py\n" + res, encoding="utf-8")
    print(DST.relative_to(ROOT))


if __name__ == "__main__":
    main()
