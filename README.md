# Hladna mapa Podgorice

Web aplikacija koja građanima Podgorice tokom ljeta pokazuje koliko je vrućina opasna, u kojim satima je bolje ne izlaziti i gdje se u blizini mogu rashladiti (parkovi, česme, fontane, kupališta).

Projekat iz predmeta **Savremene tehnologije**, oblast **Zelena agenda** (prilagođavanje klimatskim promjenama, pametni grad).
Autori: Petar Kažić (24/026), Filip Krunić (24/085). UDG, Fakultet za informacione sisteme i tehnologije, 2026.

**Demo:** https://hladna-mapa-podgorice.streamlit.app  
**Kod:** https://github.com/kazo1989/Savremene_tehnologije

## Šta aplikacija radi

| Stranica | Šta prikazuje |
|---|---|
| Danas | semafor (zeleno / žuto / crveno), savjeti, najbolji termin za izlazak, grafik po satima, prognoza za 7 dana, zvanična upozorenja |
| Mapa | parkovi, česme, fontane, kupališta i biblioteke iz OpenStreetMap-a; klik na mapu daje 5 najbližih mjesta |
| Statistika | tropski dani i noći po godini (2015–2026), pivot tabela sat × mjesec, 10 najtoplijih dana, preuzimanje CSV |
| Predloži mjesto | forma za predlog nove lokacije i administracija (odobravanje) |

## Pravila za nivo opasnosti

| Nivo | Uslov |
|---|---|
| ZELENO | osjećaj temperature ispod 32°C i UV ispod 8 |
| ŽUTO | osjećaj od 32 do 38°C, ili UV 8 i više |
| CRVENO | osjećaj 38°C i više |

Za osjetljive grupe pragovi su niži za 2°C. Toplotni talas: 3 ili više dana zaredom sa maksimumom od 35°C ili više.

## Izvori podataka (svi besplatni, bez API ključa)

| Izvor | Šta daje | Funkcija |
|---|---|---|
| Open-Meteo Forecast API | prognoza po satima za 7 dana | `preuzmi_prognozu()` |
| Open-Meteo Archive API | istorijski podaci od 2015. | `preuzmi_istoriju(od, do)` |
| OpenStreetMap (Overpass API) | mjesta za osvježenje | `preuzmi_lokacije()` |
| Meteoalarm (XML feed) | zvanična upozorenja za Crnu Goru | `preuzmi_upozorenja()` |

## Struktura projekta

```
Danas.py                  početna stranica
pages/1_Mapa.py           mapa osvježenja
pages/2_Statistika.py     statistika ljeta
pages/3_Predlozi_mjesto.py  predlozi i administracija
src/prikupljanje.py       pozivi API-ja (requests, BeautifulSoup)
src/obrada.py             čišćenje i obrada (pandas, pivot, Haversine)
src/pravila.py            pragovi, savjeti, toplotni talas
src/baza.py               SQLite baza
src/podaci.py             učitavanje podataka uz keš (Streamlit)
src/izgled.py             zajednički izgled stranica
prikupi_podatke.py        skripta koja puni bazu
data/hladna_mapa.db       SQLite baza sa podacima
data/lokacije.csv         lokacije (kopija tabele, za Excel)
```

## Pokretanje na svom računaru (Windows)

1. Instalirati Python 3.12 ili 3.13 sa python.org (označiti "Add Python to PATH").
2. Dvoklik na `pokreni.bat`. Prvi put instalira biblioteke, zatim otvara aplikaciju u browseru.

Ili ručno, u terminalu u folderu projekta:

```
pip install -r requirements.txt
streamlit run Danas.py
```

Osvježavanje baze (arhiva, lokacije, prognoza): `python prikupi_podatke.py`

Lozinka za administraciju (lokalno): `hladna2026`. Na Streamlit Cloud-u se postavlja kao `ADMIN_LOZINKA` u Settings → Secrets.

## Licence podataka

Vremenski podaci: Open-Meteo (CC BY 4.0). Lokacije: © OpenStreetMap saradnici (ODbL). Upozorenja: MeteoAlarm (CC BY 4.0).
