<!-- shared-start: the text up to shared-end is the same in every project; change it only where all projects change together. -->

# Terms

Each concept has one name, used in the interface, the code, file names, storage keys, the docs and commit messages, and never the words in its `Not` column, though one of them may still be the name of another concept.

## Shared terms

| Term | Meaning | Not |
|---|---|---|
| user | The human who uses the app. The interface may address the user as “you”. | person, customer |
| app | The program itself. “Apps” still means programs in general where the system’s own words say so, as in Smart App Control. A project’s own table may give the word a meaning of its own. | |
| instance | One of the app’s three forms, each with its own name and folders: the installed app; ReflektorTTS Dev, run from source; and ReflektorTTS E2E, which the end-to-end tests run. | copy, mode, variant |
| the system | What the app runs on: Windows, macOS or Linux. “Platform” is only for the target of a release and for the code that differs by system: the platform module (code.platform) and the README’s platform badge. | OS, operating system |
| quit | Ending the app: **Quit** in the interface. “Close” is for a window. | exit |
| interface | The visible part of the app. In the code, `ui` may still name it. | UI, GUI |
| folder | A folder on the disk. “Directory” only where an API or a tool names it so. | directory |
| data folder | The folder where the app keeps the user’s settings and data, one name even where the system splits it into several folders. | app data, profile folder, config folder, per-user folders |
| settings | What the user chooses, and the Settings window or tab where they choose it. `config` may name a tool’s files, and `options` the command line’s. | preferences, options, configuration |
| cache | Files the app can fetch or make again: clearing it loses nothing. | |
| log, logs folder | The log is what the app writes down as it runs, for the user to read; the logs folder holds its files. | |
| enable, disable | Making a feature, a plugin or a part of the app work, or stopping it: **Enable** and **Disable** in the interface, “enabled” and “disabled” in the docs and the code. | turn on, turn off, activate, switch on |
| command | Something the user or an agent runs, the same way from a menu, a shortcut or the local API. | action, operation |
| shortcut | The keys that run a command. | hotkey, accelerator |
| render | Working out the result’s pixels or sound from the project: on screen while the user works, or into a media file, such as a video, an image or a sound, that the user keeps. | export (for a media file) |
| export, save, import | Export writes the project’s own data in another program’s format, such as OpenTimelineIO or OBJ; save keeps the user’s work in the app’s own file; import brings a file in. | render (for another program’s format) |
| plugin | A part found through a manifest or an entry point, so adding one changes neither the core nor the interface. | extension, add-on |
| built-in plugin | A plugin that ships with the app. | bundled plugin, core plugin |
| third-party plugin | A plugin that does not ship with the app, such as one the user writes or adds. | own plugin, user plugin, external plugin |
| module | A part of the code: a package, or a folder with its build target. Never a plugin. | |
| source, stage, sink | The nodes of a pipeline: a source makes data, a stage changes it on the way, a sink takes the result. | producer, filter, output |
| local API | The app’s versioned HTTP API on 127.0.0.1, with its stream of events. “API server” is only the part that serves it. | server, remote control |
| agent | An AI program that drives the app through its local API. | bot, assistant |
| end-to-end tests | Tests that drive the built app as the user does: `e2e` in identifiers, `E2E` in names. | |
| release, release file, Windows zip | The published version, each file of it, and the zip of the Windows release. | portable |
| checksum | The SHA-256 the user checks a downloaded release file with. | hash |

## This project’s terms

The concepts of this project alone. A shared term means something else here only where this table says so.

<!-- shared-end -->

A new concept gets its name here first. Where the interface words a concept for users, the table says so.

| Term | Meaning | Not |
|---|---|---|
| app | Here a program ReflektorTTS reads, such as a game or a media player, in place of the shared meaning: in the shared terms above, "the app" is ReflektorTTS. "Game" is used only for what concerns games alone. | target, game (for any app) |
| profile | One JSON file that describes one app: how to recognize it, where to read its text, how to process it, and its glossary. A profile is bundled with ReflektorTTS or custom, the user's own: **Bundled**, **Custom** and **Custom (overrides bundled)** in the interface, and `bundled`, `custom` and `override` as its `origin` in the local API. | app config, preset (a preset is CMake's), your own, user profile |
| build | One version of an app's executable, told apart by its SHA-256, the same in the interface and the code. A profile can list the builds it was tested with; a build it does not list is neither read nor given the overlay. Where an app comes from, such as Steam, GOG or a disc, is not part of its build: SUPPORTED-APPS.md shows it under **From**. | app version, release (a release is ReflektorTTS's), edition |
| rating | How far a profile is tested: bronze, silver, gold or platinum, shown as a medal. | score, grade |
| tested languages | The languages a profile was tested with: the app's own, and those its lines were translated into and spoken in; or **Any language** for one that reads text whatever its language. They are the ones tried, not a limit. The interface says **Tested languages**, lists them by code in the Profiles tab and names them in the details. | supported languages (they are no limit) |
| profile settings | What the user chooses for one app, kept for each profile in the data folder, apart from the profile itself: the languages, the voice, how lines are spoken and shown, and which sources and stages are enabled. The interface opens them with **Profile settings…** | app settings (an app's own settings are what an integration changes) |
| plugin | As in the shared terms, found through its Python entry point: here a source, a stage, a TTS engine or a download source. Each kind has its entry-point group and plugin object: `reflektortts.sources` and `SourcePlugin`, `reflektortts.stages` and `StagePlugin`, `reflektortts.tts_engines` and `TtsEnginePlugin`, `reflektortts.download_sources` and `DownloadSourcePlugin`. | |
| source | A plugin that reads an app's text when polled: `memory`, `avalanche`, `vlc`, `browser`. | reader |
| stage | A plugin that changes or drops a line on its way to the sinks: `tracker`, `replace`, `translate`, `pronounce`, `normalize`. | processor |
| sink | Where finished lines go: `tts` speaks them, `subtitles` shows them over the app, `events` publishes them on the event bus. | output (an output is what a line is prepared for) |
| line | One piece of an app's text, such as a line of dialogue, a subtitle or a message, as a source reads it and as it is spoken and shown. One line may take several lines on screen. | text event, utterance, sentence |
| output | What a line is prepared for: the **text** shown, or **speech**. Each source's stages run once for each, so a stage can be enabled for one and disabled for the other. | mode, channel |
| input language, output language | The language of the app's text, and the language lines are prepared, spoken and shown in, both chosen by the user. The interface calls each **Language**, under Input and Output. | source language (a source is a plugin), target language |
| subtitles | Lines shown over the app by the overlay. | captions |
| glossary | A profile's words and phrases that translation and speech treat specially, for each input language. Each entry is a **term**, which is kept (never translated), has a meaning (the plain words it is translated as) or is pronounced (respelled for an output language). | dictionary, word list |
| speech rule | What stages do only for some output languages, named for users: **Numbers, dates and units** (`normalize` reads them as words) and **Glossary grammar** (`translate` and `pronounce` give glossary terms the endings the sentence needs). The Profiles tab lists, in a profile's details, the rules of the stages it uses with their languages. | |
| stand-in | A name the translate stage swaps a kept term for, which the model leaves untranslated but declines, and which is then swapped back. | placeholder |
| lektor mode | Reading an app in another language in the style of a Polish *lektor*: its lines are translated into the output language and spoken by one voice over the app's own sound, which ducking lowers when it is enabled. It is on while the input and output languages differ, the translate stage is enabled and a translation model for the two is installed; without one, the stage does nothing and lines pass untranslated. | dubbing, voice-over |
| translation model | An Argos Translate package for one pair of languages, which the translate stage runs. The interface lists them in the **Translations** tab. | language pack |
| voice | What lines are spoken with: a voice of one TTS engine, written `engine:name`. | narrator (the narrator is the core's part that speaks) |
| TTS engine | A plugin that turns text into speech with its voices: Piper, Windows. | speech engine, synthesizer |
| TTS process | The child process the core starts to speak lines with the current voice, so the core never loads a speech model. Messages to the user call it speech: "Speech stopped working (exit code 1): see the log." | TTS service, speech service, speech server |
| narrator | The core's voice: speaks lines through the TTS process, pauses, stops and switches voices. | speaker |
| voice preview | A sample sentence spoken with a voice, through a TTS process of its own. The interface's button is **Preview**. | voice sample, demo |
| speech rate | How fast lines are spoken, as a multiple of the voice's own pace. The interface's slider is **Speech rate**. | reading speed, tempo |
| ducking | Lowering the app's sound while the narrator speaks, and bringing it back afterwards. The interface says **Lower app sound while speaking**. | muting, attenuation |
| lowered volume | How loud the app's sound stays while the narrator speaks, as a fraction of its own volume: the slider **Lowered volume**, and `lowered_volume` in the profile settings and the local API. | duck volume, app volume (the app's own mixer volume), ducking level |
| download | A voice or a translation model the user asks for; nothing is downloaded otherwise. | asset |
| download source | A plugin that lists, installs and removes one kind of download: Piper's voices, Argos Translate's models. The Voices and Translations tabs show where each voice or model comes from, its download source or its TTS engine, in the **From** column. | provider, repository, source (a source reads an app's text) |
| integration | A change in an app's own settings that a source needs before it can read anything, such as VLC's web interface switched on: offered by the source plugin, made when the user enables it and put back when they disable it. A profile whose sources all need one that is disabled shows as **Not set up**. | tweak, app patch |
| the core | The headless part of ReflektorTTS: it finds apps, reads and processes their lines, and serves the local API. | backend, daemon, engine (an engine is a TTS engine or the translate stage's engine) |
| local API | As in the shared terms, served by the core, with its events on a WebSocket. Every user interface uses it; [api.md](api.md) describes it. | REST API |
| event bus | Carries the core's events (lines, subtitles, errors, the status) to whoever listens. | message bus |
| status | What the core is doing now: the app being read, its settings, the voice and a failing source's error. The desktop app shows it in its **Status** tab. | |
| desktop app | How ReflektorTTS is run: a window and a tray icon that follow the core through the local API, in the process that runs the core. | tray app, frontend |
| ReflektorTTS window | The desktop app's window, with its Status, Profiles, Voices, Translations and Settings tabs, which the tray icon opens. | main window |
| group box | A titled frame around related settings, such as Input, Processing and Output in the settings panel, Now, Tools and Details in the ReflektorTTS window, and each integration's frame in the Integration window. An indented part inside one is a section. | box, group |
| overlay | The C++ DLL loaded into an app's process, which draws the settings panel and the subtitles on the app's frames. | hook DLL, mod |
| injector | The program that loads the overlay into a running app. | launcher (the launcher starts the sidebar) |
| settings panel | The ImGui panel with an app's settings, in Input, Processing and Output group boxes, which the overlay draws over the app and the sidebar draws in a window of its own. Always the full name, also in the overlay's code. | panel (alone), ReflektorTTS panel, in-game panel, overlay panel |
| sidebar | The settings panel for one profile in a window of its own, `reflektortts-sidebar.exe`, which the desktop app opens with **Profile settings…** beside the ReflektorTTS window, as tall as it. Its title is "<app> – Profile settings – ReflektorTTS". | settings window, panel |
| ReflektorTTS browser | ReflektorTTS's own window for browsing the web, a process of its own, for reading the subtitles of videos on the web; a proof of concept that, for now, reads the captions of YouTube's videos. Its title is "<page> – ReflektorTTS browser". Always the full name: "your browser" and "the user's browser" are the user's own, such as the one ReflektorTTS opens links in. Inside its own code, `reflektortts.browser`, it is "the browser". | web viewer, web browser |
