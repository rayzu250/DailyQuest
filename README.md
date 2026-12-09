# DailyQuest

A kid-friendly visual novel built with **Ren'Py 8.5.3** that teaches task organization
through play. Includes a full ToDo system (tasks, subtasks, lists, deadlines,
calendar, themes, progress) with a pedagogical reward loop: completing a subtask
earns a random fruit with popup animation, guide celebration and sound.

## Requirements

- Ren'Py 8.5.3 SDK, bundled locally at `renpy-8.5.3-sdk/` (untracked in git).
- Windows + VS Code (workspace tasks configured).

## Branches and publication

Repository: <https://github.com/rayzu250/DailyQuest> — exactly one public branch.

- `General` is the published branch. Anything that must reach the public
  download is committed here and pushed with `git push origin General`.
- `Rayzu` is a personal branch that only lives on the local machine:
  no remote, and never pushed by hand. Its private work (the Commander theme,
  the `rayzu` profile, the video briefs) stays there on purpose: never port it
  to `General`, not even as an "improvement".
- A `pre-push` hook only allows `refs/heads/General`, so a stray
  `git push --all` aborts instead of leaking private work. Install it on a
  new clone with `Copy-Item tools\pre-push .git\hooks\pre-push`
  (PowerShell) or `cp tools/pre-push .git/hooks/pre-push` (sh).

## Translations

- The game's own language is Spanish. The navigable UI (menu drawer, page
  headers, task filters, first-level settings and the delete/close-series
  actions) is wrapped with `_(...)` and translated to English in
  `game/i18n.rpy`.
- User-generated content — task titles, list names, guide messages —
  stays in the language it was written in.
- To extend a translation: wrap the string with `_(...)` in its screen,
  then add an `old`/`new` pair to `game/i18n.rpy`. The language switch
  lives in Options; the choice persists across restarts.

## What's new in 1.12

- Reminder failures now name the exact bridge step that failed (native bridge,
  aviso theme, sync or reschedule) next to the cause, in Options and in the log.
- The no-bridge status line also names the cause instead of a generic message.

## What's new in 1.11

- The startup notice looks for its own art under `images/avisos/`. The old
  folder name belonged to the private theme and never existed here.
- Closing a repeating chain now says "Serie terminada: N tareas cerradas"
  instead of "eliminadas": closing a series is not losing work.

## What's new in 1.10

- The startup notice no longer points at a missing image: it falls back to the
  active theme's guide, so the screen renders clean on every theme.
- The overdue notice names the guide of the theme instead of a private
  character, so no personal-theme copy reaches the public build.
- Singular forms: "1 tarea" instead of "1 tareas" in both startup notices.
- The reminders status names the failure type ("sin puente nativo", "sin permiso")
  instead of a generic "check the installation".

## What's new in 1.9

- The mission picker only offers worlds that belong to the active profile, so
  a task cannot be sent to a world from another stage.
- The guide's name comes from the theme and falls back to "Guía", which lets
  a themed world rename the mascot without touching the screen.
- Choosing a crew member validates the index against the world's own crew list;
  a world with a different number of crew never keeps an invalid selection.

## What's new in 1.8

- The profile options are labelled "Perfil de uso" (usage profile) instead of
  "Etapa escolar", which is what they actually control.
- Expedition access follows the profile's features instead of a hardcoded
  stage name, so a future profile can enable missions without touching the
  gating logic. Behavior is unchanged for primaria and secundaria.

## What's new in 1.7

- The calendar marks today with an amber ring even when the day is selected
  or already has tasks, so "today" never disappears under a highlight.
- The lists screen shows the furthest deadline of each list ("Fecha fin"),
  ignoring completed tasks and using the same source as the next deadline.
- Mission cards in the world hub show which list the task belongs to.

## What's new in 1.6

- Android reminders ship inside the APK again. The 1.5 build left the native
  extension out, so no scheduled task could ring; this release recompiles it and
  the build now refuses to package an APK without the reminder classes.

## What's new in 1.5

- Recurring tasks can change their rule after creation: the task detail
  screen offers "Cambiar repetición", and the change applies to the next
  copy while the copies already created keep their own rule.
- The task form and the recurrence editor share the same screen, so the
  weekly/monthly/day pickers and the optional time behave the same when
  creating and when editing.

## What's new in 1.3

- Task and step names accept up to 120 characters, and steps can be
  renamed from the task detail screen.
- The project plan and reflection screen gains a notes field
  (up to 500 characters), also shown in the library room.
- The rest room adds a custom pomodoro (blocks, work and break minutes;
  4 / 25 / 5 by default) next to the quick 5 / 10 / 15 minute pauses.
- A startup reminder appears once a day: a friendly notice when tasks
  are due today and a spinning-up Commander notice for overdue tasks.

## Commands

- Run the game: `Ctrl+Shift+B` (task `Ren'Py: Run`), or F5 with `game/` open.
- Lint: task `Ren'Py: Lint`, or CLI `renpy-8.5.3-sdk/renpy.exe . lint`.
- Force recompile: task `Ren'Py: Force Recompile`.
- Clear persistent data: task `Ren'Py: Delete Persistent`.
- Run `Ren'Py: Lint` before committing; fix all errors and relevant warnings.
- All suites: `powershell -ExecutionPolicy Bypass -File tests\run-all.ps1 -SdkDir <sdk>`.
  It tests the current project with an isolated save directory and always
  regenerates the screenshot baselines, so a visual change does not look like a
  failure. Pass `-ProjectDir` to test a copy instead.
- Android release: `python tools/configure_android_reminders.py --sdk <sdk> --check`,
  then `python tools/build_android.py --sdk <sdk>` with `JAVA_HOME` on a JDK 21.
  The build cancels if the reminder extension is missing.
- Upload: `butler push dist\<apk> rayzu250/daily-quest:android --userversion <version>`.

## Structure

La reorganización actual separa `game/core/` (estado, tareas, fechas,
recurrencia y guardado) de `game/ui/` (navegación, editor de texto,
formularios, listas, calendario y progreso). Los archivos `todo_data.rpy`
y `todo_screens.rpy` quedan como indicadores de esta migración;
`todo_system.rpy` conserva etiquetas para partidas antiguas.
Consultar `docs/VALIDACION_CAMBIOS.md` para probar esta versión.
Los horarios y avisos del teléfono se documentan en `docs/RECORDATORIOS_ANDROID.md`;
su compilación requiere preparar las plantillas del SDK como indica ese documento.

- `game/script.rpy` — story flow, guide sprite, ATL transforms (`guia_center`,
  `reward_pop_up`, `guia_happy_bounce`, `guia_reward_bounce`).
- `game/core/` — data model and helpers (tasks, subtasks with per-subtask
  `deadline`/`fruit`, task-level `recurrence` rules with daily/weekly/monthly
  cycles where completing spawns the next dated copy, lists, calendar dates,
  migrations for old saves).
- `game/ui/` — ToDo screens and styles, plus the `reward_popup`
  reward screen and the collapsible list dropdown.
- `game/screens.rpy`, `game/gui.rpy`, `game/options.rpy` — Ren'Py defaults,
  enlarged for the 1080x1920 portrait layout.
- `game/images/fruits/` — reward icons (`apple`, `banana`, `coconut`, `grapes`,
  `strawberry`, `watermelon`).
- `game/images/guias/` — guide sprite. `game/audio/` — music and SFX.

## Code conventions

- Indentation: 4 spaces, no tabs. Sources must be UTF-8 (mandatory on Ren'Py 8.x).
- Symbol names (labels, characters, variables, image tags, screen names) in English.
- `.rpy` organization: `define`/`init` blocks first, then labels, then screens/styles.
- Declare each character once with `define`.
- Functional comments inside the code: Spanish. In-game dialogue and copy: Spanish.
- Screen language: wrap any expression that contains a comma in parentheses, or move it
  into a function. `text D.get("a", "b") size 28` does not fail lint, but the comma
  ends the statement's property parsing, the screen never draws, and a test hangs
  until its timeout. `text quest_guide_name()` is the safe form.

## Audio

- Format: Ogg Vorbis (`.ogg`) for all music/SFX under `game/audio/`.
- Convert `.mp3` to `.ogg` (ffmpeg not on PATH by default, use `imageio-ffmpeg`):
  `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`
  to locate the binary, then
  `& "<ffmpeg-exe>" -y -i "<input>.mp3" -c:a libvorbis -q:a 5 "<output>.ogg"`.
- If `imageio-ffmpeg` is missing: `pip install imageio-ffmpeg`.
- Verify the `.ogg` exists before deleting the source `.mp3`.

## Workflow

- Semantic commit messages (`feat:`, `fix:`, `docs:`, `refactor:`, ...).
- Feature branches only; never push directly to main.
