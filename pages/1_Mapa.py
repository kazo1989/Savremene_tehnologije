import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src import obrada, podaci
from src.izgled import postavi_stranicu

postavi_stranicu("Mapa")
st.title("Mapa osvježenja")
st.write("Klikni na mapu da označiš gdje si, a ispod ćeš dobiti pet najbližih mjesta za osvježenje.")

BOJE_KATEGORIJA = {
    "Park": "#23804F", "Česma": "#0A7381", "Fontana": "#3B6FD4",
    "Kupalište": "#0D9CB8", "Biblioteka": "#8A5CC2",
}

sve = pd.concat([podaci.lokacije(), podaci.odobreni_predlozi()], ignore_index=True)
if sve.empty:
    st.error("Lokacije trenutno nisu dostupne.")
    st.stop()

izabrane = st.multiselect("Šta tražiš?", list(BOJE_KATEGORIJA), default=list(BOJE_KATEGORIJA))
prikaz = sve[sve["kategorija"].isin(izabrane)]

st.session_state.setdefault("moja_lokacija", (42.4412, 19.2628))
klik = (st.session_state.get("mapa") or {}).get("last_clicked")
if klik and (klik["lat"], klik["lng"]) != st.session_state.get("obradjen_klik"):
    st.session_state["obradjen_klik"] = (klik["lat"], klik["lng"])
    st.session_state["moja_lokacija"] = (klik["lat"], klik["lng"])
moja_lat, moja_lon = st.session_state["moja_lokacija"]

mapa = folium.Map(location=[moja_lat, moja_lon], zoom_start=15, tiles="OpenStreetMap")
for _, r in prikaz.iterrows():
    folium.CircleMarker(
        location=[r["lat"], r["lon"]], radius=7, color="white", weight=1.5,
        fill=True, fill_color=BOJE_KATEGORIJA.get(r["kategorija"], "#555"), fill_opacity=0.95,
        tooltip=f"{r['naziv']} ({r['kategorija']})",
    ).add_to(mapa)
folium.CircleMarker([moja_lat, moja_lon], radius=11, color="#13211F", weight=3, fill=True,
                    fill_color="#C93A26", fill_opacity=1, tooltip="Ti si ovdje").add_to(mapa)

lijevo, desno = st.columns([1.6, 1])
with lijevo:
    st_folium(mapa, height=520, width="100%", returned_objects=["last_clicked"], key="mapa")
with desno:
    st.subheader("Najbliže tebi")
    najblize = obrada.najblize(prikaz, moja_lat, moja_lon, n=5)
    for _, r in najblize.iterrows():
        st.markdown(f"**{r['naziv']}**  \n{r['kategorija']} · {r['udaljenost_m']:.0f} m · oko {r['hod_min']} min hoda")
    st.caption(f"Tvoja tačka: {moja_lat:.4f}, {moja_lon:.4f}. Lokacija se ne čuva nigdje.")
    st.divider()
    st.markdown("**Broj lokacija po vrsti**")
    st.dataframe(sve["kategorija"].value_counts().rename("broj"), width="stretch")

st.caption("Lokacije: © OpenStreetMap saradnici. Ne nalazi se ovdje česma koju znaš? Predloži je na stranici Predloži mjesto.")
