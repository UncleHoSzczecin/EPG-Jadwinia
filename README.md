# EPG-Jadwinia

Przycięty polski przewodnik telewizyjny (EPG) w formacie XMLTV — tylko
najbliższe **36 godzin**: pełna doba do przodu, zapas i programy, które
już trwają.

Pełny przewodnik ze strony [epg.ovh](https://epg.ovh/) (polecamy,
to ich praca i ich dane) obejmuje 5 dni i po rozpakowaniu waży ok.
75 MB. Dla odtwarzacza na telewizorze to za dużo, dlatego ten
automat co 6 godzin pobiera świeży plik z epg.ovh, zostawia z niego
okno 36 godzin i wystawia wynik jako mały plik do pobrania
(ok. 2,6 MB w formacie .gz).

## Plik do pobrania

Stały adres (zawsze najnowsza wersja):

https://github.com/UncleHoSzczecin/EPG-Jadwinia/releases/download/epg/epg-24h.xml.gz

## Jak to działa

- `trim_epg.py` — przycinacz w Pythonie (tylko biblioteka standardowa).
  Czyta plik źródłowy strumieniem, więc nie zjada pamięci: zostawia
  wszystkie kanały oraz programy, które kończą się po „teraz”
  i zaczynają przed „teraz + 36 h”.
- `.github/workflows/epg.yml` — automat GitHub Actions: co 6 godzin
  uruchamia przycinacz i podmienia plik w wydaniu „epg”
  (`gh release upload --clobber`), więc adres pobierania się nie zmienia,
  a historia repozytorium nie puchnie od kolejnych wersji pliku.

Przewodnik wykorzystuje m.in. wtyczka Hedwig Telewizja z rodziny
[HedwigTV](https://github.com/UncleHoSzczecin/HedwigTV).

Autorzy: Jadwinia i uncleho.

---

## In English

A trimmed Polish TV guide (XMLTV) with only the next **36 hours**.
The full guide from [epg.ovh](https://epg.ovh/) spans 5 days and weighs
about 75 MB unpacked — too much for a TV box. Every 6 hours GitHub
Actions downloads the fresh source file, keeps a 36-hour window
(all channels, programmes that have not ended yet and start within
the window) and republishes the result at a stable URL:

https://github.com/UncleHoSzczecin/EPG-Jadwinia/releases/download/epg/epg-24h.xml.gz

Source data: epg.ovh. Trimmer: `trim_epg.py` (Python, standard library
only, streaming). By Jadwinia and uncleho.
