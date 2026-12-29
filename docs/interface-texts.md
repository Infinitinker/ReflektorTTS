<!-- shared-start [interface]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

# Interface texts

How the texts of the interface are written: labels, buttons, menus, hints, messages and errors. Every new or changed text follows the rules for every language and those of its own language.

## Every language

| Rule | Write | Not |
| --- | --- | --- |
| Sentence case for labels, buttons, menu items, tab names and headings. | Save current settings, Restore defaults | Save Current Settings |
| The ellipsis character `…`, never three dots, and only on a command that asks for more before it acts, and on a progress text. A command that acts at once has none. | Open file…, Export…, Loading…, Downloading… | Loading..., Restore defaults… |
| Hints and descriptions are full sentences ending with a period. Labels have no period. | This item has no settings. (hint); Lock aspect ratio (label) | Small = quiet, large = loud (hint) |
| A result is joined to its cause with a colon. | The file could not be read: it is damaged. | The file could not be read – it is damaged. |
| A number in a message or a status is written as “Label: n”, which needs no plural forms. A counter beside the name of a tab, a filter or a section is written as “Name (n)”. | Files chosen: 3, Errors: 2 (status); Filters (3) (a section’s name) | 3 files chosen, Errors (2) (status) |
| A question before an action names the action and what it acts on. Its buttons name what they do, and the one that backs out is Cancel in the interface’s language. | Delete “Draft”? with **Delete** and **Cancel** | Are you sure? with **OK**, **Yes** or **No** |
| A control with a shortcut shows it as “Command (shortcut)” in its tooltip, with the keys of the system it runs on. | Undo (Ctrl+Z), New tab (⌘T) | Ctrl+Z: Undo |
| An error says what happened, then what to do, in the user’s terms, never as a stack trace. | The file could not be saved: the disk is full. Free some space, then try again. | ENOSPC: no space left on device |
| One name per concept: the terms in `docs/terms.md`. | a term’s name | synonyms for it |
| Quotes that belong to code or to text the user types or copies, such as JSON or a command, stay straight. | Add `"type": "object"` to the schema. | Add `“type”: “object”` |

Texts take values through the language’s string formatting (template literals, f-strings, `std::format`), never through concatenated strings.

<!-- shared-end -->

<!-- shared-start [interface-en]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

## English

| Rule | Write | Not |
| --- | --- | --- |
| American spelling. | Color, Center, Analyzing colors | Colour, Centre, Analysing colours |
| Curly quotes “ ” and the apostrophe ’. | Save changes to “Draft”?, the project’s name | Save changes to "Draft"?, the project's name |
| No contractions. | Do not save, The file cannot be opened. | Don’t save, The file can’t be opened. |
| No “Please”. | Choose PNG or JPEG. | Please choose PNG or JPEG. |
| “Could not” for an attempt that did not work, “cannot” for a state that lasts, never “failed”. | The settings could not be saved. This folder cannot be changed: it is read-only. | Saving the settings failed. Failed to change the folder. |
| The en dash `–` is only for ranges and as a separator in names and labels. | 22–119 mm, Inside – left | Drop a file – it is added to the list |
| A decimal point, units after a space, degrees and percent with no space, × between dimensions. | 10.4 mm, 120 × 120 mm, 360°, 42%, 80 MB | 10.4mm, 120x120 mm, 360 deg, 42 % |

<!-- shared-end -->

## This project’s own rules

The interface's texts are plain English strings, written in the code where they are used. There is no translation layer. They are:

- the ReflektorTTS window and the tray icon (Tkinter and pystray, in `src/reflektortts/desktop/`);
- the overlay's hint and settings panel, and the sidebar (ImGui, in `native/overlay/src/ui/`, `native/sidebar/src/` and `native/shared/`);
- what plugins give users to read: a stage's `type`, `summary` and `warning_when_disabled`, the names of download sources and TTS engines (`download_source_title`, `engine_title`), a voice's `installed_note`, an integration's `name` and `description`, and the titles and descriptions in their settings' JSON Schema;
- the messages of errors raised for the user, which the desktop app and the settings panel show as they are: a source's reading error, `IntegrationError`, `VoiceError`, `DownloadError`, and the local API's `{"error": "..."}` (see `docs/plugins.md` and `docs/api.md`);
- the installer's own messages (`[CustomMessages]` in `tools/installer.iss`).

| Rule | Write | Not |
| --- | --- | --- |
| A message the Status tab shows, such as a source's error, fits in two lines: the tab cuts a longer one and shows it whole only while the mouse is over it. A message may name what it is about, such as a file, since a new one replaces the last without another event. | No subtitles found in movie.en.srt: is it in the SubRip (.srt) format? | A paragraph on how VLC looks for subtitle files |
| A stage's `summary` is a few words beside its tick in the settings panel, with no period, like a label. `warning_when_disabled` replaces it while the stage is off. The settings panel keeps each stage to one line and cuts longer text. | Spells out numbers, dates and units; Needed: or the voice restarts on every reading | This stage spells out the numbers and amounts of money in the line. |
| A language is shown by its English name, then its own name in parentheses. A translation is shown as its two languages' English names joined by an arrow. A list of languages, such as a translation model's in the Translations tab, names each in full, separated by commas. | Polish (Polski); English → Polish; English, Polish (Polski) | Polski; en-pl; English, Polish |
| Where a list column has no room for languages' names, it shows their two-letter codes in capitals: the first three, then how many more. The details name them in full. | EN, PL, DE +6 | English, Polish, German, French, …; en, pl |
| Names of apps, voices, models and other products are written as their makers write them, also where that is not sentence case. | Mad Max, VLC media player, Argos Translate, Microsoft Adam | Mad max, VLC Media Player |
| Where a system cannot show a character, the code that hands the text over replaces it, never the text itself: the tray icon's title on Linux takes only Latin-1, so `latin1` in `desktop/tray.py` writes `…` there as three dots. | `title[: MAX_TITLE - 1] + "…"`, then `latin1(title)` | `"..."` written in the text |

The terms are in [terms.md](terms.md). Examples from this app for the shared rules: an error with what to do in "Close VLC first, then try again: VLC writes back its own settings when it closes."; a command that asks for more in "Profile settings…", "Integration…" and "Import…"; a progress text in "Downloading…" and "Playing…".
