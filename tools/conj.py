"""Spanish conjugation from verbecc's XML templates (verbs-es.xml, conjugations-es.xml), in the format of dict.js:
present|preterite|imperfect|future|conditional|present subjunctive|imperative (tú, usted, nosotros, vosotros, ustedes);gerund;participle
Reflexive headwords (quejarse) get the pronouns: me quejo ..., quéjate, quejándose."""
import os, re, xml.etree.ElementTree as ET

VERBS, TPL = {}, {}

def init(verbecc_dir):
    """verbecc_dir: the unpacked verbecc wheel (the folder that holds verbecc/data/xml)"""
    global XML
    XML = os.path.join(verbecc_dir, 'verbecc', 'data', 'xml')
    v, t = _load(); VERBS.update(v); TPL.update(t)

def _load():
    verbs = {}
    root = ET.parse(os.path.join(XML, 'verbs/verbs-es.xml')).getroot()
    for v in root.iter('v'):
        verbs[v.find('i').text.strip()] = v.find('t').text.strip()
    tpl = {}
    root = ET.parse(os.path.join(XML, 'conjugations/conjugations-es.xml')).getroot()
    for t in root.iter('template'):
        d = {}
        for mood in t:
            for tense in mood:
                d[(mood.tag, tense.tag)] = [[(i.text or '').strip() for i in p.findall('i')] for p in tense.findall('p')]
        tpl[t.get('name')] = d
    return verbs, tpl

ORDER = [('Indicativo', 'presente'), ('Indicativo', 'pretérito-perfecto-simple'), ('Indicativo', 'pretérito-imperfecto'),
         ('Indicativo', 'futuro'), ('Condicional', 'presente'), ('Subjuntivo', 'presente')]
IMPERSONAL = set()   # 1.1 gave llover, amanecer ... every person; only nevar has 3rd person only (kept as it is)
ACC = dict(zip('aeiou', 'áéíóú')); UNACC = dict(zip('áéíóú', 'aeiou'))

UNKNOWN = []
REGULAR = [('guar', 'averig:uar'), ('uar', 'act:uar'), ('guir', 'disting:uir'), ('uir', 'influ:ir'), ('zar', 'ca:zar'), ('car', 'sa:car'), ('gar', 'pag:ar'),
           ('ger', 'co:ger'), ('gir', 'adstrin:gir'), ('ar', 'cort:ar'), ('er', 'deb:er'), ('ir', 'viv:ir')]

# verbecc's template is wrong for these: the template of a verb that is conjugated the same way
TEMPLATE = {'esparcir': 'zur:cir', 'ingerir': 'adh:erir', 'escabullir': 'astriñ:ir', 'rociar': 'gu:iar', 'atener': 't:ener',
            'acontecer': 'cono:cer', 'retorcer': 'me:cer', 'omitir': 'viv:ir', 'incurrir': 'viv:ir', 'oprimir': 'viv:ir', 'corromper': 'deb:er', 'abolir': 'viv:ir', 'resentir': 's:entir', 'entrever': 'v:er', 'achacar': 'sa:car'}
# single forms verbecc writes without their accent
FIX = {'rehice': 'rehíce', 'rehizo': 'rehízo', 'reescribido': 'reescrito', 'recubrido': 'recubierto', 'recluso': 'recluido', 'infuso': 'infundido', 'compreso': 'comprimido'}
FIX_RE = [(r'^deguell', 'degüell')]

def template_of(inf):
    if inf in TEMPLATE: return TEMPLATE[inf]
    if inf in VERBS: return VERBS[inf]
    UNKNOWN.append(inf)          # not in verbecc's list: regular endings (check it)
    for end, t in REGULAR:
        if inf.endswith(end): return t
    return None

# verbs that verbecc gets wrong (3rd person only, or regular): regular endings + this change of the stressed stem vowel
CHANGE = {'tronar': 'o>ue', 'helar': 'e>ie', 'gobernar': 'e>ie', 'retorcer': 'o>ue'}

def _change(inf, out):
    a, b = CHANGE[inf].split('>')
    stem = inf[:-2]; at = stem.rfind(a)
    ch = lambda f: f[:at] + b + f[at + len(a):] if f[:at + 1] == inf[:at + 1] else f
    for key, slots in ((ORDER[0], (0, 1, 2, 5)), (ORDER[5], (0, 1, 2, 5))):
        for i in slots: out[key][i] = [ch(x) for x in out[key][i]]
    for i in (0, 1, 4): out['imp'][i] = [ch(x) for x in out['imp'][i]]
    return out

def forms(inf, t=None):
    if inf in CHANGE and not t:
        if inf in TEMPLATE: return _change(inf, forms(inf, TEMPLATE[inf]))
        for end, rt in REGULAR:
            if inf.endswith(end): return _change(inf, forms(inf, rt))
    t = t or template_of(inf)
    if not t: return None
    stem_end = t.split(':')[1]
    if not inf.endswith(stem_end): return None
    stem = inf[:len(inf) - len(stem_end)]
    d = TPL[t]
    def f(key):
        return [[stem + x for x in p if x] for p in d[key]]
    out = {k: f(k) for k in ORDER}
    out['imp'] = f(('Imperativo', 'afirmativo'))
    out['ger'] = f(('Gerundio', 'gerundio'))[0]
    out['par'] = f(('Participo', 'participo'))[0]
    if t == 'v:er' and len(stem) > 1:            # prever, entrever: prevés, prevé, previó (ver: ves, ve, vio)
        acc = {'es': 'és', 'e': 'é', 'eis': 'éis', 'en': 'én', 'i': 'í', 'io': 'ió'}
        for k in list(out):
            if k in ('ger', 'par'): continue
            out[k] = [[stem + acc.get(x[len(stem):], x[len(stem):]) for x in p] for p in out[k]]
    if t in ('t:ener', 'v:enir') and stem:      # detener: detén (tener: ten)
        out['imp'][0] = [re.sub(r'en$', 'én', x) for x in out['imp'][0]]
    if not out['imp'][0] and out[ORDER[0]][2]: out['imp'][0] = out[ORDER[0]][2][:1]     # equivaler: equivale (verbecc leaves val- verbs empty)
    if any(not p for k in ORDER for p in out[k]) and t not in [x[1] for x in REGULAR]:
        # a template with gaps (verbecc gives some verbs 3rd person only): regular endings instead
        for end, rt in REGULAR:
            if inf.endswith(end): return forms(inf, rt)
    return out

def vowel_groups(w):
    """indices of syllable nuclei (vowel groups), like fcAccentPenult in app.js"""
    groups, cur = [], []
    for i, c in enumerate(w):
        lc = c.lower()
        if lc in 'aeiouáéíóúü' and not (lc == 'u' and i and w[i - 1] in 'qg' and i + 1 < len(w) and w[i + 1] in 'eiéí'):
            strong = 'aeoáéóíú'
            if cur and lc in strong and w[cur[-1]] in strong:
                groups.append(cur); cur = [i]
            else:
                cur.append(i)
        elif cur:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    return groups

def stressed_group(w):
    """index (in vowel_groups) of the stressed syllable of a word"""
    g = vowel_groups(w)
    for n, grp in enumerate(g):
        if any(w[i] in 'áéíóú' for i in grp): return n, g
    if len(g) == 1: return 0, g
    if w[-1] in 'aeiouns': return len(g) - 2, g
    return len(g) - 1, g

def with_enclitic(form, clitic):
    """queja + te -> quéjate; quejando + se -> quejándose; quejad + os -> quejaos is done by the caller"""
    if any(c in 'áéíóú' for c in form):
        return form + clitic
    n, g = stressed_group(form)
    new = form + clitic
    n2, g2 = stressed_group(new)
    if n2 == n and len(g2) == len(g):
        return new
    # put the accent on the vowel that was stressed in the bare form
    grp = g[n]
    vs = [i for i in grp if form[i] in 'aeo'] or [grp[-1] if len(grp) > 1 and form[grp[0]] in 'iu' and form[grp[-1]] in 'iu' else grp[0]]
    if len(grp) > 1 and not [i for i in grp if form[i] in 'aeo']:
        vs = [grp[-1]]
    i = vs[0]
    return form[:i] + ACC.get(form[i], form[i]) + form[i + 1:] + clitic

def join(p):
    if not p: return ''
    x = FIX.get(p[0], p[0])
    for a, b in FIX_RE: x = re.sub(a, b, x)
    return x      # 1.1 kept the first form only (haber: "ha (hay)" was the one exception)

def conj(word):
    refl = word.endswith('se') and len(word) > 4 and word[-4:-2] in ('ar', 'er', 'ir', 'ír')
    inf = word[:-2] if refl else word
    fm = forms(inf)
    if not fm: return None
    tenses = [[join(p) for p in fm[k]] for k in ORDER]
    imp = [join(p) for p in fm['imp']]
    ger, par = join(fm['ger']), join(fm['par'])
    if refl:
        PR = ['me', 'te', 'se', 'nos', 'os', 'se']
        tenses = [[PR[i] + ' ' + x if x else '' for i, x in enumerate(t)] for t in tenses]
        tu, ud, nos, vos, uds = [p[0] if p else '' for p in fm['imp']]
        nos_b = nos[:-1] if nos.endswith('s') else nos
        vos_b = vos[:-1] if vos.endswith('d') else vos
        vos_f = (vos_b + 'os') if inf != 'ir' else 'idos'
        if vos_f.endswith('íos') is False and inf.endswith('ir') and not vos_b.endswith('í') and vos_b.endswith('i'):
            vos_f = vos_b[:-1] + 'íos'          # vestid + os -> vestíos
        imp = [with_enclitic(tu, 'te'), with_enclitic(ud, 'se'), with_enclitic(nos_b, 'nos'), vos_f, with_enclitic(uds, 'se')]
        ger = with_enclitic(ger, 'se')
    if inf in IMPERSONAL and not refl:
        tenses = [[t[2]] + [''] * 5 for t in tenses]
        imp = [''] * 5
    return '|'.join(','.join(t) for t in tenses) + '|' + ','.join(imp) + ';' + ger + ';' + par

if __name__ == '__main__':
    import sys
    init(sys.argv[1])
    for w in sys.argv[2:]:
        print(w, conj(w))
