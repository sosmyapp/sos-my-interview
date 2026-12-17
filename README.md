# SOS My Interview

**English** | [한국어](README.ko.md)

[![Release](https://img.shields.io/github/v/release/sosmyapp/sos-my-interview)](https://github.com/sosmyapp/sos-my-interview/releases/latest)
[![CI](https://github.com/sosmyapp/sos-my-interview/actions/workflows/ci.yml/badge.svg)](https://github.com/sosmyapp/sos-my-interview/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Interview coming up? A mock interview app for practising job interviews **in English**, running on
your own machine. It asks the questions aloud, records your answer, and scores both your English
and what you said.

![The home page of SOS My Interview](docs/images/home.png)

## Features
- **Listening first**: the interviewer reads each question aloud, and its text stays hidden until you ask for it.
- **Follow-up questions**: up to two follow-ups dig into what you just said, as a real interviewer would.
- **Two separate scores**: English (grammar, vocabulary, naturalness, pronunciation, intonation, stress) and content (relevance, structure, specificity), with corrected sentences and a stronger version of your answer.
- **Fitted to your level**: choose your English level (CEFR A2 to C1) and the better sentences are written at it or one step above, so you can say them yourself.
- **Pages and feedback in your language**: menus, buttons, and feedback in Korean, Japanese, Chinese, Spanish, and more; questions and model answers stay in English.
- **Questions for the job you want**: add a job posting (link or text) and your résumé to get questions written for that role.
- **History**: every answer is kept with its transcript, scores, and recording, so you can see how you improve.
- **Private by default**: speech-to-text and the interviewer's voice run locally, and your data stays on your computer. Only what the feedback needs goes to the LLM provider you choose, with your own API key: your answers (text, and audio for pronunciation scoring) and the résumé and job postings you add. Opening Settings loads the list of the other SOS apps from sosmy.app, which says nothing about you but, like any request, shows it your IP address.

The app runs locally for a single user; there is no account, server, or deployment.

## Install
Installers for **Apple Silicon Macs**, **64-bit Windows**, and **64-bit Linux** (PC and ARM) are attached to each
[release](https://github.com/sosmyapp/sos-my-interview/releases/latest).

### macOS

1. Download the `.dmg`, open it, and drag the app to Applications.
2. The build is not signed with an Apple developer certificate, so macOS blocks it at first. Run
   this once in Terminal, then open the app:
   ```bash
   xattr -cr "/Applications/SOS My Interview.app"
   ```
3. The first launch downloads Python and the Python packages, so it needs an internet connection
   and can take a few minutes. Allow camera and microphone access when asked.

Nothing else has to be installed, because the app ships its own [uv](https://docs.astral.sh/uv/).

### Windows
1. Download `SOS-My-Interview-Setup-<version>.exe` and run it. It installs for your user account
   only and needs no administrator rights.
2. The installer is not signed, so Windows shows "Windows protected your PC". Choose
   **More info**, then **Run anyway**.
3. The first launch downloads the Python packages (Python itself is in the installer), so it
   needs an internet connection and can take a few minutes. If the app cannot use the camera or
   microphone, allow them for desktop apps in Windows' privacy settings; the app offers to open
   that page.

The Windows installer is built and checked by automated jobs only (the backend's tests, the
server started as the app starts it, and the installer built); it has not been tried by hand
on a Windows machine yet. Please open an issue if something does not work.

### Linux
For 64-bit PCs (x86-64), from the first release that lists a `.deb` or `.AppImage` file, and
for 64-bit ARM (arm64, for example Linux in a virtual machine on an Apple Silicon Mac), from the
first release that lists an `-arm64` file. Take the files for your processor:
`dpkg --print-architecture` (or `uname -m`) prints `amd64` (`x86_64`) for a PC and `arm64`
(`aarch64`) for ARM. A package for the other processor does not install: apt then says that
every library it needs "is not installable".

- **Debian, Ubuntu, and their relatives**: download `SOS-My-Interview-<version>-amd64.deb` (or
  `-arm64.deb`) and install it in a terminal with
  `sudo apt install ./SOS-My-Interview-<version>-amd64.deb` (or the `-arm64.deb`), which also
  installs the libraries it needs. Opening the file in Ubuntu's App Center may fail with only
  "Something went wrong". Open **SOS My Interview** from the applications menu.
- **Other distributions**: download `SOS-My-Interview-<version>-x86_64.AppImage` (or
  `-arm64.AppImage`), make it executable (`chmod +x SOS-My-Interview-<version>-x86_64.AppImage`), and run it. On Ubuntu
  24.04 or later use the `.deb` instead: Ubuntu may stop the AppImage at launch with a sandbox
  error.

The first launch downloads Python and the Python packages, as on macOS. Like the Windows app,
the Linux app has been tried only by automated checks and in a container, not on a desktop by
hand. Please open an issue if something does not work.

### Other systems
On Intel Macs there is no installer yet; [run it from source](#run-from-source).

### Where files are kept, and uninstalling
Everything the installed app puts on disk is in one folder,
`~/Library/Application Support/SOS My Interview/` (on Windows, `%APPDATA%\SOS My Interview\`; on
Linux, `~/.config/SOS My Interview/`):

- `data/` — your interviews, recordings, settings, and the speech models
- `venv/`, `uv-cache/`, `python/` — the Python packages and Python itself, set up on the first launch
- `pycache/` — compiled Python files, kept so that later launches start faster
- `backend.log` — what the server wrote on the last launch, for when a start fails

To back up or move your interviews, copy `data/`. Deleting the app leaves this folder in place,
so to uninstall completely, move the app to the Trash and then delete that folder.
On Windows, remove SOS My Interview in **Settings → Apps**, then delete that folder. On Linux,
remove the package (`sudo apt remove sos-my-interview`) or delete the AppImage, then delete that
folder.

Versions up to 0.3.0 also used two shared caches. If you ran one of them, you can delete
`~/.cache/huggingface/hub/models--Systran--faster-whisper-small.en` and, if no other tool on your
Mac uses uv, `~/.cache/uv`.

### Updates
From version 0.3.0 on, the app asks GitHub for the latest release when it starts. When there is a
newer one, it offers to update: one click downloads it, replaces the app, and opens it again, with
your interviews and settings kept. You can also choose **SOS My Interview → Check for Updates…**,
or **Check for updates** at the bottom of Settings, which also shows the version you have and says
what it found in your language, with a button to update and restart. In a browser it gives a link
to download the new version.

Version 0.9.0 and older cannot install newer versions by themselves, because the project moved to a
new address. Install the [latest release](https://github.com/sosmyapp/sos-my-interview/releases/latest)
once by hand; your interviews and settings are kept, and later updates work in the app again.

- The download is checked against the SHA-256 that GitHub reports for the release file, and only
  files from this repository's releases are accepted. The app is not signed by Apple, so that
  check, not an Apple signature, is what the update relies on.
- After an update macOS may ask for camera and microphone access again.
- If the app cannot replace itself (for example, it was not moved to Applications), it opens the
  download page instead.
- On Windows the app tells you about a new version and opens the download page; run the new
  installer over the old version. Your interviews and settings are kept. The check is under
  **Help → Check for Updates…**.
- On Linux it does the same: install the new `.deb` over the old one, or replace the AppImage
  file with the new one. Your interviews and settings are kept.

## First setup
The app opens on the Settings page the first time.

1. **Your language**: pick the language the pages are shown and your feedback is explained in. It
   starts from your system language. **Appearance**, the card after it, follows your system's light
   or dark mode, or keeps the pages light or dark.
2. **AI model and API key**: choose a provider and model and paste that provider's API key. It is
   saved and checked with a test request.

Under Settings you can also choose your English level (see [Feedback](#feedback)) and your interviewer's voice, American or British, male or female;
see [Text-to-speech](#text-to-speech).

Tailored questions, follow-up questions, and feedback are written by an LLM through
[LiteLLM](https://docs.litellm.ai/docs/providers), so any supported provider works (Gemini,
Claude, OpenAI, OpenRouter, a local Ollama model, ...). Gemini is a good first choice: it has a
free tier, and it accepts audio, which the pronunciation scores need. Both settings can be
changed any time under Settings. The key is stored in the local
database (`app.db`), is never shown again in the UI, and is sent only to the chosen provider.

## How it works
### Speech-to-text
Answers are transcribed locally with [Whisper](https://github.com/SYSTRAN/faster-whisper): no API
key is needed and the audio never leaves your machine. The `small.en` model (~480 MB) is
downloaded into the data folder (`whisper/`) in the background when the app is first opened, with
its progress shown at the top of the page; an answer given before it is there waits for it; set the `WHISPER_MODEL` environment variable to use another one.

While you speak, live captions are shown: from the browser's Web Speech API in Chrome, Edge,
and Safari, and from the same local Whisper model in the desktop app and other browsers. Allow
camera and microphone access when asked.

### Text-to-speech
Questions are read aloud with a local [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) voice.
The question text stays hidden until you press "Show question", so each question is listening practice first.
Its model files (~350 MB) are downloaded in the background when the app is first opened, and rendered clips are cached in
`backend/data/tts/cache/`. While the download is running, or if the backend cannot produce audio,
the browser's built-in voice is used instead.

**Choosing the voice.** Under Settings, "Interviewer's voice" offers Kokoro's most natural English
voices: Heart (the default), Bella, Nicole, and Sarah (American, female), Michael, Fenrir, and
Puck (American, male), Emma and Isabella (British, female), and George and Fable (British, male).
British voices speak with British pronunciation. All of them are in the same model files, so
choosing one downloads nothing more, and "Hear it" plays a sample. Without a choice, the
`TTS_VOICE` environment variable names the voice, which may be any Kokoro voice; a choice made
under Settings comes first.

### Feedback
After answering, "Get feedback" scores the attempt in two parts (0-100 each):
- **English**: grammar, vocabulary, and naturalness from the answer text, plus pronunciation,
  intonation, and stress from the audio. The audio scores need an LLM that accepts audio input
  (e.g. Gemini), and the answer audio is sent to that provider. With other models, Whisper's
  confidence in the words it heard is used as the pronunciation score instead.
- **Content**: relevance, structure, and specificity.

Written feedback is in the language picked under Settings ("Your language"), and so are the pages. On first visit it starts from the browser's language.

With an English level chosen under Settings (CEFR A2, B1, B2, or C1), the stronger answer and the
corrected sentences are written at that level or one step above (C1 stays at C1), so they are
sentences you can learn and say yourself; questions and follow-ups are worded for it too, while
what they ask and the difficulty you pick stay the same. The scores do not depend on the level, so
they stay comparable over time. Without a level, nothing is fitted.
See [Adding a language for the pages](#adding-a-language-for-the-pages).

### History
Every answer is saved with its transcript, scores, feedback, and a low-bitrate recording
(about 2 MB per minute) under `backend/data/`. The History page lists attempts by date and shows
how the scores changed against the previous attempt at the same question.

### Résumé and job postings
Upload a résumé (PDF, `.txt`, `.md`, or pasted text) and add job postings by link or pasted
text. For a link, the posting text is extracted from the page; pages that need a login or render
with JavaScript have to be pasted. Each posting has its own page with interview
questions generated for it at a chosen difficulty (easy, standard, or hard). A posting can use the
common résumé or its own (for applications tailored per company), plus an optional cover
letter. Follow-up questions and feedback for those questions take the posting and these
documents into account. Both are stored locally and their text is sent to the LLM for those requests.

### Recommending the app
"Recommend this app" under Settings copies a link to the app's page on
[sosmy.app](https://sosmy.app/interview/) in your language. The link carries `utm_` parameters that
tell the site's analytics the visit came from the app; nothing in it says who shared it, and
copying it sends nothing.

### Other SOS apps
Settings also shows the other apps of the series, in your language. The backend reads the list
and the icons from `https://sosmy.app/api/v1/apps/<locale>.json`, once per language until the app
is closed, so a new app appears without an update of this one. The request carries no cookies and
no identifier, only the app's name. Nothing is asked before a model is set up, and without a
connection the section is left out. The links carry the same kind of `utm_` parameters, with
`utm_campaign=app_list`.

## Run from source
You need [uv](https://docs.astral.sh/uv/) and Node.js. Run the backend and frontend in separate
terminals, then open http://localhost:5173.

```bash
# Backend (http://127.0.0.1:8000)
cd backend
uv run uvicorn app.main:app --reload

# Frontend (http://localhost:5173)
cd frontend
npm install
npm run dev
```

To set the model and API key from a file instead of the Settings page (handy with a fresh data
folder, or for trying another provider), copy `backend/.env.example` to `backend/.env`, fill it
in, and start the backend with `uv run --env-file .env uvicorn app.main:app --reload`. `.env` is
git-ignored; a model saved on the Settings page takes priority over it. (LiteLLM also loads
`backend/.env` by itself when the backend is started in `backend/`.)

### Desktop app
The desktop app is an Electron window that starts and stops the backend for you.

```bash
cd desktop
npm install
npm run dev    # run from this checkout, using backend/data
npm run dist   # build the installer for this system in desktop/release/ (the .dmg on a Mac)
```

`npm run dist` first downloads the uv release pinned in `desktop/scripts/fetch-uv.mjs` (checked
against its SHA-256) into `desktop/vendor/`, to bundle it into the app. Releases are built and
published by GitHub Actions when a version tag is pushed; see
[docs/git-workflow/versioning.md](docs/git-workflow/versioning.md).

On Linux it builds an AppImage and a Debian package for the processor of the machine it runs on
(x64 or arm64, next to the uv fetched for it); their files are named `sos-my-interview`, since Chromium's sandbox cannot start the app from a folder with spaces in its name
(`/opt/SOS My Interview`).

## Tests
```bash
cd backend && uv run pytest     # API and logic, against a temporary data folder
cd frontend && npm test         # unit tests (Vitest)
cd desktop && npm test          # unit tests (Vitest)
```

The backend tests never call a real LLM, Whisper, or Kokoro, and never reach the network. The
exception is three "live" tests that send real requests to a model and check the shape of its
replies; they run only when asked for, with a key in `backend/.env`:

```bash
cd backend && uv run --env-file .env pytest -m live
```
 Opening a pull
request into `main` runs all three suites, the live tests (with a key kept as a repository secret),
the frontend build, the desktop type check, and builds of the Windows installer and the Linux
packages (`.github/workflows/ci.yml`).

## Adding a language for the pages
The texts of the pages are in `frontend/src/i18n/`: `en.ts` has every text by a key, and a file for
each other language (`ko.ts`, `ja.ts`, `zh-Hans.ts`, ...) the same keys in that language. Every
language of `LANGUAGES` in `frontend/src/stores/settings.ts` has its file. All but English and Korean
were translated by AI and have not been checked by a native speaker.

1. Copy `ko.ts` to a file for the new language and translate the values. `{name}` is filled in and
   must be kept; a text may be written as `one | many` where the language tells them apart, and is
   worded to fit any number where it has more forms than two ("Attempts: {n}").
2. Add the language to `LANGUAGES` of `frontend/src/stores/settings.ts` if it is not there (with the
   tag its dates are written with), and list the file in `frontend/src/i18n/index.ts` under that name.
3. Run the tests. TypeScript refuses a file that lacks a key; `frontend/src/i18n/files.test.ts`
   checks each file for the names to fill in, and `index.test.ts` that every language of `LANGUAGES`
   has its pages.

A page must not contain a fixed text for the user: add a key to `en.ts` and every other language file,
and use `t('key')`. Messages of the backend's errors are in English for now.

## Structure
- `backend/` — FastAPI app. Everything it stores lives in `backend/data/` (git-ignored): the SQLite file `app.db`, `recordings/`, the `whisper/` speech-to-text model, and the `tts/` voice model and cache.
- `frontend/` — Vue 3 app; `src/i18n/` holds the texts of the pages in each language; `/api` requests are proxied to the backend by Vite. Once built (`npm run build`), the backend serves it too, so http://127.0.0.1:8000 alone runs the whole app.
- `desktop/` — Electron shell that starts the backend and shows the app in a window.

Built with FastAPI and SQLite (backend), Vue 3, TypeScript, Vite, Pinia, and Tailwind CSS + daisyUI
(frontend), and Electron (desktop).

## License
[MIT](LICENSE). Third-party work shipped in the built app — the libraries and the heading font, Bricolage
Grotesque (SIL Open Font License 1.1) — is credited in
[frontend/public/THIRD_PARTY_NOTICES.txt](frontend/public/THIRD_PARTY_NOTICES.txt), which is also served by the app at
`/THIRD_PARTY_NOTICES.txt`.
