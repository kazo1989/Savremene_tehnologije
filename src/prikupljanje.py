import requests
import pandas as pd
from bs4 import BeautifulSoup

PODGORICA = {"latitude": 42.4411, "longitude": 19.2636}
VREMENSKA_ZONA = "Europe/Podgorica"

URL_PROGNOZA = "https://api.open-meteo.com/v1/forecast"
URL_ARHIVA = "https://archive-api.open-meteo.com/v1/archive"
URL_OVERPASS = ["https://overpass-api.de/api/interpreter",
                "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
URL_METEOALARM = "https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-montenegro"

BBOX = "42.38,19.18,42.50,19.33"


def preuzmi_prognozu():
    parametri = {
        **PODGORICA,
        "hourly": "temperature_2m,apparent_temperature,relative_humidity_2m,uv_index",
        "daily": "temperature_2m_max,temperature_2m_min,apparent_temperature_max,uv_index_max",
        "timezone": VREMENSKA_ZONA,
        "forecast_days": 7,
    }
    odgovor = requests.get(URL_PROGNOZA, params=parametri, timeout=20)
    odgovor.raise_for_status()
    podaci = odgovor.json()

    sati = pd.DataFrame(podaci["hourly"]).rename(columns={
        "time": "vrijeme",
        "temperature_2m": "temperatura",
        "apparent_temperature": "osjecaj",
        "relative_humidity_2m": "vlaznost",
        "uv_index": "uv",
    })
    dani = pd.DataFrame(podaci["daily"]).rename(columns={
        "time": "datum",
        "temperature_2m_max": "t_max",
        "temperature_2m_min": "t_min",
        "apparent_temperature_max": "osjecaj_max",
        "uv_index_max": "uv_max",
    })
    return sati, dani


def preuzmi_istoriju(od, do):
    parametri = {
        **PODGORICA,
        "start_date": od,
        "end_date": do,
        "daily": "temperature_2m_max,temperature_2m_min",
        "hourly": "temperature_2m,apparent_temperature",
        "timezone": VREMENSKA_ZONA,
    }
    odgovor = requests.get(URL_ARHIVA, params=parametri, timeout=120)
    odgovor.raise_for_status()
    podaci = odgovor.json()

    dani = pd.DataFrame(podaci["daily"]).rename(columns={
        "time": "datum", "temperature_2m_max": "t_max", "temperature_2m_min": "t_min"})
    sati = pd.DataFrame(podaci["hourly"]).rename(columns={
        "time": "vrijeme", "temperature_2m": "temperatura", "apparent_temperature": "osjecaj"})
    return dani, sati


def kategorija_iz_oznaka(oznake):
    if oznake.get("amenity") == "drinking_water":
        return "Česma"
    if oznake.get("amenity") == "fountain":
        return "Fontana"
    if oznake.get("leisure") == "bathing_place" or oznake.get("natural") == "beach":
        return "Kupalište"
    if oznake.get("amenity") == "library":
        return "Biblioteka"
    return "Park"


def preuzmi_lokacije():
    upit = f"""
    [out:json][timeout:60];
    (
      nwr["leisure"="park"]({BBOX});
      nwr["amenity"="drinking_water"]({BBOX});
      nwr["amenity"="fountain"]({BBOX});
      nwr["leisure"="bathing_place"]({BBOX});
      nwr["natural"="beach"]({BBOX});
      nwr["amenity"="library"]({BBOX});
    );
    out center tags;
    """
    elementi = None
    for url in URL_OVERPASS:
        try:
            odgovor = requests.post(url, data={"data": upit}, timeout=90)
            odgovor.raise_for_status()
            elementi = odgovor.json()["elements"]
            break
        except Exception as greska:
            print(f"    {url} ne odgovara ({type(greska).__name__}), probam sljedeći server")
    if elementi is None:
        raise ConnectionError("Nijedan Overpass server ne odgovara.")

    redovi = []
    for element in elementi:
        oznake = element.get("tags", {})
        lat = element.get("lat") or element.get("center", {}).get("lat")
        lon = element.get("lon") or element.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue
        kategorija = kategorija_iz_oznaka(oznake)
        naziv = oznake.get("name", "")
        if kategorija == "Park" and naziv == "":
            continue
        redovi.append({
            "osm_id": f"{element['type'][0]}{element['id']}",
            "naziv": naziv if naziv else kategorija,
            "kategorija": kategorija,
            "lat": lat,
            "lon": lon,
        })
    return pd.DataFrame(redovi).drop_duplicates(subset="osm_id")


def preuzmi_upozorenja():
    odgovor = requests.get(URL_METEOALARM, timeout=20)
    odgovor.raise_for_status()
    soup = BeautifulSoup(odgovor.content, "xml")

    upozorenja = []
    for unos in soup.find_all("entry"):
        def polje(ime):
            tag = unos.find(ime)
            return tag.get_text(strip=True) if tag else ""
        upozorenja.append({
            "naslov": polje("title"),
            "dogadjaj": polje("event"),
            "oblast": polje("areaDesc"),
            "ozbiljnost": polje("severity"),
            "pocetak": polje("onset"),
            "kraj": polje("expires"),
        })
    return pd.DataFrame(upozorenja)
