# Jak zbudować APK przez GitHub Actions (także z telefonu)

Ta metoda nie wymaga instalowania Android Studio, JDK ani Android SDK na telefonie. Kompilacja odbywa się na runnerze GitHub Actions.

## Wariant A — projekt jest już w repozytorium

1. Otwórz `https://github.com/gaelpl-fixed/cleantech`.
2. Sprawdź, czy pliki projektu (`settings.gradle.kts`, `build.gradle.kts`, katalog `app`) znajdują się w katalogu głównym repozytorium albo w katalogu `aml320`.
3. Upewnij się, że plik `.github/workflows/build-apk.yml` z tej paczki znajduje się w repozytorium. Jeśli trzeba, dodaj go przez **Add file → Create new file** i nazwij dokładnie `.github/workflows/build-apk.yml`, a następnie wklej zawartość pliku.
4. Otwórz zakładkę **Actions** → **Build AML CleanTech APK** → **Run workflow**.
5. Po zakończeniu wybierz udane uruchomienie workflow i pobierz artefakt `AML-CleanTech-by-GAEL-ALFA-3.3-debug`.
6. Rozpakuj pobrany artefakt ZIP. W środku będzie `app-debug.apk`. Przenieś go na telefon i uruchom instalację. Android może poprosić o zgodę na instalowanie aplikacji z tego źródła.

## Wariant B — w repozytorium nie ma jeszcze źródeł ALFA 3.3.0

Prześlij zawartość tej paczki do repozytorium, zachowując strukturę katalogów. Najprościej zrobić to przez GitHub Codespaces (jeśli jest dostępny na koncie) albo na komputerze z Git. Po przesłaniu plików uruchom workflow jak w wariancie A.

## Ważne

- Workflow buduje wariant **debug APK** — nadaje się do instalacji i testów, ale nie jest podpisanym wydaniem produkcyjnym do Google Play.
- Artefakt jest przechowywany przez 14 dni.
- Jeśli kompilacja zakończy się błędem, otwórz log zadania **Build debug APK (cloud)** i sprawdź pierwszy błąd Gradle/Kotlin.
- Samo połączenie GitHuba z ChatGPT nie oznacza, że ChatGPT ma uprawnienie do zapisu w repozytorium. Nie wykonano tu push ani uruchomienia workflow.
