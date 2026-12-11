#!/usr/bin/env python3
"""Bank app export (data/index.js) -> site data for one section of alevelclassicstutor.com.

    python3 scripts/export.py classical-civilisation "<Question Bank folder>"
    python3 scripts/export.py latin "<Question Bank folder>"
    python3 scripts/export.py greek "<Question Bank folder>"

Writes sections/<section>/data/{questions,papers,topics,spec,weighting,meta}.json. Images: scripts/images.py.
The banks' per-question notes are not exported (decision of 10 Dec 2026: they stay in the hub banks).
"""
import json, pathlib, re, sys, unicodedata
from collections import defaultdict, Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSE = ('Virgil', 'Ovid', 'Propertius', 'Tibullus', 'Horace', 'Catullus', 'Juvenal', 'Homer', 'Sophocles', 'Euripides', 'Aristophanes')
GREEK = {'ἄν': 'an'}
MERGE = {'T Tacitus Annals XIII-XIV': 'T Tacitus Annals XIV', 'T Juvenal Satires 3, 14 and 15': 'T Juvenal Satire 14'}

def slugify(s):
    for a, b in GREEK.items(): s = s.replace(a, b)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def cap(s): return s[:1].upper() + s[1:]

def title_of(text):
    t = re.sub(r'\s+', ' ', text or '').strip()
    t = re.sub(r'^\d+\s*\*?\s*', '', t); t = re.sub(r'^\([a-j]\)\*?\s*', '', t); t = re.sub(r'^\((?:i{1,3}|iv)\)\s*', '', t)
    return re.sub(r'\s*\[\d+\]\s*$', '', t)

def label(l):
    m = re.match(r'^(\d+)([a-j]?)((?:i{1,3}|iv|v)?)$', str(l))
    if not m: return str(l)
    return m.group(1) + (f'({m.group(2)})' if m.group(2) else '') + (f'({m.group(3)})' if m.group(3) else '')

def main():
    sec, bank = sys.argv[1], pathlib.Path(sys.argv[2])
    out = ROOT / 'sections' / sec / 'data'; out.mkdir(parents=True, exist_ok=True)
    js = (bank / 'data' / 'index.js').read_text(encoding='utf-8')
    QB = json.loads(js[len('window.QB='):].rstrip(';\n'))
    papers = {p['id']: p for p in QB['papers']}
    skills = QB['skills']
    stems = QB.get('stems') or {}
    lang = sec in ('latin', 'greek')
    target = 'Latin' if sec == 'latin' else 'Greek'
    st_by = {st['id']: (s, st) for s in QB['spec'] for st in s['st']}

    # ---- topics
    topics = []  # dict(slug, name, group, kind, statements, point, text)
    if not lang:
        for s in QB['spec']:
            for st in s['st']:
                sh = st.get('sh') or st['t'][:60]
                work = re.sub(r'^(Homer|Virgil)’s ', '', s['title'])
                name = f"{work}: {sh[:1].lower() + sh[1:]}" if s['theme'] == 11 else f"Greek art: {sh[:1].lower() + sh[1:]}" if s['theme'] == 24 else sh
                slug = slugify(name)
                if any(t['slug'] == slug for t in topics): slug = slugify(f"{s['area']} {name}")
                topics.append(dict(slug=slug, name=name, group=s['area'], kind='topic', statements=[st['id']], code=st['id'], al=bool(s.get('al'))))
    else:
        for sid in ('1.1.1', '1.1.2', '1.1.3', '1.1.4', '2.1.1', '2.1.2'):
            s, st = st_by[sid]; name = st['sh'].replace(' (AS only)', '')
            topics.append(dict(slug=slugify(name), name=name, group='Language', kind='topic', statements=[sid], code=sid, al=False, asOnly=sid == '2.1.2'))
        n = Counter()
        for q in QB['q']:
            for sid, pts in (q.get('pt') or {}).items():
                if sid in ('3.1.1', '4.1.1', '4.2.1'):
                    for ch in pts:
                        if ch.isalpha(): n[(sid, ch)] += 1
        topics.append(dict(slug='accidence', name='Accidence: forms of nouns, adjectives, pronouns and verbs', group='Grammar', kind='grammar', statements=['3.1.1'], point=None, code='3.1.1', al=False))
        for sid in ('4.1.1', '4.2.1'):
            for p in st_by[sid][1].get('pts') or []:
                if n[(sid, p['k'])] < 2: continue
                base = cap(re.sub(r'\s*\((?:AS|e\.g\.)[^)]*\)', '', p['t']).strip())
                m = re.match(r'^(.*?)\s*\((including[^)]*)\)(.*)$', base)
                name = (m.group(1) + m.group(3)) if m else base
                name = re.sub(r'\s*\([^)]*\)', '', name).split(',')[0] if name.startswith(('Uses of the infinitive', 'Negation')) else name
                if name.startswith('Description'): name = 'Description'
                if 'absolute' in base: name = f"Participles and the {'ablative' if sec == 'latin' else 'genitive'} absolute"
                if sid == '4.2.1': name = {'Purpose': 'Purpose clauses', 'Result': 'Result clauses', 'Conditional': 'Conditional clauses', 'Causal': 'Causal clauses', 'Temporal': 'Temporal clauses', 'Indefinite': 'Indefinite clauses',
                                           'Concessive': 'Concessive clauses', 'Comparative': 'Comparative clauses', 'Description': 'Relative clauses'}.get(name, name)
                name = name.replace('Indirect statement, question, command and prohibition', 'Indirect statement, question and command').replace('Fearing, prevention and precaution', 'Fearing, prevention and precaution clauses')
                topics.append(dict(slug=slugify(name), name=name, group='Grammar', kind='grammar', statements=[sid], point=p['k'], code=f"{sid}{p['k']}", text=p['t'], al=False))
        seen = Counter()
        for q in QB['q']:
            for s in q['sk']:
                if s.startswith('T '): seen[s] += 1
        for code in sorted(seen, key=lambda c: c[2:]):
            if code in MERGE: continue
            name = skills.get(code, code[2:]); verse = name.startswith(VERSE)
            if name in ('Homer Iliad', 'Homer Odyssey'): name += ': essays on the whole text'
            topics.append(dict(slug=slugify(name.split(':')[0] + (' essays' if ':' in name else '')), name=name, group='Verse set texts' if verse else 'Prose set texts', kind='text', statements=[], text_code=code, code='', al=False))
    assert len({t['slug'] for t in topics}) == len(topics), 'duplicate topic slug'
    by_stmt = defaultdict(list)
    for t in topics:
        if t['kind'] == 'topic':
            for sid in t['statements']: by_stmt[sid].append(t['slug'])
    by_text = {t['text_code']: t['slug'] for t in topics if t['kind'] == 'text'}
    for a, b in MERGE.items():
        if b in by_text: by_text[a] = by_text[b]
    gram = [t for t in topics if t['kind'] == 'grammar']

    WHOLE = ('Unseen translation', 'Prose composition')
    questions, per_paper, weighting = [], defaultdict(list), defaultdict(lambda: defaultdict(float))
    tc = defaultdict(lambda: dict(parts=0, marks=0, series=set(), comps=set(), levels=set(), types=Counter()))
    for q in QB['q']:
        p = papers[q['p']]
        img = q.get('qi') or q.get('mi') or ''
        bundle = '_'.join(img.split('_')[:2]) if img else p.get('prefix')
        qtype = next((skills[s] for s in q['sk'] if s.startswith('Q ')), '')
        texts = [skills.get(s, s[2:]) for s in q['sk'] if s.startswith('T ')]
        style = [skills[s] for s in q['sk'] if s.startswith('F ')]
        A = [sid for sid, r in q.get('st', []) if r == 'A']; C = [sid for sid, r in q.get('st', []) if r == 'C']
        slugs = []
        if lang:
            for s in q['sk']:
                if s in by_text: slugs.append(by_text[s])
            for sid in A: slugs += by_stmt.get(sid, [])
            if qtype not in WHOLE:
                pt = q.get('pt') or {}
                for t in gram:
                    sid = t['statements'][0]
                    if sid in pt and (t['point'] is None or t['point'] in pt[sid]) and (sid in A or q['m'] <= 5): slugs.append(t['slug'])
        else:
            for sid in (A or C): slugs += by_stmt.get(sid, [])
        slugs = list(dict.fromkeys(slugs))
        level = 'AS' if p['qual'] == 'AS' else 'A level'
        stem = stems.get(q.get('sid') or '')
        webp = lambda f: f"/img/{'_'.join(f.split('_')[:2])}/{pathlib.Path(f).stem}.webp" if f else None
        simg = (stem or {}).get('img') or ''
        rec = {'id': q['id'], 'paperId': p['id'], 'bundle': bundle, 'series': p['series'], 'year': p['year'], 'spec': p['spec'], 'comp': str(p['paper']), 'paper': p.get('name') or '',
               'question': label(q['l']), 'number': int(re.match(r'\d+', str(q['l'])).group(0)), 'marks': q['m'], 'level': level,
               'difficulty': None if q.get('d') in (None, 'Not rated') else q['d'], 'topics': slugs, 'statements': A, 'context': C,
               'aoText': (q.get('ao') or '').replace(':', '=') or None, 'format': qtype, 'texts': texts, 'style': style, 'commands': q.get('cmd', []),
               'title': title_of(q.get('qt', '')), 'text': q.get('qt', ''),
               'erText': re.split(r"\s*(?:OCR support: A very helpful blog|Your feedback plays an important role)", q.get('et') or '')[0].strip(),
               'stemId': q.get('sid'), 'stemName': (stem or {}).get('n', ''), 'stemText': ((stem or {}).get('t') or '')[:300],
               'stemCrops': [webp(x) for x in simg.split(',') if x],
               'crop': webp(q.get('qi')), 'msCrop': webp(q.get('mi')), 'levelsCrop': webp(q.get('gi')), 'choice': q.get('ch'), 'thirdParty': bool(p.get('tp'))}
        questions.append(rec); per_paper[p['id']].append(rec['id'])
        for s in slugs:
            t = tc[s]; t['parts'] += 1; t['marks'] += q['m']; t['series'].add(p['series']); t['comps'].add(f"{p['spec']}/{p['paper']}"); t['levels'].add(level); t['types'][qtype] += 1
        for sid in A: weighting[p['id']][st_by[sid][0]['area']] += q['m'] / len(A)
    thin = {t['slug'] for t in gram if tc[t['slug']]['parts'] < 3}
    topics[:] = [t for t in topics if t['slug'] not in thin]
    for r in questions: r['topics'] = [x for x in r['topics'] if x not in thin]
    (out / 'questions.json').write_text(json.dumps(questions, ensure_ascii=False), encoding='utf-8')

    mo = lambda s: int(s.split(' ')[1]) * 12 + ['June', 'October', 'November'].index(s.split(' ')[0])
    paper_recs = [{'id': pid, 'bundle': p.get('prefix'), 'comp': str(p['paper']), 'series': p['series'], 'year': p['year'], 'qual': p['qual'], 'spec': p['spec'], 'paper': p.get('name') or '',
                   'total': p.get('total'), 'thirdParty': bool(p.get('tp')), 'hasReport': bool(p.get('er')), 'slug': f"{p['series'].lower().replace(' ', '-')}-{p['spec'].lower()}-{p['paper']}",
                   'questions': per_paper.get(pid, [])} for pid, p in papers.items()]
    paper_recs.sort(key=lambda r: (-mo(r['series']), r['spec'], r['comp']))
    (out / 'papers.json').write_text(json.dumps(paper_recs, ensure_ascii=False, indent=0), encoding='utf-8')

    topic_recs = []
    for t in topics:
        c = tc[t['slug']]
        stt = {sid: st_by[sid][1]['t'] for sid in t['statements']}
        pts = {sid: [x for x in (st_by[sid][1].get('pts') or []) if t.get('point') in (None, x['k'])] for sid in t['statements']}
        topic_recs.append({'slug': t['slug'], 'name': t['name'], 'group': t['group'], 'kind': t['kind'], 'code': t['code'], 'statements': t['statements'], 'statementText': stt, 'points': pts,
                           'aLevelOnly': bool(t.get('al')), 'asOnly': bool(t.get('asOnly')), 'parts': c['parts'], 'marks': c['marks'],
                           'series': sorted(c['series'], key=mo), 'comps': sorted(c['comps']), 'levels': sorted(c['levels']), 'types': dict(c['types'])})
    (out / 'topics.json').write_text(json.dumps(topic_recs, ensure_ascii=False, indent=0), encoding='utf-8')

    spec_recs = [{'code': s['code'], 'title': s['title'], 'area': s['area'], 'theme': s['theme'], 'aLevelOnly': bool(s.get('al')),
                  'statements': [{'id': st['id'], 'short': st.get('sh') or '', 'text': st['t'], 'points': st.get('pts') or [], 'topics': by_stmt.get(st['id'], []) or [t['slug'] for t in gram if t['statements'] == [st['id']] and t['point'] is None]} for st in s['st']]} for s in QB['spec'] if s['st']]
    (out / 'spec.json').write_text(json.dumps(spec_recs, ensure_ascii=False, indent=0), encoding='utf-8')
    areas = list(dict.fromkeys(s['area'] for s in QB['spec']))
    (out / 'weighting.json').write_text(json.dumps({'areas': areas, 'byPaper': {k: {a: round(m, 1) for a, m in v.items()} for k, v in weighting.items()}}, ensure_ascii=False), encoding='utf-8')
    types = [k for k, v in sorted(((skills[c], c) for c in skills if c.startswith('Q ')), key=lambda x: x[1]) if any(q['format'] == k for q in questions)]
    series = sorted({p['series'] for p in paper_recs}, key=mo)
    meta = {'types': [{'title': t, 'slug': slugify(t), 'n': sum(1 for q in questions if q['format'] == t)} for t in types],
            'firstSeries': series[0], 'latestSeries': series[-1], 'questions': len(questions), 'papers': len(paper_recs), 'topics': len(topic_recs),
            'withReport': sum(1 for q in questions if q['erText'])}
    (out / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    miss = [x for q in questions for x in [q['crop'], q['msCrop'], q['levelsCrop'], *q['stemCrops']] if x and not (ROOT / 'public' / x.lstrip('/')).exists()]
    print(sec, 'questions', len(questions), 'no topic', sum(1 for q in questions if not q['topics']), 'papers', len(paper_recs), 'topics', len(topic_recs), 'empty topics', [t['slug'] for t in topic_recs if not t['parts']], 'missing images', len(miss), miss[:3])
    print('  types', [(t['title'], t['n']) for t in meta['types']])
    for g in dict.fromkeys(t['group'] for t in topic_recs): print('  ', g, [(t['slug'], t['parts']) for t in topic_recs if t['group'] == g])

if __name__ == '__main__':
    main()
