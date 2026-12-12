PRAG_ZUTO = 32
PRAG_CRVENO = 38
PRAG_UV = 8

BOJE = {"ZELENO": "#23804F", "ŽUTO": "#C98B00", "CRVENO": "#C93A26"}

SAVJETI = {
    "ZELENO": [
        "Normalne aktivnosti napolju.",
        "Pij vodu i kad nisi žedan.",
    ],
    "ŽUTO": [
        "Izbjegavaj direktno sunce i nosi kapu.",
        "Trening i šetnju pomjeri na jutro ili veče.",
        "Pij vodu na svakih pola sata.",
    ],
    "CRVENO": [
        "Ne izlazi bez potrebe između 11 i 18h.",
        "Preko dana zatvori prozore i roletne, provjetravaj noću.",
        "Javi se starijim komšijama i rođacima.",
        "Potraži hlad i vodu na mapi osvježenja.",
    ],
}


def nivo_opasnosti(osjecaj, uv=None, osjetljiv=False):
    pomak = 2 if osjetljiv else 0
    if osjecaj >= PRAG_CRVENO - pomak:
        return "CRVENO"
    if osjecaj >= PRAG_ZUTO - pomak:
        return "ŽUTO"
    if uv is not None and uv >= PRAG_UV:
        return "ŽUTO"
    return "ZELENO"


def najbolji_termin(sati, osjetljiv=False):
    najbolji, trenutni = None, None
    for _, red in sati[(sati["sat"] >= 6) & (sati["sat"] <= 22)].iterrows():
        uv = red["uv"] if "uv" in sati.columns else None
        if nivo_opasnosti(red["osjecaj"], uv, osjetljiv) == "ZELENO":
            trenutni = (trenutni[0], red["sat"]) if trenutni else (red["sat"], red["sat"])
            if najbolji is None or trenutni[1] - trenutni[0] > najbolji[1] - najbolji[0]:
                najbolji = trenutni
        else:
            trenutni = None
    return najbolji


def toplotni_talas(t_max_po_danima, prag=35, broj_dana=3):
    zaredom = 0
    for t in t_max_po_danima:
        zaredom = zaredom + 1 if t >= prag else 0
        if zaredom >= broj_dana:
            return True
    return False
