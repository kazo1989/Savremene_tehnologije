from datetime import date, datetime, timedelta

from src import baza, obrada, prikupljanje

print("1/3 Arhiva vremena za Podgoricu...")
kraj = (date.today() - timedelta(days=6)).isoformat()
dani, sati = prikupljanje.preuzmi_istoriju("2015-01-01", kraj)
print(f"    preuzeto: {len(dani)} dana i {len(sati)} sati")
sati = obrada.samo_ljeto(obrada.ocisti_sate(sati))
baza.sacuvaj_tabelu(dani, "arhiva_dani")
baza.sacuvaj_tabelu(sati[["vrijeme", "temperatura", "osjecaj"]].astype({"vrijeme": str}), "arhiva_sati")
print(f"    sačuvano: {len(dani)} dana, {len(sati)} ljetnjih sati (maj - septembar)")

print("2/3 Lokacije iz OpenStreetMap-a...")
lokacije = prikupljanje.preuzmi_lokacije()
baza.sacuvaj_tabelu(lokacije, "lokacije")
lokacije.to_csv(baza.CSV_LOKACIJE, index=False, encoding="utf-8")
print(f"    sačuvano: {len(lokacije)} lokacija")
print(lokacije["kategorija"].value_counts().to_string())

print("3/3 Prognoza...")
p_sati, p_dani = prikupljanje.preuzmi_prognozu()
p_sati["preuzeto"] = datetime.now().strftime("%d.%m.%Y. %H:%M")
baza.sacuvaj_tabelu(p_sati, "prognoza_sati")
baza.sacuvaj_tabelu(p_dani, "prognoza_dani")
print(f"    sačuvano: {len(p_sati)} sati prognoze")

baza.napravi_tabele()
print("Gotovo. Baza:", baza.PUTANJA)
