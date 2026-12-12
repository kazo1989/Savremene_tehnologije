from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

from src import baza, obrada, prikupljanje


@st.cache_data(ttl=3600, show_spinner="Preuzimam prognozu...")
def prognoza():
    try:
        sati, dani = prikupljanje.preuzmi_prognozu()
        sati["preuzeto"] = datetime.now().strftime("%d.%m.%Y. %H:%M")
        baza.sacuvaj_tabelu(sati, "prognoza_sati")
        baza.sacuvaj_tabelu(dani, "prognoza_dani")
        izvor = "uživo"
    except Exception:
        sati = baza.ucitaj("SELECT * FROM prognoza_sati")
        dani = baza.ucitaj("SELECT * FROM prognoza_dani")
        izvor = "sačuvano"
    if sati.empty:
        return sati, dani, "nema podataka", ""
    preuzeto = sati["preuzeto"].iloc[0] if "preuzeto" in sati.columns else ""
    sati = obrada.ocisti_sate(sati)
    dani["datum"] = pd.to_datetime(dani["datum"])
    return sati, dani, izvor, preuzeto


@st.cache_data(ttl=86400, show_spinner="Učitavam arhivu...")
def arhiva():
    dani = baza.ucitaj("SELECT * FROM arhiva_dani")
    if not dani.empty:
        posljednji = pd.to_datetime(dani["datum"]).max().date()
        kraj = date.today() - timedelta(days=6)
        if posljednji < kraj:
            try:
                novi_dani, novi_sati = prikupljanje.preuzmi_istoriju(
                    (posljednji + timedelta(days=1)).isoformat(), kraj.isoformat())
                baza.dodaj_redove(novi_dani, "arhiva_dani")
                novi_sati = obrada.samo_ljeto(obrada.ocisti_sate(novi_sati))
                baza.dodaj_redove(novi_sati[["vrijeme", "temperatura", "osjecaj"]].astype({"vrijeme": str}), "arhiva_sati")
            except Exception:
                pass
    dani = obrada.ocisti_dane(baza.ucitaj("SELECT * FROM arhiva_dani"))
    sati = obrada.ocisti_sate(baza.ucitaj("SELECT * FROM arhiva_sati"))
    return dani, sati


@st.cache_data(ttl=3600)
def lokacije():
    osm = baza.ucitaj("SELECT naziv, kategorija, lat, lon FROM lokacije")
    if osm.empty and baza.CSV_LOKACIJE.exists():
        osm = pd.read_csv(baza.CSV_LOKACIJE)[["naziv", "kategorija", "lat", "lon"]]
    osm["izvor"] = "OpenStreetMap"
    return osm


def odobreni_predlozi():
    df = baza.ucitaj("SELECT naziv, kategorija, lat, lon FROM predlozi WHERE status = 'odobren'")
    df["izvor"] = "predlog korisnika"
    return df


DOGADJAJI = {"high temperature": "visoka temperatura", "low temperature": "niska temperatura", "wind": "jak vjetar",
             "rain": "obilne padavine", "thunderstorm": "grmljavina", "snow/ice": "snijeg i led", "snow-ice": "snijeg i led",
             "fog": "magla", "forest fire": "opasnost od šumskih požara", "flooding": "poplave", "coastal event": "nevrijeme na obali"}
BOJE_UPOZORENJA = {"yellow": "žuto", "orange": "narandžasto", "red": "crveno"}


@st.cache_data(ttl=3600, show_spinner=False)
def upozorenja_podgorica():
    try:
        df = prikupljanje.preuzmi_upozorenja()
    except Exception:
        return pd.DataFrame()
    if df.empty:
        return df
    df = df[df["oblast"] == "Central"].copy()
    df["dogadjaj_cg"] = df["dogadjaj"].str.lower().map(DOGADJAJI).fillna(df["dogadjaj"])
    df["boja"] = df["naslov"].str.split().str[0].str.lower().map(BOJE_UPOZORENJA).fillna("")
    df["kraj"] = pd.to_datetime(df["kraj"], utc=True).dt.tz_convert("Europe/Podgorica")
    df = df[df["kraj"] > pd.Timestamp.now(tz="Europe/Podgorica")]
    return df.drop_duplicates(subset=["dogadjaj", "kraj"])
