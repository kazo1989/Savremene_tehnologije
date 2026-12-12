from math import radians, sin, cos, asin, sqrt

import pandas as pd

MJESECI = {5: "maj", 6: "jun", 7: "jul", 8: "avgust", 9: "septembar"}


def ocisti_sate(df):
    df = df.copy()
    df["vrijeme"] = pd.to_datetime(df["vrijeme"])
    df = df.dropna(subset=["osjecaj"]).drop_duplicates(subset="vrijeme")
    df["sat"] = df["vrijeme"].dt.hour
    df["mjesec"] = df["vrijeme"].dt.month
    df["godina"] = df["vrijeme"].dt.year
    return df.sort_values("vrijeme").reset_index(drop=True)


def ocisti_dane(df):
    df = df.copy()
    df["datum"] = pd.to_datetime(df["datum"])
    df = df.dropna(subset=["t_max", "t_min"]).drop_duplicates(subset="datum")
    df["godina"] = df["datum"].dt.year
    return df.sort_values("datum").reset_index(drop=True)


def samo_ljeto(sati):
    return sati[sati["mjesec"].isin([5, 6, 7, 8, 9])]


def tropski_po_godini(dani):
    dani = dani.copy()
    dani["tropski_dan"] = dani["t_max"] >= 30
    dani["tropska_noc"] = dani["t_min"] >= 20
    tabela = dani.groupby("godina")[["tropski_dan", "tropska_noc"]].sum().reset_index()
    return tabela.rename(columns={"tropski_dan": "Tropski dani", "tropska_noc": "Tropske noći"})


def pivot_sat_mjesec(sati):
    ljeto = sati[sati["mjesec"].isin([6, 7, 8])]
    pivot = ljeto.pivot_table(values="osjecaj", index="mjesec", columns="sat", aggfunc="mean").round(1)
    pivot.index = [MJESECI[m] for m in pivot.index]
    return pivot


def najtopliji_dani(dani, n=10):
    return dani.nlargest(n, "t_max")[["datum", "t_max", "t_min"]]


def dan_po_satima(sati, datum):
    return sati[sati["vrijeme"].dt.date == pd.Timestamp(datum).date()]


def udaljenost_km(lat1, lon1, lat2, lon2):
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


def najblize(lokacije, lat, lon, n=5):
    if lokacije.empty:
        return lokacije
    df = lokacije.copy()
    df["udaljenost_m"] = df.apply(lambda r: udaljenost_km(lat, lon, r["lat"], r["lon"]) * 1000, axis=1).round()
    df["hod_min"] = (df["udaljenost_m"] / 80).round().clip(lower=1).astype(int)
    return df.nsmallest(n, "udaljenost_m")
