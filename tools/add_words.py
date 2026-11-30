#!/usr/bin/env python3
"""Adds the words of tools/words/*.txt to data/dict.js (1.3.6).

The web repo has no tools/build_dict.py (it is in the Android project), so this script works on data/dict.js itself:
the rows already there stay as they are, the new ones are inserted by frequency.

  python3 tools/add_words.py SPANISH_DATA VERBECC_DIR [--show] [--fem] [--write]

Without --write it only checks (and --show prints the new rows, --fem the nouns given a feminine form).
Words already in dict.js are skipped, so new files can be added later; to rebuild 1.3.6 from scratch, start from the
1.3.4 dict.js (git show 051466f:data/dict.js > data/dict.js). The 1.3.6 run also put the accent on the imperative of the
compounds of tener, venir and ver that 1.1 had left without it (detén, convén, prevé).

SPANISH_DATA  a clone of github.com/doozan/spanish_data (es-en.data, es_allforms.csv, frequency.csv; CC BY-SA)
VERBECC_DIR   the unpacked verbecc 2.1.0 wheel (its data/xml files give the verb tables; nothing else of it is used)

tools/words/*.txt: one word per line, "word | pos[:info] | meaning / meaning".
  pos   n v adj adv interj num pron det prep conj, several joined with commas (adj,n)
  info  only to override what Wiktionary says: n:f, n:m;f=amiga, adj:f=same ...
  meanings in Chinese, " / " between them (¦ in dict.js).
Nouns get their gender (m, f, mf, m;f=amiga) and an irregular plural (pl=) from Wiktionary; adjectives get f= when the app
would guess the feminine wrong; verbs get the 7 tenses + gerund + participle from verbecc's templates, in dict.js's format.
"""
import collections, csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_JS = os.path.join(ROOT, 'data', 'dict.js')
POS_OK = {'n', 'v', 'adj', 'adv', 'interj', 'num', 'pron', 'det', 'prep', 'conj'}
WPOS = {'det': 'determiner'}

# ---------- Spanish helpers (the same rules as app.js) ----------
def strip(s):
    return s.translate(str.maketrans('áéíóúü', 'aeiouu'))

def accent_penult(w):
    groups, cur = [], []
    for i, c in enumerate(w):
        if c in 'aeiouü' and not (c == 'u' and i and w[i - 1] in 'qg'):
            if cur and c in 'aeo' and w[cur[-1]] in 'aeo': groups.append(cur); cur = [i]
            else: cur.append(i)
        elif cur: groups.append(cur); cur = []
    if cur: groups.append(cur)
    if len(groups) < 2: return None
    g = groups[-2]; strong = [k for k in g if w[k] in 'aeo']; at = strong[0] if strong else g[-1]
    return w[:at] + 'áéíóú'['aeiou'.index(w[at])] + w[at + 1:]

def fc_plural(w):
    s = strip(w)
    if re.search(r'[aeiouáéó]$', w): return w + 's'
    if re.search(r'[íú]$', w): return w + 'es'
    if w.endswith('z'): return w[:-1] + 'ces'
    if re.search(r'[aeiou]s$', w) and s == w and len(w) > 4: return w
    m = re.search(r'([áéíóú])([nsl])$', w)
    if m:
        if m.group(1) in 'íú' and re.search(r'[aeiou]$', w[:-2]): return w + 'es'
        return w[:-2] + strip(m.group(1)) + m.group(2) + 'es'
    if s == w and re.search(r'[^aeiou][eo]n$', w):
        a = accent_penult(w)
        if a: return a + 'es'
    return w + 'es'

def fc_fem(w):
    if w.endswith('o'): return w[:-1] + 'a'
    if w.endswith('or'): return w + 'a'
    if re.search(r'(ón|án|és|ín)$', w): return strip(w) + 'a'
    return None

# ---------- data ----------
def load_dict():
    src = open(DICT_JS, encoding='utf-8').read()
    m = re.search(r'window\.DICT_DATA = (\{.*\});', src)
    return src[:m.start()], json.loads(m.group(1))

def load_wikt(path):
    out = collections.defaultdict(list); word = None; cur = None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line == '_____': word = None; cur = None; continue
        if word is None: word = line; continue
        if line.startswith('pos: '): cur = {'pos': line[5:], 'g': '', 'meta': '', 'gl': []}; out[word].append(cur); continue
        if cur is None: continue
        s = line.strip()
        if line.startswith('  meta: '): cur['meta'] = s[6:]
        elif line.startswith('  g: '): cur['g'] = s[3:]
        elif line.startswith('  gloss: '): cur['gl'].append(s[7:])
    return out

def load_allforms(path):
    out = collections.defaultdict(set)
    for line in open(path, encoding='utf-8'):
        p = line.rstrip('\n').split(',')
        if len(p) >= 3:
            for lem in p[2:]: out[(lem, p[1])].add(p[0])
    return out

def load_rank(path):
    rank = {}
    for i, r in enumerate(csv.DictReader(open(path, encoding='utf-8'))):
        rank.setdefault(r['spanish'], i)
    return rank

def read_words():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'tools', 'words', '*.txt'))):
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.strip()
            if not line or line.startswith('#'): continue
            p = [x.strip() for x in line.split(' | ')]
            if len(p) != 3: sys.exit('%s:%d: expected "word | pos | meanings": %s' % (path, n, line))
            w, pos, mean = p
            info = None
            if ':' in pos: pos, info = pos.split(':', 1)
            out.append({'w': w, 'pos': pos, 'info': info, 'm': [x.strip() for x in mean.split(' / ') if x.strip()], 'src': '%s:%d' % (os.path.basename(path), n)})
    return out

# ---------- one entry ----------
def noun_info(e, W, AF):
    w = e['w']
    ns = [s for s in W.get(w, []) if s['pos'] == 'n']
    if not ns: return '', []
    s = ns[0]; g = s['g'].replace('-p', '')
    forms = sorted(AF.get((w, 'n'), set()) - {w})
    fem = ''
    mf = re.search(r'\|f=([^|}]+)', s['meta'])
    if mf:
        sing = [x for x in forms if not x.endswith('s')]
        if sing: fem = sing[0]
    if g in ('mf', 'mfbysense', 'mfequiv'):
        info = 'm' if fem else 'mf'
    elif g in ('m', 'f'):
        info = g
    else:
        info = ''
    if fem and info == 'm': info = 'm;f=' + fem
    pls = [x for x in forms if x.endswith('s') and (not fem or not x.startswith(fem[:-1] + 'as'))]
    pls = [x for x in pls if x != (fc_plural(fem) if fem else None)]
    if pls and fc_plural(w) not in pls and w not in pls:
        info += ';pl=' + pls[0]
    return info, forms

def adj_info(e, AF):
    w = e['w']
    forms = sorted(AF.get((w, 'adj'), set()) - {w})
    if not forms: return '', forms
    sing_f = [x for x in forms if x.endswith('a')]
    guess = fc_fem(w)
    if sing_f:
        f = sing_f[0]
        if f != guess: return 'f=' + f, forms
        return '', forms
    if guess: return 'f=' + w, forms         # invariable (común, cortés, mayor)
    return '', forms

def build_entry(e, W, AF, conj):
    kinds = e['pos'].split(',')
    for k in kinds:
        if k not in POS_OK: raise ValueError('%s: unknown part of speech %r' % (e['src'], k))
    info, forms = '', set()
    if 'n' in kinds:
        i, f = noun_info(e, W, AF); forms.update(f)
        if kinds[0] == 'n' or 'adj' not in kinds: info = i
        else: info = i
    if 'adj' in kinds:
        i, f = adj_info(e, AF); forms.update(f)
        if kinds[0] == 'adj' and i: info = i if not info else re.sub(r'f=[^;]*', i, info) if 'f=' in info else info + ';' + i
        elif kinds[0] == 'adj' and not info: info = ''
    for k in kinds:
        if k not in ('n', 'adj', 'v'): forms.update(AF.get((e['w'], WPOS.get(k, k)), set()) - {e['w']})
    if e['info'] is not None:
        info = '' if e['info'] == '-' else e['info']
    cj = ''
    if 'v' in kinds:
        cj = conj(e['w'])
        if not cj: raise ValueError('%s: no conjugation for %s' % (e['src'], e['w']))
    if 'n' in kinds and kinds[0] == 'n' or (kinds[0] == 'adj' and 'n' in kinds):
        # the plural the app shows must be among the forms
        pass
    fm = sorted(x for x in forms if x and x != e['w'] and re.fullmatch(r"[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]+", x))
    return '\t'.join([e['w'], e['pos'], info, '¦'.join(e['m']), ','.join(fm), cj])

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 2: sys.exit(__doc__)
    data, verbecc = args
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import conj as C
    C.init(verbecc)
    W = load_wikt(os.path.join(data, 'es-en.data'))
    AF = load_allforms(os.path.join(data, 'es_allforms.csv'))
    rank = load_rank(os.path.join(data, 'frequency.csv'))
    head, d = load_dict()
    rows = d['rows'].split('\n')
    # 1.1 left the accent off the imperative of the compounds of tener and venir (deten -> detén, conven -> convén)
    for i, r in enumerate(rows):
        f = r.split('\t')
        if f[5] and re.search(r'.(tener|venir)(se)?$', f[0]):
            g = f[5].split('|')
            g[6] = re.sub(r'^([a-z]+)en,', lambda m: m.group(1) + 'én,', g[6])
            f[5] = '|'.join(g); rows[i] = '\t'.join(f)
    # ... and of prever (preves -> prevés, previo -> previó)
    for i, r in enumerate(rows):
        f = r.split('\t')
        if f[0] == 'prever' and C.conj('prever'):
            f[5] = C.conj('prever'); rows[i] = '\t'.join(f)
    have = {r.split('\t')[0] for r in rows}
    formsof = collections.defaultdict(set)
    for r in rows:
        f = r.split('\t')
        for x in f[4].split(','): formsof[x].add(f[0])
        for x in re.split(r'[|;,\s()]+', f[5]): formsof[x].add(f[0])
    new, seen, problems, already = [], set(), [], 0
    for e in read_words():
        if e['w'] in have: already += 1; continue          # added by an earlier run (run it on the 1.3.4 dict.js to rebuild)
        if e['w'] in seen: problems.append('%s: %s twice' % (e['src'], e['w'])); continue
        seen.add(e['w'])
        if e['w'] in formsof: problems.append('%s: %s is a form of %s (keep it only for a meaning of its own)' % (e['src'], e['w'], ', '.join(sorted(formsof[e['w']]))))
        if e['w'] not in W: problems.append('%s: %s is not in Wiktionary' % (e['src'], e['w']))
        if not e['m'] or any(re.search(r'[\t|¦]', x) for x in e['m']): problems.append('%s: meanings of %s' % (e['src'], e['w']))
        new.append((rank.get(e['w'], 10 ** 6), build_entry(e, W, AF, C.conj)))
    # existing rows keep their order; their key is the running maximum of their frequency rank
    keyed, mx = [], 0
    for i, r in enumerate(rows):
        mx = max(mx, rank.get(r.split('\t')[0], mx))
        keyed.append((mx, 0, i, r))
    for j, (rk, r) in enumerate(new):
        keyed.append((rk, 1, j, r))
    keyed.sort(key=lambda x: x[:3])
    out = [x[3] for x in keyed]
    # verb tables against Wiktionary's forms of the verb
    for rk, r in new:
        f = r.split('\t')
        if not f[5]: continue
        inf = f[0][:-2] if f[0].endswith('se') and f[0] not in W.get(f[0][:-2], [None]) and (f[0][:-2], 'v') in AF else f[0]
        known = AF.get((inf, 'v'), set())
        if not known: continue
        mine = set()
        for part in re.split(r'[|;]', f[5]):
            for x in part.split(','):
                x = x.split(' ')[-1]
                if x and not re.search(r'(me|te|se|nos|os)$', x) or x and inf == f[0]: mine.add(x)
        if re.search(r'(^|[|,;]),|,($|[|;])', f[5]): problems.append('verb %s: a form is missing' % f[0])
        bad = sorted(x for x in mine if x not in known)
        if bad: problems.append('verb %s: %s (not in Wiktionary%s)' % (f[0], ' '.join(bad[:8]), ', not in verbecc' if inf in C.UNKNOWN else ''))
    for p in problems: print(p)
    if already: print('%d words of tools/words are in the dictionary already' % already)
    print('%d rows + %d new = %d' % (len(rows), len(new), len(out)))
    if '--show' in sys.argv:
        for rk, r in new: print(r.replace('\t', ' ‖ ')[:220])
    if '--fem' in sys.argv:          # nouns with a feminine taken from Wiktionary: check it fits the meaning
        print(' '.join('%s=%s' % (r.split('\t')[0], r.split('\t')[2]) for rk, r in new if 'f=' in r.split('\t')[2]))
    if '--write' not in sys.argv: return
    d['rows'] = '\n'.join(out)
    open(DICT_JS, 'w', encoding='utf-8').write(head + 'window.DICT_DATA = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')

if __name__ == '__main__':
    main()
