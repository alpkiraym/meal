"""Kelime testi · nadir kelimelerin seçimi (25 Aralık 2026).
Ölçü kelimenin yazılışı değil kendisidir: kök harfleri ve Türkçe karşılığı aynı olan biçimler (yükselttik / yükselttiler) tek kelime sayılır.
Bir kelime bütün çekimleriyle Kur'an'da en çok SINIR kez geçiyorsa nadirdir: 1 kez → 10. seviye · 2-3 kez → 9 · 4-7 kez → 8.
Anlamlar kaynak/kelime dosyalarından gelir. Olumsuzluk (لا، لم، لن، ما…) fiilin anlamına yazılmışsa edat kelimeyle birlikte gösterilir: لَا تَسْأَمُوا = üşenmeyin."""
import re, collections
SINIR = 7
HK = '[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]'
def duz(w): return re.sub('[أإآٱ]', 'ا', re.sub(HK, '', w))
def govde(w):
    """kök harflerine yakın iskelet: ekler ve illet harfleri atılır"""
    s = duz(w).replace('ؤ', 'ء').replace('ئ', 'ء').replace('ى', 'ي').replace('ة', '')
    def at(s, L, bas, en=3):
        for p in L:
            if (s.startswith(p) if bas else s.endswith(p)) and len(s) - len(p) >= en: return s[len(p):] if bas else s[:-len(p)]
        return s
    s = at(s, ['وال', 'فال', 'بال', 'كال', 'ولل', 'فلل', 'ال', 'لل'], 1)
    s = at(s, ['و', 'ف'], 1); s = at(s, ['ال'], 1); s = at(s, ['ب', 'ك', 'ل'], 1); s = at(s, ['س'], 1, 4)
    s = at(s, ['كموها', 'كموه', 'ناكم', 'ناهم', 'ناها', 'ناه', 'ناك', 'كما', 'هما', 'تموهم', 'تموه', 'هم', 'كم', 'هن', 'كن', 'ها', 'نا', 'ني', 'ه', 'ك'], 0)
    s = at(s, ['تما', 'تم', 'تن', 'وا', 'ون', 'ين', 'ان', 'ات', 'تا', 'ت', 'ن', 'و', 'ا'], 0)
    s = at(s, ['است', 'مست', 'يست', 'تست', 'نست'], 1)
    if len(s) >= 5: s = at(s, ['مت', 'يت', 'تت', 'نت', 'ات', 'ان', 'من', 'ين', 'تن'], 1)
    s = at(s, ['ي', 'ت', 'ن', 'ا', 'م'], 1)
    return re.sub('[اويء]', '', s) or s
BOS = set("ve elbette bir ise de da o artık hemen iki en çok daha mi mı mu mü için onu onları onlara ona sizi size bizi bize seni sana beni bana onun onların sizin gibi ile olan olarak ey ne kendi oldu yakında andolsun".split())
def tr_kok(m):
    m = re.sub(r'\(.*?\)', '', m.lower().replace('â', 'a').replace('î', 'i').replace('û', 'u'))
    return {w[:4] for w in re.split(r"[\s,']+", m) if len(w) > 1 and w not in BOS}
def bicim(w):
    """harekeli biçim, ilk şedde ve son hareke dışında: فَصَلِّ ile فَصْلٌ ayrı kelimedir"""
    return re.sub('[\u064b-\u0650\u06d6-\u06ed]+$', '', re.sub(r'^(.)\u0651', r'\1', w))
def alt_dizi(a, b):
    it = iter(b); return all(c in it for c in a)

EDAT = re.compile(r'^(و|ف|ا|او|اف|اول|لي)?(لا|لم|لن|ما|لما|الا|لئلا|لكيلا|كيلا)$')
EDAT_ANLAM = re.compile(r'-m[aeıiuü]|asla|henüz|sakın')
OLUMSUZ = re.compile(r"m[ae](y[ıi]n|z(lar|ler|s[ıi]n|s[ıi]n[ıi]z|d[ıi]\w*)?(sa|se)?|d[ıi]\w*|s[ıi]n(lar|ler)?|m[ıi]ş\w*|y[ae]\w+|y[ıi]z|sak|sek|kten|ktan|m[ae]\w*|n[ıi]za|m|mdan)?( |$)|m[ıiuü]yor|em[ae]\w+|siz")
# tek başına anlamı olmayan parçalar (zamir, işaret, bağlaç, sayı parçası…)
PARCA = {duz(x) for x in 'هو هي هم هن هما انت انتم انا نحن هذا هذه ذلك ذلكم ذلكما تلك تلكم تلكما هاتين هذان اولئك اولاء هؤلاء الذي الذين التي اللاتي اللائي اللذان اللذين الذان من ما في على الى عن مع ان انما كانما اذا اذ ثم بل او ام حتى لو لولا لوما كيف اين اينما متى ايان اي ايها ايتها ايه ايما ايكم ايهم اينا هل لعل ليت كلا بلى نعم سوف قد لقد كما مهما لكي كي هيه ماهيه لما اولما كاين حيث حيثما لدن لدى عند منذ اثنا اثنتا اثني اثنتي عشر عشرة ذا ذو ذي ذات ذوا ذواتا ويك هنالك هاهنا هنا ثم لئلا كيلا لكيلا غير لا لم لن ليس لك له لها لهم لكم لنا لي بي به بها بنا بهم بكم عما فيما فيم فبم بم مما ممن مال الي علي عنا انا ءانا كنت كنتم كنتن كنا كانتا كانا يكن نكن تكن اكن كن قل قلت دون بعد قبل فوق تحت بين خلف كل كلا كلتا بعض انى اياي اياك ايانا اياكم اياهم الم الن افلم'.split()}
OLMAZ = {'o', 'bu', 'şu', 'ey', 'ki', 'için', 'onlar', 'onlar mı', 'ne', 'kim', 'zaman', 'zaman mı', 'on', 'değil', 'değildir', 'yoktur', 'vardır', 'başka', 'ancak', 'neredeyse'}
# olumsuzluğu cümlenin öncesinden gelen, tek başına sorulunca ters anlam öğreten yerler (sûre, âyet, kelimenin düz yazılışı)
CIKAR = {(2, 42, 'وتكتموا'), (2, 102, 'يقولا'), (2, 184, 'يطيقونه'), (2, 188, 'وتدلوا'), (2, 236, 'تفرضوا'), (4, 91, 'ويلقوا'), (4, 91, 'ويكفوا'), (4, 129, 'فتذروها'), (4, 141, 'ونمنعكم'), (5, 74, 'ويستغفرونه'),
         (6, 26, 'يهلكون'), (6, 70, 'تبسل'), (6, 148, 'تتبعون'), (10, 15, 'ابدله'), (14, 17, 'يسيغه'), (16, 15, 'تميد'), (22, 65, 'تقع'), (35, 41, 'تزولا'), (35, 41, 'امسكهما'), (49, 2, 'تحبط'), (69, 47, 'حاجزين'), (107, 7, 'ويمنعون')}
BIRLIKTE = {(22, 67, 'ينازعنك'), (90, 11, 'اقتحم'), (35, 11, 'ينقص')}

def ekle_edat(on):
    """وَلَا → لَا ، لَّمْ → لَمْ"""
    on = re.sub(r'^[وف]\u064e(?=ل|م)', '', on)
    return re.sub(r'^(.)\u0651', r'\1', on)

PARCA = {x.replace('ى', 'ي') for x in PARCA}
def yalin(w):
    """harekeli yalın biçim: önekler, zamirler ve son hareke atılır (sık kelimelerin az geçen anlamlarını elemek için sayılır)"""
    s = re.sub('[\u0640\u06d6-\u06ed]', '', w).replace('ٱ', 'ا').replace('ى', 'ي')
    s = re.sub('^(.)\u0651', r'\1', s); L = lambda t: len(duz(t))
    for p in ('^[وف]\u064e(?=.)', '^[بل]\u0650|^[كل]\u064e', '^ال|^ل(?=ل|\u0652)'):
        t = re.sub('^(.)[\u0651\u0652]', r'\1', re.sub(p, '', s))
        if L(t) >= 3: s = t
    son = '[\u064b-\u0650\u0652]*$'
    t = re.sub('(ه\u064fما|ك\u064fما|ه[\u064f\u0650]م|ك\u064fم|ه[\u064f\u0650]ن\u0651|ك\u064fن\u0651|ها|نا|ه|ك|ا)' + son, '', s)
    if L(t) >= 3: s = t
    return re.sub('[\u064b-\u0652]+$', '', s)
SIK = 15

def soru_eki(e, m):
    """أَلَمْ نَشْرَحْ = açmadık mı (soru hemzesinin karşılığı edatın anlamında kalmasın)"""
    if not re.match('أ\u064e(و\u064e|ف\u064e)?ل\u064e(م|ن|ا)', e) or re.search(r'\bm[ıiuü]\b', m): return m
    W = m.split(' '); i = next((i for i, w in enumerate(W) if OLUMSUZ.search(w)), len(W) - 1)
    u = [c for c in W[i] if c in 'aıoueiöü'][-1]; W[i] += ' m' + {'a': 'ı', 'ı': 'ı', 'o': 'u', 'u': 'u', 'e': 'i', 'i': 'i', 'ö': 'ü', 'ü': 'ü'}[u]
    return ' '.join(W)

def parca_mi(w, m):
    d = duz(w).replace('ى', 'ي')
    ad = {d}
    for p in ('و', 'ف', 'ا', 'اف', 'او', 'ل', 'ب', 'ك', 'اوف', 'وا', 'فا', 'فب', 'افب', 'وب', 'ول', 'فل', 'وك'):
        if d.startswith(p): ad.add(d[len(p):])
    for a in list(ad):
        for e in ('هما', 'كما', 'هم', 'كم', 'هن', 'ها', 'نا', 'ني', 'ه', 'ك', 'ي'):
            if a.endswith(e): ad.add(a[:-len(e)])
    return bool(ad & PARCA) or re.sub(r'^(ve|elbette) ', '', m) in OLMAZ

ELENEN = []; ds = collections.Counter()
def sec(T, temel_kume, temel_bicim):
    """T: [(sûre, âyet, sıra, kelime, anlam, önceki kelime, öncekinin anlamı)] bütün Kur'an, sırayla. → (nadirler, kısa sûre kelimeleri)"""
    G = collections.defaultdict(list); K = [tr_kok(t[4]) for t in T]; gv = [govde(t[3]) for t in T]; TK = collections.defaultdict(list)
    for i, g in enumerate(gv): G[g].append(i)
    for i, k in enumerate(K):
        for q in k: TK[q].append(i)
    def kume(i):
        r = set(j for j in G[gv[i]] if K[i] & K[j])
        if len(gv[i]) >= 2:
            for q in K[i]: r |= {j for j in TK[q] if len(gv[j]) >= 2 and (alt_dizi(gv[i], gv[j]) or alt_dizi(gv[j], gv[i]))}
        return r | {i}
    def kayit(i, C, lv):
        s, a, n, w, m, onw, onm = T[i]; d = duz(w); x = {'k': d, 'w': re.sub(r'^(.)\u0651', r'\1', w), 'm': m, 'f': ds[bicim(w)], 'lv': lv, 'ex': [s, a, n]}
        if (s, a, d) in CIKAR: return None
        if (s, a, d) in BIRLIKTE or (EDAT.match(duz(onw)) and EDAT_ANLAM.search(onm) and OLUMSUZ.search(re.sub(r'\(.*?\)', '', m))): x['e'] = ekle_edat(onw); x['m'] = soru_eki(x['e'], m)
        return x
    aday = []
    for i, t in enumerate(T):
        s, a, n, w, m, _, _ = t; m = m.strip()
        y = re.sub('^(ve|elbette|ey|andolsun|and olsun) ', '', m)
        if not m or m[0] in '-(' or y[0].isupper() or m[0].isdigit() or 'Zü' in m or len(duz(w)) < 3 or parca_mi(w, m): aday.append(0); continue
        aday.append(1)
    nad = {}; gordu = {}; ys = collections.Counter(yalin(t[3]) for t in T); ds.update(bicim(t[3]) for t in T); yer = collections.defaultdict(set)
    for i, t in enumerate(T): yer[bicim(t[3])].add(t[0])
    for i, t in enumerate(T):
        if not aday[i]: continue
        C = kume(i)
        if len(C) > SINIR or duz(t[3]) in temel_kume: continue
        if ys[yalin(t[3])] > SIK: ELENEN.append(t[3] + '=' + t[4]); continue
        c = min(C); d = bicim(t[3])
        if d in nad or yer[d] <= gordu.setdefault(c, set()): continue   # aynı kelimenin aynı sûredeki öteki çekimi bir kez sorulur
        x = kayit(i, C, 10 if len(C) == 1 else 9 if len(C) <= 3 else 8)
        if not x: continue
        gordu[c] |= yer[d]; x['s'] = sorted(yer[d]); x['n'] = 1; nad[d] = x
    # Kısa sûreler: nadiri az olan sûrelerde sûrenin öteki anlamlı kelimeleri (yalnız o sûre seçilince sorulur)
    say = collections.Counter(s for x in nad.values() for s in x['s']); kisa = {}
    for i, t in enumerate(T):
        d = bicim(t[3])
        if say[t[0]] >= 12 or not aday[i] or d in nad or d in temel_bicim: continue
        if d in kisa: kisa[d]['s'] = sorted(set(kisa[d]['s']) | {t[0]}); continue
        x = kayit(i, [i], 7)
        if x: x['s'] = [t[0]]; x['o'] = 1; kisa[d] = x
    # anahtar: harekesiz yazılış; aynı yazılışta ikinci bir kelime varsa harekeli biçimi (eski kayıtlar bozulmaz)
    var = set(temel_kume)
    for D in (nad, kisa):
        for d, x in D.items():
            if x['k'] in var: x['k'] = d
            assert x['k'] not in var, x; var.add(x['k'])
    return list(nad.values()), list(kisa.values())
