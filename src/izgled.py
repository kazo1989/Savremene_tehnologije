import streamlit as st

from src.pravila import BOJE

STIL = """
<style>
.semafor {border-radius: 16px; padding: 18px 22px; color: #fff; margin-bottom: 8px;}
.semafor .mali {font-size: 0.85rem; letter-spacing: .08em; text-transform: uppercase; opacity: .9;}
.semafor .veliki {font-size: 3rem; font-weight: 800; line-height: 1.1;}
.semafor .opis {font-size: 1.05rem;}
.oznaka {display:inline-block; padding:2px 10px; border-radius:999px; color:#fff; font-weight:600; font-size:.85rem;}
</style>
"""


def sacuvaj_osjetljiv():
    st.session_state["osjetljiv"] = st.session_state["osjetljiv_polje"]


def postavi_stranicu(naslov):
    st.set_page_config(page_title=f"{naslov} · Hladna mapa Podgorice", page_icon="🌡️", layout="wide")
    st.markdown(STIL, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("### Hladna mapa Podgorice")
        st.caption("Upozorenja na vrućinu i mjesta za osvježenje")
        st.session_state.setdefault("osjetljiv", False)
        st.session_state["osjetljiv_polje"] = st.session_state["osjetljiv"]
        st.checkbox(
            "Ja sam u osjetljivoj grupi",
            key="osjetljiv_polje",
            on_change=sacuvaj_osjetljiv,
            help="Stariji od 65, mala djeca, trudnice, hronični bolesnici. Pragovi upozorenja su niži za 2°C.",
        )
        st.divider()
        st.caption("Podaci: Open-Meteo, OpenStreetMap, Meteoalarm. "
                   "Savjeti su informativni i ne zamjenjuju preporuke ljekara.")
    return st.session_state["osjetljiv"]


def semafor(nivo, gornji_tekst, donji_tekst):
    st.markdown(
        f"""<div class="semafor" style="background:{BOJE[nivo]}">
        <div class="mali">{gornji_tekst}</div>
        <div class="veliki">{nivo}</div>
        <div class="opis">{donji_tekst}</div></div>""",
        unsafe_allow_html=True,
    )


def oznaka(nivo):
    return f'<span class="oznaka" style="background:{BOJE[nivo]}">{nivo}</span>'
