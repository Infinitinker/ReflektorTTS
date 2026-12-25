<p align="center">
  <img src="docs/images/icon.png" alt="Ikona ReflektorTTS: mikrofon studyjny w pomarańczowym świetle reflektora" width="128">
</p>

<h1 align="center">ReflektorTTS</h1>

<p align="center">
  <b>Twoje aplikacje, czytane na głos.</b><br>
  Czyta dialogi i napisy z gier i innych aplikacji, a jeśli chcesz, także je tłumaczy, jak lektor w filmie.
</p>

<p align="center">
  <a href="https://github.com/Infinitinker/ReflektorTTS/releases/latest"><img src="https://img.shields.io/github/v/release/Infinitinker/ReflektorTTS" alt="Najnowsze wydanie"></a>
  <a href="https://github.com/Infinitinker/ReflektorTTS/actions/workflows/checks.yml"><img src="https://img.shields.io/github/actions/workflow/status/Infinitinker/ReflektorTTS/checks.yml?branch=main&label=checks" alt="Wynik testów gałęzi main"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue" alt="Licencja: GPL-3.0-or-later"></a>
  <img src="https://img.shields.io/badge/platform-Windows-555" alt="Platforma: Windows">
  <img src="https://img.shields.io/badge/works-offline-2ea44f" alt="Działa offline">
</p>

[English](README.md) · Polski

ReflektorTTS czyta na głos tekst aplikacji, gdy tylko pojawi się on na ekranie, i może go od razu tłumaczyć, w stylu lektora znanego z polskiej telewizji: jeden spokojny głos czyta tłumaczenie, a w tle słychać oryginalną ścieżkę dźwiękową. W grach działa to tak samo: oryginalny dźwięk gra dalej, trochę ciszej, a głos czyta kwestię w twoim języku.

<p align="center">
  <a href="https://github.com/Infinitinker/ReflektorTTS/releases/latest"><b>⬇️ Pobierz ReflektorTTS dla systemu Windows</b></a>
</p>

## Co robi

- 🗣️ **Czyta tekst na głos**, gdy tylko się pojawi: dialogi, napisy w przerywnikach filmowych, podpowiedzi.
- 🌍 **Tłumaczy go od razu**, offline, za pomocą modeli Argos Translate.
- 🔉 **Ścisza dźwięk aplikacji**, gdy głos mówi, a potem przywraca poprzednią głośność.
- 💬 **Wyświetla napisy** w grach z nakładką (panelem i napisami rysowanymi na obrazie gry), na przykład tłumaczenie, gdy słychać oryginał.
- 🎮 **Ustawisz go bez wychodzenia z gry**, jeśli gra ma nakładkę: **Ctrl+Shift+R** otwiera panel ustawień, bez Alt+Tab, którego starsze gry często nie wytrzymują. Każdą aplikację, z nakładką czy bez, ustawisz też w oknie ReflektorTTS.
- 🔒 **Zostaje na twoim komputerze**: działa offline, czytany tekst nigdy nie opuszcza komputera i nic nie jest pobierane, dopóki o to nie poprosisz.
- 🧩 **Poznaje nowe aplikacje dzięki profilom**: to jeden mały plik na aplikację, który każdy może napisać i udostępnić.

## Obsługiwane aplikacje

ReflektorTTS czyta gry, takie jak Grand Theft Auto III, Vice City, San Andreas i Mad Max, oraz napisy do filmów w VLC media player. [SUPPORTED-APPS.md](SUPPORTED-APPS.md) (po angielsku) wymienia wszystkie czytane aplikacje: skąd pochodzą (na przykład ze Steama), co jest w nich czytane, jak dokładnie je przetestowano, co pokazuje medal, i w jakich językach. Kolejne aplikacje można dodawać bez zmian w samym ReflektorTTS; zobacz [Profile](#profile).

## Pierwsze kroki

1. **Pobierz** `ReflektorTTS-<version>-windows-x64-setup.exe` z [najnowszego wydania](https://github.com/Infinitinker/ReflektorTTS/releases/latest) i uruchom go. Instalator instaluje ReflektorTTS tylko dla ciebie, bez pytania o uprawnienia administratora, albo, jeśli tak wybierzesz, dla wszystkich użytkowników komputera.
2. **Uruchom ReflektorTTS** z ostatniej strony instalatora albo z menu Start. Jego ikona pojawi się obok zegara; kliknij ją, aby otworzyć okno.
3. **Uruchom obsługiwaną aplikację.** ReflektorTTS ją rozpozna i zacznie czytać jej tekst głosem, który jest już w systemie Windows.
4. **Wybierz głos**, języki, tempo mowy i inne ustawienia: w grze z nakładką naciśnij **Ctrl+Shift+R** (które gry ją mają, podaje [SUPPORTED-APPS.md](SUPPORTED-APPS.md), po angielsku), a dla dowolnej aplikacji wybierz **Profile settings…** (ustawienia profilu) na karcie **Status**, gdy aplikacja jest czytana.

Lepsze głosy i modele tłumaczeń pobierzesz w oknie, na kartach **Voices** (głosy) i **Translations** (tłumaczenia).

Wolisz niczego nie instalować? Pobierz `ReflektorTTS-<version>-windows-x64.zip`, rozpakuj go w dowolnym miejscu i uruchom `reflektortts.exe`.

<table>
  <tr>
    <td><img src="docs/images/status.png" alt="Karta Status: co robi ReflektorTTS, jego głos, języki i dźwięk aplikacji, z odnośnikami do projektu i stron wsparcia"></td>
    <td><img src="docs/images/profiles.png" alt="Karta Profiles z listą dołączonych profili, ich medalami, przetestowanymi językami i stanem; zaznaczony jest profil Grand Theft Auto: San Andreas, a obok widać jego szczegóły: przetestowane języki, słowniczek i reguły wymowy"></td>
  </tr>
  <tr>
    <td align="center">Co robi ReflektorTTS</td>
    <td align="center">Czytane aplikacje, z oceną tego, jak dokładnie je przetestowano</td>
  </tr>
  <tr>
    <td><img src="docs/images/voices.png" alt="Karta Voices z listą głosów Piper do pobrania w każdym języku obok zainstalowanych głosów systemu Windows; zaznaczony jest zainstalowany polski głos pl_PL-gosia-medium, a obok widać jego opis"></td>
    <td><img src="docs/images/translations.png" alt="Karta Translations z listą modeli Argos Translate do pobrania dla każdego języka; zaznaczony jest zainstalowany model z angielskiego na polski"></td>
  </tr>
  <tr>
    <td align="center">Głosy do pobrania</td>
    <td align="center">Modele tłumaczeń do pobrania</td>
  </tr>
</table>

## Okno ReflektorTTS

ReflektorTTS działa obok zegara: z menu jego ikony otworzysz okno albo przeglądarkę ReflektorTTS, wstrzymasz czytanie, włączysz lub wyłączysz **Start with Windows** (uruchamianie razem z systemem Windows) i zakończysz program. Zamknięcie okna nie kończy ReflektorTTS.

- **Status** pokazuje, co robi ReflektorTTS: którą aplikację czyta albo że na nią czeka, a także czy trafił na wersję aplikacji, której jej profil jeszcze nie obsługuje. Pokazuje też głos, języki i to, co dzieje się z dźwiękiem aplikacji: według ustawień profilu czytanej aplikacji, a gdy żadna nie działa, według tych, z którymi zaczyna nowa. Gdy ReflektorTTS nie może czytać aplikacji, karta mówi, dlaczego i co zrobić, dopóki problem nie zniknie. Możesz tu też wstrzymać czytanie, otworzyć ustawienia profilu czytanej aplikacji przyciskiem **Profile settings…**, otworzyć [przeglądarkę ReflektorTTS](SUPPORTED-APPS.md#reflektortts-browser) (opis po angielsku) z sekcji **Tools** (narzędzia) i zakończyć ReflektorTTS, a odnośniki prowadzą do strony projektu, zgłaszania błędów i stron wsparcia.
- **Profiles** (profile) to lista profili, dołączonych i własnych, z medalem za to, jak dokładnie każdy przetestowano, i z językami, w których to zrobiono. Karta mówi, które profile są używane i dlaczego inne nie, pozwala je włączać i wyłączać, a pliki profili kopiować, usuwać i importować. **Profile settings…** otwiera ustawienia profilu zaznaczonej aplikacji w panelu bocznym, osobnym oknie obok okna ReflektorTTS. Są takie same jak w grze i działają także wtedy, gdy aplikacja nie jest uruchomiona, więc ustawisz ją przed startem, także taką bez nakładki. Kolejne kliknięcie przenosi to okno na wierzch. Aplikacja, którą można czytać dopiero po zmianie jej własnych ustawień, na przykład VLC media player, ma stan **Not set up** (nieskonfigurowana), dopóki nie włączysz jej integracji: **Integration…** otwiera okno, które mówi, co integracja zmienia i czy jest włączona. **Enable** (włącz) wprowadza tam tę zmianę, a **Disable** (wyłącz) przywraca to, co zmieniła.
- **Voices** (głosy) i **Translations** (tłumaczenia) służą do pobierania głosów i modeli tłumaczeń; zobacz [Głosy](#głosy) i [Tłumaczenie](#tłumaczenie).
- **Settings** (ustawienia) ma przełącznik **Start with Windows**: po zalogowaniu ReflektorTTS uruchamia się wtedy sam, ukryty obok zegara. Pierwsza instalacja tylko dla ciebie włącza go, chyba że odznaczysz to w instalatorze; wyłączysz go też w Menedżerze zadań, wśród aplikacji autostartu. Karta otwiera również foldery ustawień, logów i profili.

Głos aplikacji jest wczytywany, gdy ona startuje, i zwalniany, gdy ją zamkniesz. Raz użyty model tłumaczenia zostaje w pamięci, dopóki nie zakończysz ReflektorTTS, więc następna aplikacja jest tłumaczona od razu.

## W grze

W aplikacji z nakładką naciśnij **Ctrl+Shift+R**, aby otworzyć panel ustawień. Od góry do dołu pokazuje on drogę tekstu przez ReflektorTTS:

- **Input** (wejście): język aplikacji i to, które z jej tekstów są czytane.
- **Processing** (przetwarzanie): etapy, przez które przechodzi każda kwestia, na przykład tłumaczenie; każdy można włączyć lub wyłączyć osobno dla wyświetlanego tekstu i dla mowy.
- **Output** (wyjście): twój język, głos, tempo mowy, to, co robi nowa kwestia, gdy czytana jest jeszcze poprzednia, dźwięk aplikacji, wstrzymywanie i napisy.

Panel pokazuje też ostatnią przeczytaną kwestię. Wszystko, co w nim wybierzesz, jest zapisywane osobno dla każdej aplikacji, w folderze `%LOCALAPPDATA%\ReflektorTTS\settings\profiles\`, w jednym pliku na aplikację; usunięcie pliku przywraca ustawienia domyślne tej aplikacji.

Te same ustawienia, bez wstrzymywania i ostatniej przeczytanej kwestii, otwiera w panelu bocznym przycisk **Profile settings…**: na karcie **Status** dla czytanej aplikacji, a na karcie **Profiles** dla dowolnej, uruchomionej lub nie.

## Głosy

- **Głosy systemu Windows** to te, które są zainstalowane w Ustawieniach systemu Windows > Czas i język > Mowa, np. Microsoft Adam (polski). Kilka z nich jest w systemie od początku, więc ReflektorTTS mówi bez pobierania czegokolwiek.
- **Głosy Piper** brzmią naturalniej, a pobierzesz je na karcie **Voices**. Domyślnie preferowany, `en_US-ljspeech-medium`, wytrenowano na zbiorze LJ Speech, który należy do domeny publicznej.

Zaznacz głos, aby przeczytać jego licencję i otworzyć jego stronę, a potem wybierz **Download** (pobierz): od razu można go używać, nawet w działającej aplikacji. **Preview** (podgląd) pozwala najpierw posłuchać zainstalowanego głosu.

Jako swój możesz wybrać dowolny język. Jeśli nie ma dla niego głosu, kwestie są tylko tłumaczone i wyświetlane jako napisy. Karta **Voices** zawiera głosy Piper w ponad 40 językach.

## Tłumaczenie

W panelu ustawień wybierz język aplikacji w sekcji **Input**, a swój w sekcji **Output**; gdy się różnią, każda kwestia jest tłumaczona, zanim zostanie przeczytana i wyświetlona. Aby słuchać oryginału, odznacz `translate` w sekcji **Processing**.

Tłumaczą modele [Argos Translate](https://github.com/argosopentech/argos-translate), po jednym na każdą parę języków, do pobrania na karcie **Translations**: z angielskiego na około 50 języków i z powrotem oraz między hiszpańskim a portugalskim. Między dwoma innymi językami, na przykład z niemieckiego na polski, tłumaczyć się jeszcze nie da. Modele działają offline, na procesorze, i potrzebują około 0,1 s na kwestię. Na przykład model angielsko-polski (około 80 MB) powstał z modelu [OPUS-MT](https://github.com/Helsinki-NLP/Opus-MT) Jörga Tiedemanna i Santhosha Thottingala i jest objęty licencją CC-BY 4.0.

Napisy w grze i panel ustawień nie pokazują jeszcze każdego pisma: zamiast znaków chińskich, japońskich, koreańskich, tajskich, indyjskich i niektórych innych widać prostokąty, a tekst pisany od prawej do lewej, na przykład arabski, hebrajski, perski i urdu, jest odwrócony. Te języki i tak są czytane na głos. Nazwy zachowane przez słowniczek wracają tylko w tłumaczeniach zapisanych alfabetem łacińskim.

Tłumaczeniu pomaga słowniczek profilu: zostawia bez tłumaczenia nazwy, które są też zwykłymi słowami („Sweet” pozostaje imieniem), nadaje slangowi właściwe znaczenie („hood” to nie maska samochodu) i mówi, jak wymawiać nazwy („Carl” jest po polsku czytany „Karl”, a w napisach zostaje „Carl”).

## Dźwięk aplikacji

Gdy czytana jest kwestia, ReflektorTTS ścisza dźwięk aplikacji do 30% jej własnej głośności, jak przy lektorze mówiącym na tle oryginału, a pół sekundy po tym, jak głos umilknie, przywraca poprzednią głośność. W sekcji **Output** panelu ustawień możesz to wyłączyć albo ustawić inną głośność po ściszeniu. Zmienia się tylko suwak tej aplikacji w mikserze głośności systemu Windows; inne aplikacje zachowują swoją głośność.

## Napisy

W grze z nakładką ReflektorTTS może też wyświetlać każdą kwestię jako napis na obrazie gry, na przykład tłumaczenie, gdy słychać oryginał. Włączysz je pod nagłówkiem **Subtitles** (napisy) w sekcji **Output** panelu ustawień; tam też ustawisz ich rozmiar i położenie. Domyślnie są u góry, żeby tekst samej gry, zwykle na dole, był widoczny.

## Profile

Każdą aplikację opisuje jeden plik JSON, profil: jak rozpoznać aplikację, skąd czytać jej tekst, jak go przetwarzać i jaki ma słowniczek. Własne profile trafiają do folderu `%LOCALAPPDATA%\ReflektorTTS\profiles\`, a zaimportujesz je na karcie **Profiles**. Format opisuje [docs/profiles.md](docs/profiles.md) (po angielsku), a [CONTRIBUTING.md](CONTRIBUTING.md) (po angielsku) mówi, jak udostępnić profil, żeby był dołączany do ReflektorTTS.

## Pytania

**Mój program antywirusowy blokuje `reflektortts-inject.exe`.**
Nakładka działa tak jak inne nakładki w grach: wczytuje się do gry, a do tego programy antywirusowe mogą nie mieć zaufania. Aby jej używać, zezwól na `reflektortts-inject.exe` w folderze `overlay`; gry są czytane także bez niej.

<!-- shared-start [unsigned]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

**Dlaczego ReflektorTTS nie ma podpisu cyfrowego?**
ReflektorTTS jest za darmo, a certyfikaty, którym ufa system, kosztują co roku. Dlatego system ostrzega przy pierwszym uruchomieniu, a odpowiedzi poniżej mówią, co wtedy zrobić. Aby mieć pewność, że pobrany plik jest prawdziwy, sprawdź go tak, jak opisuje odpowiedź „Jak sprawdzić pobrany plik?”.

<!-- shared-end -->
<!-- shared-start [windows, unsigned]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

**Windows wyświetla „System Windows ochronił ten komputer”.**
Filtr SmartScreen nie zna jeszcze programu ReflektorTTS, więc ostrzega przed pierwszym uruchomieniem. Wybierz **Więcej informacji**, a potem **Uruchom mimo to**.

**Inteligentna kontrola aplikacji zablokowała ReflektorTTS.**
Inteligentna kontrola aplikacji (Smart App Control), włączona na niektórych komputerach z Windows 11, uruchamia tylko programy podpisane albo znane firmie Microsoft jako bezpieczne. Nie ma przycisku **Uruchom mimo to** ani wyjątku dla jednego programu, więc ReflektorTTS nie uruchomi się, dopóki jest włączona. Można ją wyłączyć w programie **Zabezpieczenia Windows**: otwórz **Kontrola aplikacji i przeglądarki**, a potem ustawienia inteligentnej kontroli aplikacji. Najnowsze aktualizacje systemu Windows pozwalają włączyć ją później z powrotem bez ponownej instalacji systemu. W starszym systemie Windows albo gdy system nie wysyła opcjonalnych danych diagnostycznych, ponowne włączenie wymaga zresetowania lub ponownej instalacji systemu, więc najpierw go zaktualizuj.

<!-- shared-end -->
<!-- shared-start [github, release]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

**Jak sprawdzić pobrany plik?**
Opis każdego [wydania](https://github.com/Infinitinker/ReflektorTTS/releases) zawiera sumę kontrolną SHA-256 każdego pliku. Aby się upewnić, że plik jest kompletny i niezmieniony, wyświetl jego sumę kontrolną i porównaj ją z tą listą. Sumę kontrolną pliku wyświetla polecenie:

<!-- shared-end -->
<!-- shared-start [windows, release]: the text up to shared-end is the same in every project; change it only where all projects change together. -->
- w systemie Windows, w programie PowerShell: `Get-FileHash <plik>`
<!-- shared-end -->
<!-- shared-start [github, release]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

W [GitHub CLI](https://cli.github.com/) polecenie `gh attestation verify <plik> --repo Infinitinker/ReflektorTTS` pokazuje też, że plik zbudował proces Release tego repozytorium.

<!-- shared-end -->

**Czy mogę używać go w grach online?**
Nie. Nakładka i odczytywanie pamięci gry są przeznaczone do gier dla jednego gracza i trybów offline. Programy chroniące przed oszustwami mogą uznać je za oszukiwanie, a to grozi zablokowaniem konta.

**Aplikacja działa, ale nic nie jest czytane.**
Zajrzyj na kartę **Status**. Mówi ona, kiedy profil nie obsługuje jeszcze danej wersji aplikacji. Więcej powiedzą logi, które otworzysz na karcie **Settings**.

**Jak sprawić, żeby ReflektorTTS nie uruchamiał się razem z systemem Windows?**
Odznacz **Start with Windows** na karcie **Settings** albo w menu ikony obok zegara.

**Gdzie są moje ustawienia?**
W systemie Windows w folderze `%LOCALAPPDATA%\ReflektorTTS`, razem z pobranymi głosami i modelami, własnymi profilami i logami; foldery ustawień, logów i profili otworzysz na karcie **Settings**. Aktualizacja ReflektorTTS ich nie usuwa.

**Jak zaktualizować lub usunąć ReflektorTTS?**
Uruchom nowszy instalator. Jeśli ReflektorTTS działa, instalator poprosi, żeby najpierw go zakończyć (kliknij prawym przyciskiem ikonę obok zegara i wybierz **Quit**); zamknij też gry, które używają nakładki. Instalator zaktualizuje wtedy ReflektorTTS i zachowa twoje ustawienia. Aby usunąć program, otwórz Ustawienia systemu Windows > Aplikacje; podczas usuwania zobaczysz pytanie, czy skasować też ustawienia i pobrane pliki (usunięcie instalacji dla wszystkich użytkowników zostawia ustawienia i pliki każdego z nich). Jeśli masz włączoną integrację z VLC, najpierw ją wyłącz: razem z ustawieniami znika zapis tego, co ReflektorTTS zmienił w ustawieniach VLC. Jeśli używasz pliku zip, aby zaktualizować program, zastąp jego folder nowym, a aby go usunąć, skasuj ten folder i `%LOCALAPPDATA%\ReflektorTTS`.

## Współtworzenie

Profile kolejnych aplikacji, poprawki i pomysły są mile widziane: zobacz [CONTRIBUTING.md](CONTRIBUTING.md) (po angielsku).

<!-- shared-start [public]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

Problem z bezpieczeństwem? Zgłoś go prywatnie, jak opisuje [SECURITY.md](SECURITY.md) (po angielsku).

Pozostała dokumentacja (po angielsku):

<!-- shared-end -->

- [SUPPORTED-APPS.md](SUPPORTED-APPS.md): aplikacje, które czyta ReflektorTTS, i jak dokładnie każdą przetestowano
- [docs/profiles.md](docs/profiles.md): profile i ich format
- [native/README.md](native/README.md): kod natywny: nakładka i kod, który współdzieli
- [docs/architecture.md](docs/architecture.md): jak zbudowany jest ReflektorTTS i co jest w planach
- [docs/plugins.md](docs/plugins.md): pisanie źródeł, etapów, silników mowy (TTS) i źródeł pobierania
- [docs/development.md](docs/development.md): przygotowanie do pracy z kodem źródłowym, uruchamianie, kontrole i testy
- [docs/releasing.md](docs/releasing.md): jak powstaje i jest publikowane wydanie
- [docs/api.md](docs/api.md): lokalne API, przez które okno i nakładka sterują ReflektorTTS

## Wsparcie

ReflektorTTS jest za darmo, bez reklam i bez śledzenia. Jeśli dzięki niemu lepiej ci się gra, możesz postawić mi kawę:

<!-- shared-start [public]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

<p>
  <a href="https://ko-fi.com/infinitinker"><img src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?logo=kofi&logoColor=white" alt="Wsparcie na Ko-fi"></a>
  <a href="https://buycoffee.to/infinitinker"><img src="https://img.shields.io/badge/buycoffee.to-support-FFB400" alt="Wsparcie na buycoffee.to"></a>
</p>

Ko-fi przyjmuje karty i PayPal, a buycoffee.to BLIK i polskie przelewy.

<!-- shared-end -->

## Licencja

Copyright (c) 2026 Infinitinker. ReflektorTTS jest wolnym oprogramowaniem na licencji GNU General Public License w wersji 3 lub dowolnej nowszej (GPL-3.0-or-later); zobacz [LICENSE](LICENSE) (po angielsku). [COPYRIGHT](COPYRIGHT) (po angielsku) dodaje zgodę, na podstawie punktu 7 licencji GPL, na łączenie go z bibliotekami firm Intel i NVIDIA, z którymi zbudowany jest silnik tłumaczenia CTranslate2.

ReflektorTTS zawiera oprogramowanie i dane innych autorów: Pythona, pakiety Pythona, z których korzysta, biblioteki natywne nakładki i panelu bocznego (Dear ImGui, nlohmann/json, MinHook, SDL i bibliotekę uruchomieniową MinGW-w64) oraz dane językowe z Unicode CLDR i .NET. Ich licencje i informacje o prawach autorskich są w pliku [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) (po angielsku), który w wydaniu nosi nazwę `THIRD-PARTY-NOTICES.txt`.

Pliki gier firmy Avalanche są czytane zgodnie z opisem formatów w projekcie [Gibbed.MadMax](https://github.com/gigaHours/Gibbed.MadMax) (Rick Gibbed, licencja zlib), a skróty nazw plików liczy funkcja lookup3 Boba Jenkinsa, należąca do domeny publicznej. Tekst gry jest czytany z twojej własnej kopii, gdy gra działa, i nie jest nigdzie zapisywany.

ReflektorTTS nie jest powiązany z twórcami aplikacji, które czyta, ani przez nich wspierany; dotyczy to zarówno producentów i wydawców gier, jak i VideoLAN, twórcy VLC media player. Ich nazwy i znaki towarowe należą do ich właścicieli.
