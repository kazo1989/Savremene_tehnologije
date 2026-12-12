import plotly.express as px
import streamlit as st

from src import obrada, podaci
from src.izgled import postavi_stranicu

postavi_stranicu("Statistika")
st.title("Statistika ljeta u Podgorici")

dani, sati = podaci.arhiva()
if dani.empty:
    st.error("Arhiva nije učitana. Pokreni skriptu prikupi_podatke.py.")
    st.stop()

od, do = dani["datum"].min(), dani["datum"].max()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Period", f"{od:%Y}–{do:%Y}")
k2.metric("Dana u arhivi", f"{len(dani):,}".replace(",", "."))
k3.metric("Ljetnjih satnih mjerenja", f"{len(sati):,}".replace(",", "."))
k4.metric("Najviša temperatura", f"{dani['t_max'].max():.1f}°C".replace(".", ","),
          help=f"{dani.loc[dani['t_max'].idxmax(), 'datum']:%d.%m.%Y.}")

st.subheader("Tropski dani i tropske noći po godini")
st.caption("Tropski dan: maksimum 30°C ili više. Tropska noć: minimum 20°C ili više (definicije Zavoda za hidrometeorologiju).")
tropski = obrada.tropski_po_godini(dani)
tropski_graf = tropski[tropski["godina"] < do.year] if do.month < 9 else tropski
fig = px.bar(tropski_graf, x="godina", y=["Tropski dani", "Tropske noći"], barmode="group",
             color_discrete_map={"Tropski dani": "#C93A26", "Tropske noći": "#0A7381"},
             labels={"value": "broj dana", "godina": "", "variable": ""})
fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.1))
fig.update_xaxes(dtick=1)
st.plotly_chart(fig, width="stretch")

st.subheader("Najopasniji sati u danu")
st.caption("Pivot tabela: prosječan osjećaj temperature za svaki sat, u junu, julu i avgustu, za sve godine zajedno.")
pivot = obrada.pivot_sat_mjesec(sati)
fig2 = px.imshow(pivot, color_continuous_scale="YlOrRd", aspect="auto", text_auto=".0f",
                 labels=dict(x="sat u danu", y="", color="°C"))
fig2.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig2, width="stretch")
mjesec, sat = pivot.stack().idxmax()
vrijednost = f"{pivot.loc[mjesec, sat]:.1f}".replace(".", ",")
st.write(f"U prosjeku je najopasnije u **{mjesec}u oko {sat}h**, sa osjećajem temperature od **{vrijednost}°C**.")

st.subheader("Deset najtoplijih dana od 2015.")
top = obrada.najtopliji_dani(dani).rename(columns={"datum": "Datum", "t_max": "Maksimum °C", "t_min": "Minimum °C"})
top["Datum"] = top["Datum"].dt.strftime("%d.%m.%Y.")
st.dataframe(top, hide_index=True, width="stretch")

st.subheader("Preuzmi podatke")
c1, c2 = st.columns(2)
c1.download_button("Dnevni podaci (CSV)", dani.to_csv(index=False).encode("utf-8"),
                   "podgorica_dnevno.csv", "text/csv")
c2.download_button("Tropski dani po godini (CSV)", tropski.to_csv(index=False).encode("utf-8"),
                   "podgorica_tropski_dani.csv", "text/csv")
