# Vamos (formerly Frase) – progress log

Notes for continuing this work later (for you or for Claude).

## 1.3.8 (2026-12-02): tapped words looked up in their sentence, Spanish dictation – web app only
User: "some words lead to the wrong meaning. e.g., "quiero que te sientes" lead to sentir instead of sentarse … also, when
dictating (keyboard) please choose automatically the spanish language".
- Cause: a tapped word was looked up on its own, accents ignored, first dictionary row first (sientes = sentir present or
  sentar subjunctive; esta → estar; sé → se; molestó → molesto; cambió → cambio; se sienta → sentir; fui → ser …).
- app.js `fcReadings(e, word)`: every way a word is a form of an entry, forms with the same accents first (fcFormNote uses
  it, so molestó says "preterite", not "present · yo"). `fcLookupIn(text, n, sid)`: the entries of word n of a sentence,
  ranked by the sentence: same accents, the headword itself (closed words strongly), after an article/determiner a noun,
  after me/te/se/nos/os/le/les/lo, no, que or a subject pronoun a verb form, subjunctive only after que/ojalá/no,
  participle only after haber, tú/vosotros imperative at the start of a clause, a verb before an infinitive (olvido apagar),
  fui a → ir, sus/tus/mis → su/tu/mi. `LOOKUP_FIX` = the built-in sentences the rules still get wrong (vino, sé, traje,
  media). wordsHTML(text, sid) gives each word data-n/data-s; the sheet's "→ sentar · present subjunctive · tú" is the
  reading that fits. All 1,162 ambiguous words of the 673 sentences checked by hand (Playwright list).
- Dictation: the iPhone keyboard's microphone uses the keyboard's language and a web page cannot set it (lang="es" on the
  field is ignored). The answer field has its own microphone now (end of the accent row, `#mic`, `dictStart`):
  webkitSpeechRecognition in es-MX (es-ES with the Spain voice), interim results, added after what is written. Shown only
  where the browser has speech recognition; needs Siri & Dictation on. Not yet tried on the iPhone itself.
- VERSION 1.3.8 (main had a 1.3.7 of its own: 5 or 10 sentences); sw.js VERSION by hand.
## 1.3.7 (2026-12-01): 5 or 10 sentences per session – web app only
User: "can you change the sentences practice option? instead of 10, offer 5 or 10 sentences".
- app.js: `SESSION_SIZES = [5, 10]`, `sessionSize()` = `state.size` (5 or 10), else `SESSION_SIZE` (10). Kept in the progress
  like `state.fc.front` (backups carry it; `parseState` keeps only 5 or 10; an app without it ignores the field and uses 10).
  `pickSession` uses it for every kind of session (Start, Review only, New only, Failed, Starred, a topic, Practice anyway).
  Mixed sessions of 5: `Math.ceil(n / 2)` due sentences at least (3 due + 2 new), n / 2 = 2.5 would have made sessions of 4.
  The backup reminder still counts 10 answers (`SESSION_SIZE`) before the first reminder.
- Practice screen: the *Sentence practice* banner shows "中文 → Español" and, on its right, a 5 / 10 switch (`.size-pick` >
  `.seg`, `data-act="size"`, role radiogroup) with "per session" under it (was "· 10 per session" in the small line).
- VERSION 1.3.7 in app.js; sw.js VERSION by hand (sha1 of the files). README: a line about the switch.
- Tests (Playwright, iPhone 14 Pro size, file://): default 10; tap 5 → saved in the progress, a mixed session has 5 (1/5);
  kept after a reload; back to 10; dark and light theme.

## 1.3.6 (2026-11-30): 10,506 words in the dictionary, a recording for every word – web app only
User: "I feel that the cards database is rather limited. can you extend it to cover a more considerable amount of words?
basic words like sarten I couldn't find".
- Why sartén was missing: 1.1 took the most common lemmas of the subtitle frequency list (rows up to about 6,200). Words of
  the kitchen, the house, the body … rank lower there (sartén 7,413, fregadero 11,050, enchufe 12,907, cordero 14,411).
- +5,359 words (5,147 → 10,506: 3,085 nouns, 1,225 adjectives, 895 verbs, 142 adverbs, 7 numbers, 4 interjections, 1 conj):
  - `tools/themes.txt`: about 1,400 everyday words by theme (kitchen, food, house, cleaning, tools, body, health, clothes,
    family, jobs, city and shops, transport, travel, nature, weather, plants, animals, school and office, technology,
    sports, music, colours and shapes, feelings, nationalities, everyday verbs). The 819 the dictionary lacked were added.
  - the frequency list rows 6,000–14,000 not in the dictionary yet, without names, English words, vulgar words, Greek
    letters, diminutives and superlatives, and adjectives that are only the participle of a verb already there.
- Meanings in Chinese written in 19 batches: `tools/words/b01.txt` … `b19.txt`, one word per line,
  `word | pos[:info] | meaning / meaning` (info only to override Wiktionary: `n:f`, `n:m`, `n:f;m`). Regional notes as in
  1.1 (拉美, 西班牙, 墨西哥 …).
- `tools/add_words.py SPANISH_DATA VERBECC_DIR [--show] [--fem] [--write]` makes the rows in dict.js's format without the
  Android project's build_dict.py: gender, feminine (`m;f=bióloga`) and irregular plurals (`pl=`) from Wiktionary
  (doozan/spanish_data `es-en.data`, `es_allforms.csv`), adjective `f=` only where app.js would guess the feminine wrong
  (`f=común`), forms from `es_allforms.csv`. New rows are inserted by frequency rank; old rows stay as they were. Words
  already in dict.js are skipped, so more files can be added later.
- Verbs: `tools/conj.py` = verbecc 2.1.0's XML templates (the unpacked wheel; its ML part isn't needed) in dict.js's
  format, reflexive headwords too (me peino …, péinate, peinándose). It matches 1,079 of the 1,096 tables of 1.1 exactly
  (the rest: haber's "ha (hay)", nevar & co. with 3rd person only, pasar/suceder/resultar, ML-guessed ones). Every new
  table is checked against Wiktionary's forms of the verb; wrong templates are fixed in conj.py (TEMPLATE, CHANGE, FIX:
  esparcir, ingerir, retorcer, tronar, helar, abolir, acontecer, entrever, rehacer, degollar, participles of omitir,
  incurrir, recubrir, comprimir …). Unknown verbs get regular endings by their ending (-uar like actuar, -zar, -car …).
- Old rows fixed (12): the imperative tú of the compounds of tener, venir and ver had no accent (deten → detén, obtén,
  mantén, sostén, contén, retén, entretén, intervén, convén, prevén, provén; prever: prevés, prevé, preví, previó).
- app.js: `FC_EL` + alga, arca, aria, aura, asta (el alga); search: a word form that is the start of its own word keeps its
  label (detén showed detener without "imperative · tú", because detener starts with "deten"); counts and About: 10,500
  words, credits mention Wiktionary; VERSION 1.3.6. sw.js VERSION by hand. README: 10,500 words, tools/.
- dict.js 720 KB → 1.46 MB (loaded at the first search in Cards; precached by sw.js).
- Recordings for every word that has no native one (the 5,359 new words and 613 old ones, 5,972 in all), read by the Piper
  voice of the sentences (es_MX "claude" high, length_scale 1.08): `tools/say_words.py VOICE.onnx` (piper-tts 1.8.0 in a
  virtualenv, ffmpeg). Files `data/words/p<n>.m4a`, AAC 24 kbit/s 22.05 kHz mono (32 kbit/s would have been 27 MB instead
  of 22 MB), silence trimmed to 60 ms before / 120 ms after, metadata stripped. words.js maps them as `"word": "p<n>"`
  after the Lingua Libre numbers, so app.js plays them and "Offline recordings" downloads them with no code change
  (about 53 MB in all now, was 31 MB). English loanwords are read from a Spanish respelling (RESPELL: jeans → yins,
  wifi → uaifai, parking → párquin …). The Android app has no p<n>.ogg: it keeps using its voice for those words.
  About: "Computer voice" credit covers these words; cards written by hand and own sentences still use the phone's voice.
- Tests (Playwright, iPhone 14 Pro size): sartén / sarten / sartenes / 平底锅 / 洗碗机 / friego (fregar · present · yo) /
  péinate (peinar · imperative · tú + te) / detén / prevé / tengo / come / casa; entry sheets (la sartén · las sartenes,
  the tables of fregar); search offline with the service worker; every new row checked (Chinese meanings, a gender for
  every noun, 7 complete tenses for every verb).
## 1.3.5 (2026-11-30): things that follow the finger, smoother motion – web app only
User: "can you improve the animations of the app? eg, when I want to move up or down the box with the word meaning (in flash
card studying), it doesn't move, only responds when I touch the screen. what I mean is that features that require sliding your
finger actually don't do anything, just touching works". Cause: nothing listened to drags (taps only), and the back of a card
was usually exactly as tall as its box (scrollHeight = clientHeight), so a slide had nothing to scroll.
- app.js "things that follow the finger": one set of document touch listeners (touchmove non-passive) + mouse. The direction
  is decided after 6 px; a drag the browser would use (up/down with more to scroll) stays native, the rest is taken over
  (preventDefault on a cancelable touchmove). `rubber()` = the iPhone's stretch at an end. A click right after a drag is ignored.
  - Flash cards: the card is a card now (`.fc-stage` > `#fc-card.fc-card.front|back` > `.fc-scroll`, which scrolls,
    `touch-action: pan-y`). Front: tap the card / swipe up / Show answer / Space = `fcReveal` (turns over: `flip-out`, then
    the back with `flip`). Back: sideways follows the finger (tilt, green "Remember" / red "Forgot" stamp and border via
    `--p`); past 30 % of the width or a flick = `fcFling` (flies off, then `fcAnswer`), otherwise springs back. The buttons
    and ←/→ fly it off too. Up/down: scrolls, stretches at the ends (also on a short card). `FC.busy` while it flies/turns
    (a double tap counts once), `FC.anim` = 'enter' / 'flip' for the next render only. The days + Forgot / Remember panel
    `.fc-foot` is under the card now (was fixed over it). The same card drawn again (star, dictionary loaded) keeps its scroll.
    First two answers shown: toast "Tip: swipe the card → Remember, ← Forgot" (`vamos-swipe-tip`, done once swiped); toasts
    are at the top during flash cards.
  - Sheets: pull down (anywhere, when scrolled to the top) to close; the dimming (`.backdrop::before`, `--dim`) follows.
    `closeSheet` lets the sheet slide away (`sheetLeave`: moved out of #sheet-root without ids/actions, removed after 300 ms;
    `openSheet` removes it at once). Sheets open with a full slide up.
  - Sentence result: has a grip; pull it down = `.peek` (only its head shows, the sentence and the answer are seen behind);
    tap it or pull it up to bring it back.
- Motion: tabs/session/summary come in (`viewIn`, `.view-in`; the sentence session only fades – no movement around the
  answer field), the tab icon pops, the next sentence slides in, the progress bar grows, the summary ring fills
  (`@property --pct`) and its rows come one by one, buttons give way under the finger. All off with Reduce Motion (`MOTION`).
- Tests (Playwright, iPhone 14 Pro size, real touch events through CDP): front drag/spring back, swipe up, tap to turn,
  stamp, spring back, stretch on a short card, swipe right/left answer, buttons (double tap once), long card scrolls natively
  and keeps its scroll, sheet pull (small: stays, big: closes), backdrop tap, result peek/tap/pull up, next sentence, tab
  motion, Chinese-first card, keyboard, summary, light theme, Reduce Motion. Not yet tried on the iPhone itself.
- Version 1.3.5 in app.js; sw.js VERSION by hand (sha1 of the files).

## 1.3.4 (2026-11-26): flash cards come back after the days you choose – web app only
User (with Juzi's PROGRESS/README for reference): "for the flashcards study, also add days counter before showing the card
again. same as for sentences, suggest the next default number of days after a correct answer. for new cards start with 1,
then go 2, 4, 8, 16, 32, 64, 96". Same design as Juzi Online 2.12/2.13, ported to Vamos's app.js (Vamos came from Juzi 2.10).
- `FC_INTERVALS = [1, 2, 4, 8, 16, 32, 64, 96]`. `nextInterval(run, prev, ok, wrong, ladder)` is shared: sentences
  `suggestInterval` = `(c.run, c.ivl, ok, 1, [5 10 15 20 30 60 90])` (unchanged results); cards `fcSuggest` =
  `(k.run, k.ivl, true, 1, FC_INTERVALS)`, or 1 when the card was forgotten earlier in this session. Right every time:
  1 2 4 8 16 32 64 96 96; a longer interval chosen by hand is kept (16 → 32 next).
- Back of a card: floating panel `.fc-foot` = "Show again in … days – when you tap Remember", 8 buttons (`fc-ivl`, choice
  in `FC.sess.pick`, set by `fc-show`), Forgot / Remember. Remember: `k.ivl` = days, `k.due` = today + days, `k.run` +1 (0 if
  forgotten earlier in the session). Forgot (first answer): due tomorrow, ivl 1, run 0 (in case the session is left), and
  the card comes back in the session as before. `fcParse` keeps `due`, `ivl`, `run` (backups).
- Study = due cards only (no `due` = never studied = due); `fcStart(true)` = all. Tab head "N starred words · d due" /
  "· next in X days", button "Study d" / "Study all n" (ghost when none due). Nothing due → sheet "All caught up 🎉" with
  "Study all n" (`fc-study-all`). Summary rows and the card sheet say "due today" / "again tomorrow" / "again in N days".
- Tests: Playwright with a fake clock (iPhone 14 Pro size): 3 cards starred → 3 due; 1 suggested; 8 buttons; 8 by hand;
  forgotten card comes back with 1; summary; All caught up; next in 1 day; two days later 2 due, both suggest 2;
  the ladders checked with the function itself. Light theme: `.fc-foot` styled like `.fc-judge`.

## 1.3.3 (2026-11-25): "Download all recordings" for offline use – web app only
User: "Optional 'Download all recordings' button in Preferences: about 30 MB, so every word and sentence works offline".
- Preferences → Offline recordings (sheet `rec`): Download / Stop / Download the rest / Remove, progress bar, the line in
  Preferences says how far it is. Saves the 5,207 recordings (4,534 words + 673 sentences, about 30 MB; 9 s on a fast
  connection) into the cache `vamos-rec-v1`, 6 downloads at a time; resumes where it stopped (only missing files).
  `navigator.storage.persist()` asked again. localStorage `vamos-rec` = `{done: true}` once all are saved.
- Only when all are saved the app asks for recordings with `?off=1` (`recUrl`), and sw.js answers those from
  `vamos-rec-v1`, cut to the byte range Safari asks for (`part()`: 206 + Content-Range; suffix and open ranges too). A file
  that is not there goes to the network. Without `?off=1` nothing changes from 1.3.2 (no risk for those who don't download).
  The activate step keeps `vamos-rec-v1` when the app updates.
- At the start (after 1.5 s) the app checks the saved copy against the list: files missing (the iPhone removed the data,
  or new recordings) → `done` dropped, the sheet offers "Download the rest".
- Tests (Playwright, service worker on): download of all 5,207 from a local server, offline answers for bytes=0-1 /
  bytes=2- / whole file, offline start, `?off=1` only after the download, Remove. Not yet tried on the iPhone itself.

## 1.3.2 (2026-11-25): recordings heard in silent mode, DeepSeek compares with the closest answer – web app only
User: "the audio doesn't play in my iphone 14 pro". Cause found with sound-test.html: the phone was in silent mode, and the
iPhone's voice (speechSynthesis) always follows the silent switch, whatever the page does (1.3.1's trick did not help).
"is there a way to still play sound in silent mode?" → chosen: "Both: human recordings for words, Piper for sentences",
voice A (es_MX "claude"). Then: "make deepseek compare the users answer to the 'closest answer'". **Confirmed working on the
iPhone 14 Pro, in silent mode too.**
- Where the web app lives: github.com/alonso771/vamos = the dist/ios-web files at the root, GitHub Pages from `main`
  (https://alonso771.github.io/vamos/). The user allowed Claude to push straight to `main` (no pull requests needed).
  That repo has no tools/ and no Android source: 1.3.1/1.3.2 were made there, see "Open points".
- HTML audio plays in silent mode on the iPhone, speechSynthesis doesn't. So the web app plays files:
  - Words: `data/words/<n>.m4a` = the Ogg files of word-audio.zip converted with ffmpeg (`-c:a aac -b:a 32k -ar 24000 -ac 1
    -movflags +faststart`, 21 MB). `data/words.js` and `licenses/lingualibre.txt` taken from Vamos-1.3.apk (assets/www);
    the licence header says the web app has the same files as AAC. On the web, words.js is loaded at the start, so the
    recording starts inside the tap (Safari needs that).
  - Sentences: `data/say/<id>.m4a`, the 673 `s.es` read by Piper 1.8.0 (`pip install piper-tts`), voice
    es_MX-claude-high (huggingface.co/rhasspy/piper-voices; dataset HirCoir/Piper-TTS-Spanish, Apache 2.0),
    `length_scale` 1.08, silence trimmed + 60 ms lead, AAC 32k 22.05 kHz (8.6 MB). Also tried: es_MX-ald-medium,
    es_AR-daniela-high (CC BY-SA). Only the app's own sentences have files; own sentences and edited ones use the voice.
  - web.js: `window.AUDIO_EXT = 'm4a'` and `window.SAY_AUDIO = { dir, ext, credit }` (replaces WORD_AUDIO_OFF).
    app.js: `speak(text)` → `sayClip(text)` (built-in `s.es` → id) → `fcPlay`; no file / load error → `speakVoice` (the
    phone's voice). `fcPlay` sets `navigator.audioSession.type = 'playback'` on the iPhone. `SAY_CREDIT` in About.
- sw.js: recordings (.m4a/.ogg/.mp3) bypass the service worker (Safari asks for byte ranges; they are not kept offline:
  without internet a word or sentence never played before falls back to the voice). Pages other than ./ and index.html
  (sound-test.html) come from the network (before, every page of the site was answered with the app). `data/words.js`
  is precached. VERSION was set by hand (sha1 of the files), as tools/build_web.py isn't in that repo.
- DeepSeek (`aiPrompt`): "最接近的正确答案" = `res.closest` (what the result panel shows as "Closest correct answer"),
  "标准答案（仅供参考）" = `s.es` when different, other accepted answers leave both out; the system prompt asks to keep the
  learner's wording and not to push the model answer.
- `sound-test.html` (in the web repo): plays sound 7 ways (beep, plain voice, English, chosen voice, playback + silent
  clip, playback only, beep + voice) and logs events, voices and audioSession, with "Copy results". For future sound bugs.
- Tests: quick Playwright checks only (iPhone 14 Pro emulation, stand-ins for speechSynthesis and DeepSeek): words and
  sentences play their files, missing file → voice, own sentence → voice, words.js loaded at start, DeepSeek message,
  offline start, sound-test.html opens with the service worker in place.

## 1.3.1 (2026-11-25): light/dark mode, iPhone voice fixes – web app only
- Preferences → Appearance: Dark (default) / Light / Auto (follows the phone). localStorage `vamos-theme` (not in the
  progress or the backup). `html.light` block at the end of styles.css (variables + every hard-coded colour); `--track`
  variable (progress bar, summary ring); an inline script in index.html sets the class before the CSS loads; meta
  theme-color / color-scheme follow. web.css: a purple band behind the status bar in light mode (black-translucent keeps
  the iPhone's status bar text white).
- speechSynthesis on the iPhone: the utterance is kept in a variable, a paused synth is resumed, a voice that hasn't
  started after 2.5 s (or fails) is retried with the language only, then a "No sound?" hint; cancelled when the app is
  hidden; `audioSession = 'playback'` + a looping silent WAV while speaking (did not beat the silent switch, see 1.3.2).
- Version 1.3.1 in app.js; sw.js VERSION by hand.

## 1.3 (2026-11-25): iPhone web app, easier backups – Vamos-1.3.apk (code 4) + dist/ios-web
User: "Do this port to iOS – Web app added to the Home Screen … host the app's web files (GitHub Pages) … Prepare files that
can be uploaded to github to run the app on ios 26 (iphone 14 pro). Make backup easy and more intuitive. Aim to use deepseek
as the default model for questions." Then: "for audio, maybe consider playing using own phone words sound if it's easier".
- Web app = the same web/ files + ios/ overlay, assembled by tools/build_web.py (see README "iPhone"). app.js knows where it runs:
  `WEB = !window.AndroidBridge`, `IOS` (UA iPhone/iPad, or MacIntel with touch), `standalone()` (navigator.standalone /
  display-mode). online.js already made FraseBridge without the Java shell (only the DeepSeek part works there).
- DeepSeek from GitHub Pages: checked in a real browser that api.deepseek.com answers a cross-origin request from
  https://pages.github.com (readable 401 → CORS allowed), so no proxy. Default model deepseek-flash (deepseek-v4-pro to choose).
  The set-up sheet in the web app links to platform.deepseek.com/api_keys with 3 steps; the key field is a text field with
  -webkit-text-security (no "save password?" of the iPhone).
- Voice (web): speechSynthesis with the best Spanish voice (voiceScore: region for the chosen variety, Premium/Enhanced +,
  Eloquence/novelty voices only as a last resort); u.voice is set (iOS 26 no longer follows the voice chosen in Settings for
  "es" alone); cancel only while speaking (Safari can drop the next utterance after cancel()); "interrupted" is not a failure;
  navigator.audioSession.type = 'playback' (silent switch). Words: WORD_AUDIO_OFF (web.js) → fcWordAudio gives null at once,
  so the voice starts inside the tap (Safari needs that). No .ogg in the web build.
- Backups (both builds): Backup sheet (status, Save, Restore, what is inside, reminder switch), first item in Preferences.
  `vamos-backup-info` in localStorage (not in the progress): at, print (hash of the progress with sorted keys), answered,
  remind, later. Due: changed since the backup, reminders on, no Drive file linked, not snoozed, and (never saved and ≥ 10
  answers or ≥ 10 cards) or (≥ 7 days or ≥ 100 answers since). Exported JSON gets savedAt and device. Web save: navigator.share
  ({ files }) only (a title or text would be saved as extra files by "Save to Files"); AbortError → "Not saved"; no share →
  download. Android: Native.saveFile, __fileSaved(ok) records it. Restore: a picker input kept in the page (Safari), the
  confirm sheet compares the backup with the phone (date from savedAt / sync.at / file date) and warns when the backup has
  fewer answers. A new empty app offers "Have a Vamos backup?".
- iPhone details: viewport-fit=cover + black-translucent status bar; web.css pads #app and the fixed parts with
  env(safe-area-inset-*); web.js fits #app to visualViewport while the keyboard is open (html.kb, --vvh, --vvt; the iPhone
  keeps the layout height), hides the tab bar then; text fields ≥ 16 px (no zoom); the answer field is focused inside the tap
  on the iPhone (the keyboard opens only then). sw.js: precache with cache:'reload', cache-first, old caches deleted; web.js
  reloads to an update only when the app is idle (Practice/tabs, no sheet) and checks for one hourly when the app comes back.
- Tests: web_test.js 55 checks (new); ui_test.js 61, ui_test_more.js 22, checker 1,987.

## 1.2 (2026-11-24): "Chinese meaning first" fixed, cat-in-boots icon – Vamos-1.2.apk (code 3)
- User: "the 'chinese meaning' option in the flash cards doesn't do anything". The choice only changed the front of the cards in a
  study session; in the Cards tab nothing changed but the chip. Now the starred list follows it (the Chinese meaning is shown and
  the Spanish word blurred until "Tap to unblur"), a toast says what changed, and the choice is kept in the progress
  (`state.fc.front`, saved through the Java shell; 1.0/1.1 used localStorage only, still read once for the old choice).
  A card that shows the Chinese first no longer gives the answer away: the part of speech is shown without forms (`fcPosHint`,
  not "feminine: amiga") and the word is hidden inside its own meanings ("tener que 必须" → "～ que 必须", `fcMaskWord`).
- Icon: user asked for "something related to el gato con botas". It's an original drawing of the fairy-tale cat (Perrault), not
  the cat from the films: a cream cat with a purple hat, a gold feather and brown boots, on the warm gradient.
  Source `tools/icon.svg`, rendered by `tools/make_icon.py` (rsvg-convert) into res/mipmap-*/ic_fg.png. Checked against the
  visible circle (radius 144 of 432) and squircle masks. The same cat (without its shadow) is in the tile next to the name
  (`LOGO` in app.js).
- Tests: ui_test.js 57 checks (card front: list, toast, kept in the progress and after a restart, nothing Spanish on the
  Chinese front), ui_test_more.js 22, checker 1,987.

## 1.1 (2026-11-24): 5,147 words, new name "Vamos" – Vamos-1.1.apk (code 2)
User: extend the dictionary ("you think that 2652 words is enough?" → about 5,000) and "change the name to something more catchy".
- Name: Vamos ("let's go"); launcher label "Vamos 西语" (like "Juzi 句子"). Only the visible name changed: package
  com.studytools.frase, the Java package, `window.FraseBridge` and the storage keys (frase-state-v1, frase-ai, frase-voice,
  `app: "frase"` in the progress) stay, so 1.1 installs over Frase 1.0 and old backups still restore. New file names:
  vamos-backup-<date>.json, vamos-progress.json (Drive; a file linked before keeps working).
- Dictionary: +2,495 words = the next most common lemmas of the frequency list (work list: rows up to about 6,200), without names,
  English words, letters, vulgar words, feminine/possessive forms (buena, mía) and bare participles of verbs already in the
  dictionary. Meanings written in batches and checked (format, genders, duplicates). 1,096 verbs with conjugations; reflexive
  headwords where the verb is used so (comportarse, suicidarse, divorciarse, graduarse…).
- Plurals and genders: llana words in -en/-on get the accent (joven → jóvenes, examen → exámenes, imagen → imágenes); país →
  países (hiatus); irregular plurals in the info field (`m;pl=regímenes`, carácter → caracteres); invariable adjectives via
  `f=same` (mejor, peor, mayor, menor, superior, inferior, interior, exterior, anterior, posterior, marrón); "f;m"/"m;f" =
  both genders with different meanings (la editorial / el editorial, el corte / la corte). Same rules in app.js and build_dict.py.
- Recordings: 4,534 of the 5,147 words (88%), 23 Lingua Libre speakers. They were all in the download made for 1.0, so no new
  download was needed. word-audio.zip is now 9.9 MB, and dict.js is 719 KB.

## 1.0 (2026-11-24): first version – Frase-1.0.apk (code 1, 5.5 MB)
User's request: a copy of Juzi Online for learning Spanish, for Chinese speakers, with a new name. Show the Chinese sentence and
have the learner write it in Spanish, with several accepted Spanish answers per sentence. DeepSeek only, and it explains wrong
answers in Chinese. Real recordings of Spanish words for the flash cards. Menus and buttons in English; everything else in Chinese.
Main Spanish: Latin American, chosen by the user (Spain forms accepted, Spain voice available).

- **Not yet tested on a phone.** Tested in Chrome (puppeteer) with strict stand-ins for the Java bridge and for DeepSeek:
  `tools/ui_test.js` (51 checks) and `tools/ui_test_more.js` (22 checks, 360 px screen), plus `tools/test_check.js` (1,987 checks).
- Package `com.studytools.frase`, same signing key as the Juzi apps (keystore/release.jks, alias sentencepractice).
  One flavour only. INTERNET permission (DeepSeek only); TTS_SERVICE query; backup rules leave out `app_webview`
  (the API key) and `sync.xml`.
- Java (`src/com/studytools/frase/`): Juzi's MainActivity without the model runner (no Llm/EngineRunner/EngineSession).
  Spanish TTS: `ttsSetVoice("es-US"|"es-ES")`. Latin America tries es-US (Google's Latin American voice), then es-MX, es-419
  and any es. Spain tries es-ES, then any es. Rate 0.9. Up to 400 characters, so whole sentences can be read. If there's no
  voice, `__ttsFailed` → a toast explaining how to add one. `Sync.available()` returns true (Drive backup file on; it was
  meant for Juzi AI only).
- `web/online.js` (now a source file, no longer generated): `window.FraseBridge` passes the 16 Java methods on
  (`tools/check_bridge.py` compares with MainActivity) and adds DeepSeek: key + model in localStorage `frase-ai`. Models
  deepseek-flash (default) and deepseek-v4-pro, streaming, `thinking: disabled`. The page sends JSON messages: the system
  prompt in Chinese asks for 2–4 short points, ≤150 汉字, and ends "必须用中文回答".
- `web/app.js`: one file (was written in 3 parts). Prompt = `s.zh`, answer = `s.es`, `Check.evaluate`. Result panel: your
  answer with the wrong words marked, the closest accepted answer, the correct answer (words can be tapped → dictionary sheet),
  "Also accepted" with the patterns shown as a / b and (…), Listen (TTS), Ask DeepSeek, I was right, interval. Accent keys under
  the answer and in the "accepted answer" sheet (`accentBar` / `accentInsert`). State key `frase-state-v1`, `app: "frase"`:
  backups without it, such as Juzi's, are refused.
- `web/check.js`: the Spanish checker (see its header). Pronouns: yo always dropped; tú/nosotros/vosotros dropped unless after a
  preposition; él/ella/usted/ellos/ellas/ustedes may be left out by the learner. Numbers in words = digits (up to 9,999; times
  8:30 / 8.30 / ocho y media). Accent-only differences are accepted with `accent: true` and marks. Regional words through RULES
  (acá/aquí, ahorita/ahora…). Caps: 3,000 expansions per pattern, 9,000 per sentence (largest sentence: 4,801).
- Flash cards: `web/data/dict.js` (2,652 words, frequency order; 584 verbs with 7 tenses + gerund + participle). Cards keep
  `{w, pos, info, m, sel, note, k}`. Search: Spanish word, any form (tengo → tener · present · yo). Pronouns attached to an
  infinitive, gerund or affirmative imperative are recognised, with agreement rules (`fcEncOk`): siéntate → sentar (not
  sentir), vámonos → ir. Chinese searches the meanings. Card front: Spanish word or Chinese meaning (localStorage
  `frase-fc-front`). "In your sentences": the shortest sentences that use any form of the word.
- Dictionary additions this version: no, a, muy, la, los, las, lo, le, les, me, te, nos, os, ti, contigo, su, tu, esto, eso,
  aquello, tranquilo, afuera, pizza, internet, senderismo, primaria, secundaria, yuan, Navidad, and names (China, España,
  México, Pekín, Shanghái, Cantón, Shenzhen; pos `prop`). `build_dict.py` fixes: "ir" was missing its conjugation;
  reflexive verbs (quejarse → me quejo…, quéjate); a usage form that is itself a word isn't added as a form of another word
  (muy isn't listed under mucho); frequency from lemma or form counts.
- Word audio: 2,444 recordings (19 Lingua Libre speakers), Ogg Opus 16 kbit/s, 4.9 MB zip. The words added this version
  have no recording except "a" (they weren't in the download). They use the phone's voice.
- Icon: white Ñ on a warm gradient (replaced by the cat in boots in 1.2).

### Data sources (how they were obtained)
- Lingua Libre (Wikimedia Commons, Category:Lingua_Libre_pronunciation-spa): only reachable through the user's own browser
  (the sandbox can't reach Wikimedia). Collected there into a zip with manifest.tsv, one recording per word, chosen by speaker.
  The 95 MB zip `frase-lingualibre-spa.zip` and `frase-download-test.txt` in `study\Android_app\` are no longer needed.
- doozan/spanish_data frequency.csv (git clone from GitHub); verbecc 2.1.0 from PyPI (`CompleteConjugator`; pasar, suceder,
  resultar and nevar fail in it and get regular endings).

### Open points
- **Bring 1.3.1 / 1.3.2 into the Android project** (only the web repo was available): web/app.js, web/styles.css;
  ios/index.html, ios/web.js, ios/web.css, ios/sw.js; add sound-test.html; tools/build_web.py must copy data/words.js,
  data/words/*.m4a, data/say/*.m4a and licenses/lingualibre.txt and list data/words.js in FILES. The Android app needs
  app.js for the DeepSeek change and the Appearance option (the Java shell's status bar stays dark); it keeps its Ogg
  recordings and native TTS. tools/web_test.js still expects WORD_AUDIO_OFF: update it for the recordings.
- Web: recordings are kept offline only after Preferences → Offline recordings → Download (1.3.3); check it on the iPhone in flight mode.
- Test on the phone: typing with the accent keys, the Spanish voice (es-US), word recordings, DeepSeek with a real key,
  Drive backup file, and Back.
- Juzi Online (not Frase): its `Sync.available()` only returns true for the ".ai" package, so Juzi Online shows no Drive
  backup file. Change it to `return true;` if wanted (as done here).
- More recordings: the words added in 1.0 and any new words need another Lingua Libre download (the same browser route).
- Words added later get their Piper recording with `tools/say_words.py` (only the missing ones are made). Native
  recordings could replace Piper ones one day (another Lingua Libre download, through the user's browser).
- Android project: copy web/data/dict.js from this repo (or bring tools/words/*.txt into dict/es_zh.txt, whose format
  differs), and the FC_EL / search change of app.js.
