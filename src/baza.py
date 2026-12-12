import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

PUTANJA = Path(__file__).resolve().parent.parent / "data" / "hladna_mapa.db"
CSV_LOKACIJE = PUTANJA.parent / "lokacije.csv"


def konekcija():
    PUTANJA.parent.mkdir(exist_ok=True)
    return sqlite3.connect(PUTANJA)


def napravi_tabele():
    with konekcija() as baza:
        baza.execute("""
            CREATE TABLE IF NOT EXISTS predlozi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                naziv TEXT NOT NULL,
                kategorija TEXT NOT NULL,
                opis TEXT,
                ocjena_hlada INTEGER,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                vrijeme_unosa TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'na čekanju'
            )""")


def sacuvaj_tabelu(df, ime):
    with konekcija() as baza:
        df.to_sql(ime, baza, if_exists="replace", index=False)


def dodaj_redove(df, ime):
    with konekcija() as baza:
        df.to_sql(ime, baza, if_exists="append", index=False)


def ucitaj(upit, parametri=()):
    try:
        with konekcija() as baza:
            return pd.read_sql_query(upit, baza, params=parametri)
    except Exception:
        return pd.DataFrame()


def sacuvaj_predlog(naziv, kategorija, opis, ocjena, lat, lon):
    napravi_tabele()
    with konekcija() as baza:
        baza.execute(
            "INSERT INTO predlozi (naziv, kategorija, opis, ocjena_hlada, lat, lon, vrijeme_unosa) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (naziv, kategorija, opis, ocjena, lat, lon, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def promijeni_status(predlog_id, status):
    with konekcija() as baza:
        baza.execute("UPDATE predlozi SET status = ? WHERE id = ?", (status, predlog_id))
