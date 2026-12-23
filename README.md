# peterspins.nl

Statische website van PeterSpins, vinyl DJ & pubquiz uit Rotterdam.

## Een optreden toevoegen
1. Open `_build/agenda.json` en voeg een blok toe, bijvoorbeeld:
   `{ "date": "2027-02-14", "start": "22:00", "end": "01:00", "title": "Valentine's Night", "venue": "Bar Kruk", "tag": "Vinyl DJ", "public": true }`
   Gebruik `"public": false` voor een besloten feest.
2. Draai `python3 _build/build.py`. Dat maakt `index.html` en `sitemap.xml` opnieuw.
3. Zet de wijziging online (commit + push naar GitHub).

Voorbije optredens schuiven in de browser vanzelf naar "Laatst gedraaid" (maximaal 6, besloten feesten niet).

## Contactformulier
Maak een formulier aan op formspree.io en zet het ID in `_build/config.json`:
`{ "formspree_id": "abcdwxyz" }` en draai daarna het build-script.

## Structuur
- `index.html` wordt gegenereerd uit `_build/index.template.html`. Pas teksten aan in de template.
- `assets/` bevat css, js, fonts (lokaal, geen Google Fonts) en foto's.
- `vinyl-dj/`, `pub-pop-quiz/`, `over-peter/`, `agenda/` sturen oude adressen door naar de juiste plek.
- Geen cookies of trackers, dus geen cookiebanner nodig.
