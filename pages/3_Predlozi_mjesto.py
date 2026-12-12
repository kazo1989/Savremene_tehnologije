import folium
import streamlit as st
from streamlit_folium import st_folium

from src import baza
from src.izgled import postavi_stranicu

postavi_stranicu("Predloži mjesto")
st.title("Predloži mjesto za osvježenje")
st.write("Znaš česmu, hladovinu ili kupalište koje nije na mapi? Označi ga i pošalji. "
         "Predlog se pojavljuje na mapi kad ga administrator odobri.")
baza.napravi_tabele()

st.session_state.setdefault("tacka_predloga", None)
klik = (st.session_state.get("mapa_predlog") or {}).get("last_clicked")
if klik and (klik["lat"], klik["lng"]) != st.session_state.get("obradjen_klik_predlog"):
    st.session_state["obradjen_klik_predlog"] = (klik["lat"], klik["lng"])
    st.session_state["tacka_predloga"] = (klik["lat"], klik["lng"])
centar = st.session_state["tacka_predloga"] or (42.4412, 19.2600)
mapa = folium.Map(location=list(centar), zoom_start=15 if st.session_state["tacka_predloga"] else 14)
if st.session_state["tacka_predloga"]:
    folium.CircleMarker(st.session_state["tacka_predloga"], radius=10, color="#13211F", weight=3, fill=True,
                        fill_color="#0A7381", fill_opacity=1, tooltip="Tvoj predlog").add_to(mapa)
st_folium(mapa, height=360, width="100%", returned_objects=["last_clicked"], key="mapa_predlog")

with st.form("predlog", clear_on_submit=True):
    naziv = st.text_input("Naziv mjesta", max_chars=60, placeholder="npr. Česma kod Starog mosta")
    kategorija = st.selectbox("Vrsta", ["Česma", "Park", "Fontana", "Kupalište", "Biblioteka"])
    opis = st.text_area("Kratak opis (nije obavezno)", max_chars=200)
    ocjena = st.slider("Koliko hlada ima (1 = nimalo, 5 = mnogo)", 1, 5, 3)
    poslato = st.form_submit_button("Pošalji predlog", type="primary")

if poslato:
    tacka = st.session_state["tacka_predloga"]
    if not naziv.strip():
        st.error("Upiši naziv mjesta.")
    elif tacka is None:
        st.error("Klikni na mapu da označiš gdje se mjesto nalazi.")
    elif not (42.38 <= tacka[0] <= 42.50 and 19.18 <= tacka[1] <= 19.33):
        st.error("Tačka je van Podgorice. Izaberi mjesto u gradu.")
    else:
        baza.sacuvaj_predlog(naziv.strip(), kategorija, opis.strip(), ocjena, tacka[0], tacka[1])
        st.session_state["tacka_predloga"] = None
        st.success("Hvala! Predlog je sačuvan i čeka odobrenje.")

st.divider()
with st.expander("Administracija", expanded=bool(st.session_state.get("admin_lozinka"))):
    lozinka = st.text_input("Lozinka", type="password", key="admin_lozinka")
    try:
        tacna = st.secrets["ADMIN_LOZINKA"]
    except Exception:
        tacna = "hladna2026"
    if lozinka and lozinka != tacna:
        st.error("Pogrešna lozinka.")
    elif lozinka == tacna:
        na_cekanju = baza.ucitaj("SELECT * FROM predlozi WHERE status = 'na čekanju' ORDER BY id DESC")
        if na_cekanju.empty:
            st.info("Nema predloga na čekanju.")
        for _, p in na_cekanju.iterrows():
            st.markdown(f"**{p['naziv']}** ({p['kategorija']}), hlad {p['ocjena_hlada']}/5, "
                        f"{p['lat']:.4f}, {p['lon']:.4f}, poslato {p['vrijeme_unosa']}  \n{p['opis'] or ''}")
            a, b, _ = st.columns([1, 1, 4])
            if a.button("Odobri", key=f"da{p['id']}"):
                baza.promijeni_status(int(p["id"]), "odobren")
                st.rerun()
            if b.button("Odbij", key=f"ne{p['id']}"):
                baza.promijeni_status(int(p["id"]), "odbijen")
                st.rerun()
        svi = baza.ucitaj("SELECT status, COUNT(*) AS broj FROM predlozi GROUP BY status")
        if not svi.empty:
            st.dataframe(svi, hide_index=True)
