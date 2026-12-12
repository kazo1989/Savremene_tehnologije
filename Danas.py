from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import obrada, podaci, pravila
from src.izgled import oznaka, postavi_stranicu, semafor

osjetljiv = postavi_stranicu("Danas")
sada = datetime.now(ZoneInfo("Europe/Podgorica"))

st.title("Hladna mapa Podgorice")
st.write("Koliko je vrućina opasna, u kojim satima i gdje se možeš rashladiti.")

rezim = st.radio(
    "Prikaz",
    ["Danas (uživo)", "Najtopliji dan prošlog ljeta (demo)"],
    horizontal=True,
    help="Demo prikazuje najtopliji dan iz arhive kao da je danas, da se vide svi nivoi upozorenja i van ljeta.",
)

if rezim.startswith("Danas"):
    sati, dani, izvor, preuzeto = podaci.prognoza()
    if sati.empty:
        st.error("Prognoza trenutno nije dostupna, a u bazi nema sačuvane prognoze.")
        st.stop()
    if izvor == "sačuvano":
        st.warning(f"Izvor prognoze trenutno ne odgovara. Prikazana je posljednja sačuvana prognoza ({preuzeto}).")
    danas = pd.Timestamp(sada.date())
    if obrada.dan_po_satima(sati, danas).empty:
        danas = sati["vrijeme"].max().normalize()
        st.warning(f"Nema prognoze za današnji dan. Prikazan je {danas:%d.%m.%Y.} iz posljednje sačuvane prognoze.")
    sati_prikaz = sati[(sati["vrijeme"] >= danas) & (sati["vrijeme"] < danas + timedelta(days=2))]
    sati_danas = obrada.dan_po_satima(sati, danas)
    trenutni = sati_danas[sati_danas["sat"] == sada.hour]
    trenutni = trenutni.iloc[0] if not trenutni.empty else sati_danas.iloc[0]
    natpis = f"Podgorica, {sada:%d.%m.%Y.} u {sada.hour:02d}h"
    t_max_niz = dani["t_max"].tolist()
    podnaslov = f"Prognoza: Open-Meteo, preuzeto {preuzeto}" if preuzeto else "Prognoza: Open-Meteo"
else:
    arhiva_dani, arhiva_sati = podaci.arhiva()
    posljednje_ljeto = arhiva_sati[arhiva_sati["godina"] == arhiva_sati["godina"].max()]
    najtopliji_sat = posljednje_ljeto.loc[posljednje_ljeto["osjecaj"].idxmax()]
    datum = najtopliji_sat["vrijeme"].normalize()
    sati_danas = obrada.dan_po_satima(arhiva_sati, datum)
    sati_prikaz = sati_danas
    trenutni = sati_danas.loc[sati_danas["osjecaj"].idxmax()]
    natpis = f"Arhiva, {datum:%d.%m.%Y.} u {trenutni['sat']:02d}h"
    t_max_niz = arhiva_dani[(arhiva_dani["datum"] > datum - timedelta(days=3)) & (arhiva_dani["datum"] <= datum)]["t_max"].tolist()
    podnaslov = "Arhiva: Open-Meteo Historical API"

uv_sada = trenutni["uv"] if "uv" in trenutni.index else None
nivo = pravila.nivo_opasnosti(trenutni["osjecaj"], uv_sada, osjetljiv)

if rezim.startswith("Danas"):
    upozorenja = podaci.upozorenja_podgorica()
    for _, u in upozorenja.iterrows():
        tekst = f"**Zvanično upozorenje ({u['boja']}):** {u['dogadjaj_cg']}, važi do {u['kraj']:%d.%m. u %H:%M}h. Izvor: Meteoalarm, centralni region."
        if "temperature" in u["dogadjaj"].lower() and "low" not in u["dogadjaj"].lower():
            st.error(tekst)
        else:
            st.info(tekst)
if pravila.toplotni_talas(t_max_niz):
    st.error("**Toplotni talas:** tri ili više dana zaredom sa maksimumom preko 35°C.")

lijevo, desno = st.columns([1.1, 1])
with lijevo:
    tekst = f"Temperatura {trenutni['temperatura']:.0f}°C, osjećaj {trenutni['osjecaj']:.1f}°C".replace(".", ",")
    if uv_sada is not None and not pd.isna(uv_sada):
        tekst += f", UV {uv_sada:.0f}"
    semafor(nivo, natpis, tekst)
    if osjetljiv:
        st.caption("Uključen je režim za osjetljive grupe: pragovi su 30°C i 36°C.")
    else:
        st.caption(f"Pragovi: žuto od {pravila.PRAG_ZUTO}°C, crveno od {pravila.PRAG_CRVENO}°C osjećaja temperature, žuto i kod UV ≥ {pravila.PRAG_UV}.")
with desno:
    st.subheader("Savjeti")
    for savjet in pravila.SAVJETI[nivo]:
        st.markdown(f"- {savjet}")
    termin = pravila.najbolji_termin(sati_danas, osjetljiv)
    if termin:
        st.success(f"Najbolji termin za izlazak: **{termin[0]:02d}–{termin[1] + 1:02d}h**")
    else:
        st.warning("Danas nema zelenog termina između 6 i 22h.")

st.subheader("Osjećaj temperature po satima")
pomak = 2 if osjetljiv else 0
zuto, crveno = pravila.PRAG_ZUTO - pomak, pravila.PRAG_CRVENO - pomak
gornja = max(45, sati_prikaz["osjecaj"].max() + 2)
donja = min(sati_prikaz["osjecaj"].min() - 2, zuto - 4)
fig = go.Figure()
fig.add_hrect(y0=donja, y1=zuto, fillcolor=pravila.BOJE["ZELENO"], opacity=0.12, line_width=0)
fig.add_hrect(y0=zuto, y1=crveno, fillcolor=pravila.BOJE["ŽUTO"], opacity=0.15, line_width=0)
fig.add_hrect(y0=crveno, y1=gornja, fillcolor=pravila.BOJE["CRVENO"], opacity=0.12, line_width=0)
fig.add_trace(go.Scatter(x=sati_prikaz["vrijeme"], y=sati_prikaz["osjecaj"], name="Osjećaj temperature",
                         mode="lines", line=dict(color="#13211F", width=3)))
fig.add_trace(go.Scatter(x=sati_prikaz["vrijeme"], y=sati_prikaz["temperatura"], name="Temperatura vazduha",
                         mode="lines", line=dict(color="#0A7381", width=2, dash="dot")))
fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="°C",
                  yaxis_range=[donja, gornja], legend=dict(orientation="h", y=-0.2), hovermode="x unified")
st.plotly_chart(fig, width="stretch")
st.caption("Zelena zona: normalno. Žuta: oprez. Crvena: opasno. " + podnaslov)

if rezim.startswith("Danas"):
    st.subheader("Prognoza za narednih 7 dana")
    redovi = []
    for _, d in dani.iterrows():
        sati_dana = obrada.dan_po_satima(sati, d["datum"])
        crvenih = sum(pravila.nivo_opasnosti(r["osjecaj"], r["uv"], osjetljiv) == "CRVENO" for _, r in sati_dana.iterrows())
        nivo_dana = pravila.nivo_opasnosti(d["osjecaj_max"], d["uv_max"], osjetljiv)
        redovi.append(f"| {d['datum']:%d.%m.} | {d['t_min']:.0f}° / {d['t_max']:.0f}° | {d['osjecaj_max']:.0f}° "
                      f"| {d['uv_max']:.0f} | {crvenih} | {oznaka(nivo_dana)} |")
    st.markdown("| Dan | Min / max | Osjećaj max | UV max | Crvenih sati | Nivo dana |\n|---|---|---|---|---|---|\n"
                + "\n".join(redovi), unsafe_allow_html=True)

st.divider()
st.page_link("pages/1_Mapa.py", label="Pronađi najbliži hlad i vodu na mapi →")
