#!/usr/bin/env python3
"""Recordings for the dictionary words that have no recording of a native speaker (1.3.6), read by the same Piper voice as
the sentences of the app (1.3.2): es_MX "claude" (high).

  python3 tools/say_words.py VOICE.onnx [--jobs 4]

Needs piper-tts 1.8.0 (pip install piper-tts, in a virtualenv) and ffmpeg; the voice from
huggingface.co/rhasspy/piper-voices (es/es_MX/claude/high: es_MX-claude-high.onnx + .onnx.json).

- Which words: every headword of data/dict.js that data/words.js has no recording for.
- Files: data/words/p<n>.m4a (AAC 24 kbit/s, 22.05 kHz, mono, silence trimmed to 60 ms before and 120 ms after).
  The "p" keeps them apart from the Lingua Libre recordings (data/words/<n>.m4a); app.js needs no change, as it plays
  data/words/<value>.<ext> for whatever value words.js gives. The Android app has no p<n>.ogg and uses its voice for them.
- data/words.js: the new entries are added after the Lingua Libre ones as "word": "p<n>". Words that have a p<n> already
  keep it and their file is not made again, so running it after adding words to the dictionary makes only the new ones.
- RESPELL: English loanwords spelt the way they are said in Spanish, for the voice only (the word itself stays).
"""
import json, os, re, subprocess, sys, tempfile, wave
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_JS = os.path.join(ROOT, 'data', 'dict.js')
WORDS_JS = os.path.join(ROOT, 'data', 'words.js')
OUT = os.path.join(ROOT, 'data', 'words')
SR = 22050
LENGTH = 1.08            # as the sentences

RESPELL = {
    'jeans': 'yins', 'short': 'chor', 'snack': 'esnac', 'pizza': 'pitsa', 'tupper': 'táper', 'jersey': 'yérsei',
    'ticket': 'tíquet', 'wifi': 'uaifai', 'web': 'güeb', 'hockey': 'jóquei', 'cool': 'cul', 'hobby': 'jobi',
    'mall': 'mol', 'light': 'lait', 'punk': 'pank', 'crack': 'crac', 'jeep': 'yip', 'hippie': 'jipi',
    'marketing': 'márquetin', 'show': 'chou', 'jacuzzi': 'yacusi', 'ranking': 'ránquin', 'zoom': 'sum',
    'buffet': 'bufé', 'rugby': 'rúgbi', 'camping': 'cámpin', 'laptop': 'láptop', 'parking': 'párquin',
    'iceberg': 'áisberg', 'living': 'líving', 'casting': 'cástin', 'hámster': 'jámster', 'mánager': 'mánayer',
    'gángster': 'gánster', 'ketchup': 'kéchup', 'kiwi': 'kiui', 'bacon': 'béicon', 'blues': 'blus',
    'chalet': 'chalé', 'champagne': 'champán', 'mouse': 'maus', 'Shanghái': 'Changái', 'Shenzhen': 'Shénchen',
    'surf': 'surf', 'chef': 'chef', 'escáner': 'escáner',
}

def read_js(path, name):
    src = open(path, encoding='utf-8').read()
    m = re.search(r'window\.' + name + r' = (\{.*?\});', src, re.S)
    return src, m, json.loads(m.group(1))

_voice = None
def _init(onnx):
    global _voice
    from piper import PiperVoice
    _voice = PiperVoice.load(onnx)

def _make(job):
    word, fid = job
    import numpy as np
    from piper import SynthesisConfig
    path = os.path.join(OUT, fid + '.m4a')
    if os.path.exists(path): return fid, 0.0
    text = RESPELL.get(word, word) + '.'
    a = np.concatenate([c.audio_float_array for c in _voice.synthesize(text, syn_config=SynthesisConfig(length_scale=LENGTH))])
    loud = np.where(np.abs(a) > 0.02 * np.abs(a).max())[0]
    a = a[max(0, loud[0] - int(0.06 * SR)):min(len(a), loud[-1] + int(0.12 * SR))]
    pcm = (np.clip(a, -1, 1) * 32767).astype('<i2')
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t: tmp = t.name
    try:
        with wave.open(tmp, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:a', 'aac', '-b:a', '24k', '-ar', str(SR), '-ac', '1',
                        '-map_metadata', '-1', '-fflags', '+bitexact', '-movflags', '+faststart', path], check=True)
    finally:
        os.unlink(tmp)
    return fid, len(a) / SR

def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    onnx = args[0]
    jobs = int(args[args.index('--jobs') + 1]) if '--jobs' in args else 4
    _, _, d = read_js(DICT_JS, 'DICT_DATA')
    src, m, audio = read_js(WORDS_JS, 'WORD_AUDIO')
    nums = [int(v[1:]) for v in audio.values() if isinstance(v, str) and v.startswith('p')]
    nxt = max(nums) + 1 if nums else 0
    todo, seen = [], set()
    for row in d['rows'].split('\n'):
        w = row.split('\t')[0]
        if w in seen: continue
        seen.add(w)
        if w in audio or w.lower() in audio: continue
        audio[w] = 'p%d' % nxt; nxt += 1
    todo = [(w, v) for w, v in audio.items() if isinstance(v, str) and v.startswith('p')]
    with Pool(jobs, initializer=_init, initargs=(onnx,)) as pool:
        made = [x for x in pool.imap_unordered(_make, todo, chunksize=16) if x[1]]
    long = sorted(made, key=lambda x: -x[1])[:5]
    print('%d Piper words (%d made now); longest: %s' % (len(todo), len(made), ', '.join('%s %.2fs' % x for x in long)))
    js = json.dumps(audio, ensure_ascii=False, separators=(',', ':'))
    src = src[:m.start(1)] + js + src[m.end(1):]
    src = re.sub(r'^/\* generated by tools/build_word_audio\.py[^\n]*\*/',
                 '/* generated by tools/build_word_audio.py: word -> data/words/<n>.ogg (Android) or <n>.m4a (web app: the same '
                 'recordings as AAC); 1.3.6: words without one -> data/words/p<n>.m4a, read by Piper (tools/say_words.py, web app only) */',
                 src, count=1)
    open(WORDS_JS, 'w', encoding='utf-8').write(src)

if __name__ == '__main__':
    main()
