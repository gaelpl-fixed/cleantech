# AML CleanTech by GAEL — ALFA 3.3.0

## ALFA 3.3.0 – przypomnienia, koszty i rejestr awarii
- Dodano przypomnienia serwisowe przez WorkManager: kontrola terminów codziennie oraz sprawdzenie po pierwszym uruchomieniu. Powiadomienia obejmują terminy przeglądów przypadające w ciągu 14 dni i terminy zaległe.
- Dodano kanał powiadomień Android i uprawnienie POST_NOTIFICATIONS (Android 13+); odmowa uprawnienia nie blokuje działania aplikacji.
- Koszty wpisów serwisowych mają osobny kod waluty ISO 4217. Zestawienia sumują kwoty osobno dla każdej waluty; nie przeliczają walut między sobą. Stare wpisy zachowują pusty kod waluty.
- Dodano rejestr awarii: data, priorytet, opis, status (Nowa / W trakcie / Usunięta), rozwiązanie, wykorzystane części i osoba odpowiedzialna.
- Kopia JSON schema 5 przenosi również rejestr awarii i waluty kosztów; import nadal obsługuje schematy 1–4.
- Room schema 12, migracja 11→12 zachowuje historię i dodaje walutę oraz tabelę awarii.
- `versionCode = 34`, `versionName = 3.3.0-alpha`.

# CHANGELOG – AML CleanTech by GAEL

## ALFA 3.2.0 – 2026-12-04 (poprzednia wersja)
- Dodano status eksploatacyjny maszyny: sprawna, wymaga przeglądu lub wyłączona z eksploatacji.
- Dodano harmonogram przeglądów według daty i interwału motogodzin, z ręcznie aktualizowanym licznikiem.
- Dodano lokalne alerty w karcie serwisowej dla zbliżających się terminów, osiągniętych interwałów i statusów innych niż „Sprawna”. Nie są to powiadomienia systemowe w tle.
- Dodano pole rejestru usterek i uwag eksploatacyjnych dla każdej maszyny.
- Dane harmonogramu i statusu są zapisywane lokalnie oraz uwzględniane w kopii JSON schema 4.
- Room schema 11; migracja 10→11 tworzy tabelę machine_service_state i indeks statusu.
- versionCode 33, versionName 3.2.0-alpha.


## ALFA 3.0.0 – 2026-12-04
- Dodano lokalne rozpoznawanie kodów QR i kodów kreskowych na zdjęciu z aparatu lub galerii przez ML Kit Barcode Scanning.
- Odczytane wartości są pokazywane wraz z typem kodu; użytkownik może przekazać wartość do wyszukiwarki katalogu jednym dotknięciem.
- Rozpoznany kod nie przypisuje automatycznie maszyny ani części i nie potwierdza kompatybilności.
- Skanowanie kodów działa niezależnie od kadrowania OCR i wykorzystuje oryginalne zdjęcie.
- Zachowano Room schema 9; bez migracji bazy danych. versionCode 31, versionName 3.0.0-alpha.

## ALFA 2.9.0 – 2026-12-04
- Dodano osobny eksport i import schematów technicznych w archiwum ZIP.
- Kopia obejmuje źródłowe pliki PDF/obrazów, metadane schematów i oznaczenia pozycji części.
- Import scala dane, pomija istniejące identyfikatory oraz rekordy bez lokalnych powiązań.
- Dodano kontrolę ścieżek archiwum. Zachowano Room schema 9.

## ALFA 3.1.0 – 2026-12-04
- Dodano kartę serwisową i lokalną historię przeglądów, napraw oraz wymian części.
- Dodano zapis motogodzin/przebiegu, kosztu, wykonawcy i terminu kolejnego przeglądu.
- Dodano raport PDF do udostępniania.
- Kopia JSON obejmuje wpisy serwisowe i importuje je bez nadpisywania istniejących rekordów.
- Room schema 10; migracja 9→10 tworzy tabelę service_records i indeksy, zachowując istniejące dane.
- versionCode 32, versionName 3.1.0-alpha.
