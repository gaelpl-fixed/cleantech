# AML CleanTech ALFA 3.11 – rozpoznawanie lokalne bez Google Cloud

## Zakres
- Usunięto z procesu budowania integrację Google Cloud Vision z wersji 3.8 i ranking wyników Google z wersji 3.10. Aplikacja nie wymaga klucza Google Cloud ani projektu rozliczeniowego.
- Zachowano lokalne OCR oraz analizę etykiet obrazu ML Kit z wcześniejszych etapów.
- Rozszerzono lokalne mapowanie etykiet ML Kit na rodziny maszyn: szorowarki, zamiatarki, odkurzacze, polerki, ekstraktory, myjki ciśnieniowe, parownice, maszyny autonomiczne, maszyny kombinowane i osuszacze podłogowe.
- Zdjęcie pozostaje na urządzeniu podczas lokalnej analizy. Istniejące opcjonalne wyszukiwanie referencyjnych zdjęć w Wikimedia Commons nadal wysyła wyłącznie tekst zapytania, a nie zdjęcie użytkownika.
- Wersja Android: versionCode 42, versionName 3.11.0-alpha.

## Ograniczenia rozpoznawania
ML Kit Image Labeling używa ogólnego modelu etykietowania obrazów. Nie jest to jeszcze dedykowany, wytrenowany klasyfikator konkretnych modeli maszyn czyszczących. Wyniki określają rodzinę urządzeń i wymagają potwierdzenia przez OCR tabliczki znamionowej, katalog lub użytkownika. Nie należy traktować sugestii kategorii jako pewnego rozpoznania modelu.

## Budowanie
Workflow GitHub Actions `Build AML CleanTech APK` pakuje źródła i buduje APK debug. Gotowe pliki pojawiają się w artefaktach zakończonego sukcesem uruchomienia workflow.
