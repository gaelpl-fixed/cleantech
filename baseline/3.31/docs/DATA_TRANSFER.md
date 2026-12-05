# Import i eksport danych — ALFA 1.1

## JSON backup
Format: `AML-CleanTech-Catalog`, `schemaVersion: 3`. Plik zawiera tablice `machines`, `parts`, `compatibility` i `serviceRecords` oraz `createdAt` (Unix milliseconds). Parser nadal przyjmuje schematy 1 i 2; brak tablicy `serviceRecords` oznacza pustą historię.

## CSV maszyn
Wymagane nagłówki: `brand`, `model`.
Opcjonalne: `type`, `productGroup`, `note`, `variant`, `specsText`, `dataStatus`.

## CSV części
Wymagane nagłówki: `brand`, `number`.
Opcjonalne: `model`, `name`, `status`, `category`, `compatibility`, `assembly`, `recordType`.

CSV jest kodowany w UTF-8, z przecinkiem jako separatorem i polami ujętymi w cudzysłowy. Parser obsługuje podwójne cudzysłowy i znaki nowej linii wewnątrz pola.

## Zasady importu
- Import jest scalający, nie jest operacją pełnego odtworzenia bazy.
- Identyfikator maszyny: `brand.lowercase()|model.lowercase()`.
- Identyfikator części: `brand.lowercase()|number`.
- W razie konfliktu klucza głównego zachowywany jest istniejący rekord (`IGNORE`).
- Rekordy z brakującym producentem/modelem lub producentem/numerem części są pomijane.
- Importowane dane nie stają się automatycznie potwierdzonymi danymi OEM.

Przed importem większej partii danych należy zapisać kopię JSON.


## Pola ALFA 0.8
Eksport maszyn zawiera dodatkowo `serialNumberFrom` i `serialNumberTo`. Eksport części zawiera `variant`, `serialNumberFrom`, `serialNumberTo` oraz `verificationSource`. Import plików utworzonych w ALFA 0.7 nadal jest obsługiwany: brakujące pola zostaną ustawione na pusty tekst. Import pozostaje scalający i nie nadpisuje rekordów o istniejących kluczach.


## Relacje kompatybilności (ALFA 0.9)
Kopia JSON zawiera relacje łączące `machineId` z `partId`, a także wariant, zakres numerów seryjnych, zespół, status weryfikacji, źródło i uwagi. Import relacji używa trybu IGNORE i nie nadpisuje już istniejących powiązań. CSV maszyn/części nie zawiera tabeli relacji; do przeniesienia całego katalogu należy użyć JSON.


## Zdjęcia referencyjne i historia skanów (ALFA 1.1)
Zdjęcia zapisane w prywatnym katalogu aplikacji nie są częścią eksportu JSON ani CSV. Kopia katalogu obejmuje maszyny, części i relacje kompatybilności, ale nie zawiera fotografii, ścieżek lokalnych ani historii identyfikacji. Aby przenieść bazę zdjęć referencyjnych, należy ponownie dodać fotografie na urządzeniu docelowym.

Przy imporcie JSON relacje są zapisywane tylko wtedy, gdy wskazane rekordy maszyny i części istnieją po scaleniu danych. Relacje osierocone są pomijane.


## Historia serwisowa (ALFA 3.1)
Kopia JSON zawiera również wpisy `serviceRecords`: `recordId`, `machineId`, `performedAt`, `category`, `title`, `description`, `partsNumbers`, `meterHours`, `cost`, `technician` i `nextServiceDate`. Import dodaje wyłącznie wpisy, których maszyna istnieje po scaleniu katalogu; istniejące `recordId` są pomijane (`IGNORE`). Kwoty i przebieg pozostają tekstem, aby nie narzucać waluty ani jednostki.

Schematy PDF/obrazy i ich znaczniki pozostają w oddzielnym archiwum ZIP.


## Schema 4 – harmonogram serwisowy
Kopia JSON obejmuje tablicę `machineServiceStates` z aktualnym statusem maszyny, terminem przeglądu, interwałem motogodzin, stanem licznika i uwagami o usterkach. Import dopisuje tylko rekordy dla maszyn istniejących po scaleniu i nie nadpisuje już zapisanych stanów.


## Schema 5 – awarie i waluty (ALFA 3.3)
Kopia JSON zawiera dodatkową tablicę `machineFaults` z identyfikatorem zgłoszenia, maszyną, datą, tytułem, opisem, priorytetem, statusem, rozwiązaniem, numerami użytych części i osobą odpowiedzialną. Wpisy serwisowe zawierają dodatkowe pole `currency` (kod ISO 4217). W starszych kopiach brak waluty oznacza pusty kod; aplikacja nie dopisuje domyślnej waluty i nie sumuje kwot o różnych kodach. Import schematów 1–4 pozostaje obsługiwany.
