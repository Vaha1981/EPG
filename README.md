# EPG (FreeEPG BA, HR, RS)

Automatski EPG iz iskljucivo FreeEPG izvora, osvjezavanje svakih 12 sati putem GitHub Actions. Nema Open-EPG niti EPGSHARE01.

## Brzo postavljanje
1. Raspakuj ZIP i prenesi `build_epg.py` i `README.md` u korijen GitHub repozitorija `EPG`.
2. Kreiraj `.github/workflows/refresh.yml` na GitHubu i zalijepi sadrzaj istoimenog fajla iz paketa. GitHub web upload ne mora sacuvati skriveni folder.
3. Settings > Pages > Source: GitHub Actions.
4. Actions > Refresh FreeEPG > Run workflow.
5. EPG link: `https://vaha1981.github.io/EPG/moj_epg.xml`.

## Vazno o odabiru kanala
Bez `channels.json` projekt objavljuje SVE kanale iz tri drzave, ne samo tvojih 300. To je privremena funkcionalna verzija.

Za tacno tvojih 300 kanala dodaj `channels.json` u korijen repozitorija. Svaki unos:
`{"name":"Arena 1 HR","group":"Sport","region":"HR","freeepg_id":"ArenaSport1.hr"}`

`freeepg_id` treba odgovarati FreeEPG XMLTV ID-u; ne kopirati stari Open-EPG ili EPGSHARE01 ID bez provjere. Ne postavljaj IPTV M3U sa pristupnim podacima u javni repo.

Kada koristis `channels.json`, XMLTV ID-jevi su `custom.001`, `custom.002` itd. IPTV plejer mora povezati kanale s tim ID-jevima (ili ih rucno mapirati). `mapping_report.json` navodi nepovezane i dvosmislene kanale. Ne garantuje se da su svi rasporedi tacni bez testiranja.
