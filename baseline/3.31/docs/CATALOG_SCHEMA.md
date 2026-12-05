# Struktura katalogu — ALFA 1.3 (Room 7)

Katalog jest przechowywany lokalnie w bazie Room (SQLite), plik `aml_cleantech_catalog.db`.

## Tabela `machines`
- `machineId` — stabilny klucz producent/model.
- `brand`, `model`, `type`, `note` — identyfikacja i klasyfikacja.
- `variant` — oznaczenie wariantu / konfiguracji.
- `specsText` — parametry zapisane jako linie tekstu.
- `serialNumberFrom`, `serialNumberTo` — tekstowe granice numerów seryjnych wariantu, jeśli znane.
- `dataStatus` — poziom weryfikacji i uwagi.

## Tabela `parts`
- `partId` — klucz producent/numer części.
- `brand`, `model`, `number`, `name` — identyfikacja pozycji.
- `status`, `category`, `compatibility`, `assembly`, `recordType` — klasyfikacja i kontrola jakości danych.
- `variant`, `serialNumberFrom`, `serialNumberTo` — wariant i ograniczenie zastosowania części.
- `verificationSource` — źródło, na podstawie którego potwierdzono zgodność.

## Dostęp
`CatalogDao` udostępnia strumienie `Flow` dla maszyn i części oraz operacje zapisu i usuwania. Indeksy obejmują producenta, model, typ, numer katalogowy, kategorię, zespół, wariant i granice zakresów seryjnych.

## Zasady danych
1. Nie traktować wpisu jako gwarancji kompatybilności.
2. Nie łączyć automatycznie wariantów tylko dlatego, że nazwa modelu jest podobna.
3. Wymiary osprzętu (np. 650 mm i 750 mm) muszą pozostać rozróżnione.
4. Ceny, stany magazynowe i dostępność mogą być prezentowane dopiero po integracji z wiarygodnym źródłem.
5. Dokumenty i rysunki OEM mogą być dystrybuowane wyłącznie z odpowiednimi prawami.

## Kolejny krok
Dodać historię zmian katalogowych, pełną walidację zakresów seryjnych według producenta i synchronizację z backendem po zdefiniowaniu kontraktu API.


## Grupa produktowa (Room v2)

Tabela `machines` zawiera pole `productGroup`, oddzielone od `type`. `type` opisuje konstrukcję/sposób prowadzenia (np. Walk-Behind, Ride-On, Stand-On, Compact / Upright, Autonomous), a `productGroup` opisuje funkcję urządzenia (np. Szorowarki, Polerki / maszyny jednotarczowe, Zamiatarki, Odkurzacze). Migracja `1→2` dodaje pole z wartością domyślną i klasyfikuje podstawowe historyczne rekordy; nowe rekordy katalogowe są dodawane w trybie IGNORE, aby nie nadpisywać edycji użytkownika.


## Migracja Room 2→3
Dodaje do `machines` pola `serialNumberFrom` i `serialNumberTo`; do `parts` pola `variant`, `serialNumberFrom`, `serialNumberTo` i `verificationSource`. Wszystkie pola otrzymują pusty tekst jako wartość domyślną, więc istniejące rekordy i kopie użytkownika nie tracą danych. Zakresy są tekstowe; nie należy zakładać, że numery seryjne różnych producentów mają wspólny format porównywalny leksykograficznie.


## Tabela `compatibility` (Room v4)
- `compatibilityId` — deterministyczny klucz relacji złożony z maszyny, części, wariantu i zakresu seryjnego.
- `machineId`, `partId` — klucze wskazujące rekordy w tabelach `machines` i `parts`.
- `variant`, `serialNumberFrom`, `serialNumberTo` — ograniczenia konkretnego zastosowania.
- `assembly` — zespół techniczny, np. układ ssący, szczotka lub napęd.
- `verificationStatus`, `verificationSource`, `note` — status i ślad weryfikacji.

Migracja Room 3→4 tworzy tabelę i indeksy. Relacje nie są automatycznie uznawane za potwierdzone; domyślny status to „Do weryfikacji”. Usunięcie maszyny lub części usuwa powiązane rekordy relacji z poziomu aplikacji. Kopia JSON schemaVersion 2 zawiera relacje; parser nadal przyjmuje schemat 1.


## Tabela `machine_image_references` – Room 5
- `imageId` – unikalny identyfikator wpisu.
- `machineId` – klucz maszyny `brand|model`; dla historii bez dopasowania wartość `UNASSIGNED`.
- `filePath` – ścieżka do pliku w prywatnym katalogu aplikacji.
- `imageType` – `REFERENCE` albo `HISTORY`.
- `labelsText` – ogólne etykiety ML Kit zapisane jako tekst rozdzielony separatorem `|`.
- `ocrText` – tekst odczytany ze zdjęcia przez OCR.
- `note` – opis pochodzenia wpisu.
- `createdAt` – czas utworzenia w milisekundach Unix.

Pliki zdjęć nie są przechowywane jako BLOB w bazie i nie są częścią eksportu JSON/CSV.


## Zdjęcia referencyjne – wersja 6
Tabela `machine_image_references` zawiera teraz dodatkowe pole `viewAngle` (`TEXT NOT NULL DEFAULT 'Widok ogólny'`) oraz indeks `index_machine_image_references_viewAngle`. Pole określa perspektywę zdjęcia: widok ogólny, przód, tył, lewy/prawy bok, panel sterowania, głowica szczotek, belka ssąca, tabliczka znamionowa lub komora akumulatorów. Migracja 5→6 zachowuje wszystkie istniejące rekordy i przypisuje im domyślny widok ogólny.


## Zdjęcia – Room 7
Tabela `machine_image_references` przechowuje metadane referencji i historii: `viewAngle` określa kąt ujęcia, a `visualHash` zawiera 64-bitowy perceptual difference hash zapisany jako ciąg 64 znaków `0`/`1`. Starsze rekordy otrzymują pusty `visualHash` podczas migracji 6→7 i nadal mogą być porównywane na podstawie etykiet ML Kit. Indeks złożony `imageType, viewAngle` ułatwia filtrowanie referencji. Sam plik fotografii pozostaje w prywatnym katalogu aplikacji, nie w bazie i nie w eksporcie JSON/CSV.


## Tabela `service_records` – Room 10 (ALFA 3.1)
- `recordId` – unikalny identyfikator wpisu serwisowego.
- `machineId` – klucz maszyny `brand|model`.
- `performedAt` – data i czas wpisu w milisekundach Unix.
- `category`, `title`, `description` – rodzaj czynności, tytuł i opis prac.
- `partsNumbers` – numery części wpisane przez użytkownika; nie tworzą automatycznie relacji kompatybilności.
- `meterHours`, `cost` – tekstowe wartości przebiegu/motogodzin i kosztu; aplikacja nie narzuca jednostki ani waluty.
- `technician`, `nextServiceDate` – wykonawca i tekstowy termin kolejnego przeglądu.

Migracja Room 9→10 tworzy tabelę i indeksy bez zmiany istniejących tabel. Wpisy są lokalne. Raport PDF można udostępnić z systemowego menu Androida.
