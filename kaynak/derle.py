import sys
# Kur'ân Meali · veri derleyici
# Tanzil.net metinlerini sûre sûre JSON'a böler: veri/001.json … veri/114.json
# Kullanım: python3 kaynak/derle.py   (depo kökünden)
import json, os, re

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(KOK, 'kaynak')
DOSYA = {'a': 'ar.simple.txt', 'd': 'tr.diyanet.txt', 'v': 'tr.vakfi.txt', 'e': 'tr.yazir.txt', 'c': 'ar.jalalayn.txt'}
SECDE = '۩'

def isaret(w):  # yalnızca vakf/secde/hizb işaretinden oluşan parça
    return all('\u06d6' <= c <= '\u06ed' for c in w)

def oku(ad):
    v = {}
    for sat in open(os.path.join(K, ad), encoding='utf-8'):
        m = re.match(r'^(\d+)\|(\d+)\|(.*)$', sat.rstrip('\n'))
        if m:
            v.setdefault(int(m[1]), {})[int(m[2])] = m[3].strip()
    return v

T = {k: oku(f) for k, f in DOSYA.items()}
os.makedirs(os.path.join(KOK, 'veri'), exist_ok=True)
sayi = []
for s in range(1, 115):
    n = len(T['a'][s])
    for k in T:
        assert len(T[k][s]) == n, (k, s)
    o = {k: [T[k][s][i] for i in range(1, n + 1)] for k in T}
    # Besmele ilk âyetin başında geliyor (Fâtiha ve Tevbe hariç): ayrı başlık olarak gösterilir.
    if s not in (1, 9):
        k = o['a'][0].split(' ')
        assert ''.join(c for c in k[0] if not '\u064b' <= c <= '\u0652') == 'بسم' and len(k) > 4, s
        o['a'][0] = ' '.join(k[4:])
    o['s'] = [i + 1 for i, x in enumerate(o['a']) if SECDE in x]  # secde âyetleri
    # Kelime anlamları (varsa): kaynak/kelime/NNN.txt · âyet|anlam|anlam|…  (vakf işaretleri kelime sayılmaz)
    kd = os.path.join(K, 'kelime', '%03d.txt' % s)
    if os.path.exists(kd):
        km = [None] * n
        for sat in open(kd, encoding='utf-8'):
            sat = sat.rstrip('\n')
            if not sat or sat.startswith('#'): continue
            p = sat.split('|'); a = int(p[0]); m = p[1:]
            say = len([w for w in o['a'][a - 1].split(' ') if not isaret(w)])
            assert len(m) == say, ('kelime sayısı tutmuyor', s, a, len(m), say)
            km[a - 1] = m
        o['k'] = km
    json.dump(o, open(os.path.join(KOK, 'veri', '%03d.json' % s), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    sayi.append(n)
print('114 sûre yazıldı;', sum(sayi), 'âyet')
# Okuma modu: Diyanet mushafı metni (kaynak/diyanet.txt), satırları (kaynak/satir.txt) ve sayfa başları; tek dosyada, bir kez iner
SAYFA = [tuple(map(int, x.split('|')))[1:] for x in open(os.path.join(K, 'sayfa.txt'), encoding='utf-8') if x[0] != '#']
assert len(SAYFA) == 605 and SAYFA == sorted(set(SAYFA)) and SAYFA[0] == (1, 1) and all(1 <= a <= sayi[s - 1] for s, a in SAYFA), 'sayfa.txt'
DYN = [[] for _ in range(114)]; DAD = []
for x in open(os.path.join(K, 'diyanet.txt'), encoding='utf-8'):
    if x[0] == '#': continue
    s_, a_, m_ = x.rstrip('\n').split('|')
    if a_ == '0': DAD.append(m_); continue
    DYN[int(s_) - 1].append(m_); assert len(DYN[int(s_) - 1]) == int(a_), x
assert [len(x) for x in DYN] == sayi, 'diyanet.txt: âyet sayısı'
SATIR = [[{'B': -1, 'b': -2, 'Z': -3}.get(z) or int(z) for z in x.rstrip('\n').split('|')[1].split()] for x in open(os.path.join(K, 'satir.txt'), encoding='utf-8') if x[0] != '#']
assert len(SATIR) == 605
for i_, l_ in enumerate(SATIR):  # her sayfanın satırları o sayfanın kelimelerini tam karşılar; olağan sayfa 15 satırdır
    b_, e_ = SAYFA[i_], (SAYFA[i_ + 1] if i_ < 604 else (115, 1)); n_ = 0; s_, a_ = b_
    while (s_, a_) < e_:
        n_ += len(DYN[s_ - 1][a_ - 1].split()); a_ += 1
        if a_ > sayi[s_ - 1]: s_ += 1; a_ = 1
    assert n_ == sum(z for z in l_ if z > 0) and (i_ < 2 or sum(2 if z == -1 else 1 for z in l_) == 15), 'satir.txt: sayfa %d' % i_
json.dump({'a': DYN, 'l': SATIR, 'n': DAD}, open(os.path.join(KOK, 'veri', 'mushaf.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import shutil
shutil.copyfile(os.path.join(K, 'mushaf.woff2'), os.path.join(KOK, 'veri', 'mushaf.woff2'))

# ---- Kelime testi sözlüğü: kaynak/sozluk.txt → veri/kelimeler.json ----
import collections
HAR = re.compile('[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]')
def sade(w):
    w = HAR.sub('', w)
    for x in 'أإآٱ': w = w.replace(x, 'ا')
    return w
say = collections.Counter(); bicim = collections.defaultdict(collections.Counter); ilk = {}; sur = collections.defaultdict(set)
for s_ in range(1, 115):
    for a_, t in T['a'][s_].items():
        if s_ not in (1, 9) and a_ == 1:
            k = t.split(' '); t = ' '.join(k[4:])  # besmele ayrı
        n_ = 0; uz = len([w for w in t.split(' ') if not isaret(w)])
        for w in t.split(' '):
            if isaret(w): continue
            k = sade(w); say[k] += 1; bicim[k][w] += 1; sur[k].add(s_)
            if k not in ilk or uz < ilk[k][3]: ilk[k] = [s_, a_, n_, uz]  # en kısa âyetteki örnek (âyet sorusu için)
            n_ += 1
# Fâtiha 1 besmelesi de sayılsın (yukarıda Fâtiha'da ayrılmadı)
SOZ = []
for sat in open(os.path.join(K, 'sozluk.txt'), encoding='utf-8'):
    sat = sat.strip()
    if not sat or sat.startswith('#'): continue
    k, m = sat.split('|', 1)
    assert k in say, ('sözlükte metinde olmayan kelime', k)
    SOZ.append([k, m])
assert len({k for k, m in SOZ}) == len(SOZ), 'sözlükte tekrar var'
SOZ.sort(key=lambda x: -say[x[0]])  # seviye sıklığa göre: en sık geçen = 1. seviye
N = len(SOZ); KEL = []
# Harekesiz yazılışı aynı olan ayrı kelimeler (أَنزَلَ / أُنزِلَ) karışmasın: son hareke dışında aynı olan biçimler birlikte sayılır, en sık olanı ve onun geçtiği en kısa âyet alınır
def ozb(w): return re.sub('[\u064b-\u0650\u06d6-\u06ed]$', '', re.sub('^(.)\u0651', r'\1', w))
bic = collections.defaultdict(collections.Counter); bilk = {}; bsur = collections.defaultdict(set)
for s_ in range(1, 115):
    o_ = json.load(open(os.path.join(KOK, 'veri', '%03d.json' % s_), encoding='utf-8'))
    for a_, t in enumerate(o_['a']):
        ws = [w for w in t.split(' ') if not isaret(w)]
        for n_, w in enumerate(ws):
            c = ozb(w); bic[sade(w)][c] += 1; bsur[c].add(s_)
            if c not in bilk or len(ws) < bilk[c][3]: bilk[c] = [s_, a_ + 1, n_, len(ws)]
for i, (k, m) in enumerate(SOZ):  # temel sözlük: 1-7. seviye
    c, f_ = bic[k].most_common(1)[0]
    w = next(w for w, _ in bicim[k].most_common() if ozb(w) == c)
    KEL.append({'k': k, 'w': re.sub('^(.)\u0651', r'\1', w), 'm': m, 'f': f_, 'lv': min(7, i * 7 // N + 1), 'ex': bilk[c][:3], 's': sorted(bsur[c])})
# Nadir kelimeler (8-10. seviye) ve kısa sûrelerin öteki kelimeleri: seçim ölçüsü kaynak/nadir.py'de
sys.dont_write_bytecode = True; sys.path.insert(0, K)
import nadir as nadir_
TUM = []
for s_ in range(1, 115):
    o_ = json.load(open(os.path.join(KOK, 'veri', '%03d.json' % s_), encoding='utf-8'))
    for a_, m_ in enumerate(o_['k']):
        ws = [w for w in o_['a'][a_].split(' ') if not isaret(w)]; m_ = m_ or [''] * len(ws)
        for n_, (w, m) in enumerate(zip(ws, m_)): TUM.append((s_, a_ + 1, n_, w, m, ws[n_ - 1] if n_ else '', m_[n_ - 1] if n_ else ''))
nad, kisa = nadir_.sec(TUM, {k for k, m in SOZ}, {ozb(x['w']) for x in KEL})
KEL += nad + kisa
if '--liste' in sys.argv: print('SIK diye elenenler:', ' ‖ '.join(nadir_.ELENEN))
json.dump(KEL, open(os.path.join(KOK, 'veri', 'kelimeler.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('kelime testi:', N, 'temel +', len(nad), 'nadir +', len(kisa), 'kısa sûre kelimesi')


# ---- İ'râb testi: kaynak/irab.txt → veri/irab.json ----
IR = []
# Şık havuzları sablon.html'deki TERIM'den okunur; doğru terim ve h terimleri havuzda olmalı
_tm = re.search(r'var TERIM=\{(.*?)\};', open(os.path.join(K, 'sablon.html'), encoding='utf-8').read(), re.S).group(1)
IRTUR = {k: re.findall(r"'([^']+)'", v) for k, v in re.findall(r"(\w+):\[(.*?)\]", _tm, re.S)}
for sat in open(os.path.join(K, 'irab.txt'), encoding='utf-8'):
    sat = sat.rstrip('\n')
    if not sat or sat.startswith('#'): continue
    p_ = sat.split('|')
    s_, a_, n_, t_, lv_, tur_, ac_ = p_[:7]
    h_ = [x.strip() for x in re.split('[,;]', p_[7]) if x.strip()] if len(p_) > 7 else []  # şık yapılmayacak terimler (ihtilaf)
    s_, a_ = int(s_), int(a_)
    t = T['a'][s_][a_]
    if s_ not in (1, 9) and a_ == 1: t = ' '.join(t.split(' ')[4:])
    ws = [w for w in t.split(' ') if not isaret(w)]
    m_ = None
    if re.fullmatch(r'\d+-\d+', n_): n_, m_ = map(int, n_.split('-'))  # kelime aralığı (cümle soruları)
    elif n_.isdigit(): n_ = int(n_)
    else:  # kelimenin kendisi yazılmış (harekesiz); aynı kelime birden çoksa 'كلمة#2'
        k_, _, sira_ = n_.partition('#'); bul_ = [i for i, w in enumerate(ws) if sade(w) == sade(k_)]
        assert len(bul_) >= int(sira_ or 1), ('irab kelimesi bulunamadı', s_, a_, n_)
        n_ = bul_[int(sira_ or 1) - 1]
    assert n_ < len(ws) and (m_ is None or n_ <= m_ < len(ws)), ('irab kelime sırası', s_, a_, n_, m_)
    assert tur_ in IRTUR, ('irab tür', s_, a_, tur_)
    assert t_ in IRTUR[tur_], ('irab terimi havuzda yok', s_, a_, t_)
    assert all(x in IRTUR[tur_] for x in h_), ('irab h terimi havuzda yok', s_, a_, h_)
    assert 1 <= int(lv_) <= 6, ('irab seviye', s_, a_)
    w_ = ' '.join(ws[n_:(m_ if m_ is not None else n_) + 1])
    IR.append({'s': s_, 'a': a_, 'n': n_, 'w': w_, 't': t_, 'lv': int(lv_), 'tur': tur_, 'x': ac_, **({'m': m_} if m_ is not None else {}), **({'h': h_} if h_ else {})})
json.dump(IR, open(os.path.join(KOK, 'veri', 'irab.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print("i'râb testi:", len(IR), 'soru')

# ---- Belâgat testi: kaynak/belagat.txt → veri/belagat.json ----
BL = []
for sat in open(os.path.join(K, 'belagat.txt'), encoding='utf-8'):
    sat = sat.rstrip('\n')
    if not sat or sat.startswith('#'): continue
    s_, a_, r_, t_, lv_, h_, ac_ = sat.split('|', 6)
    s_, a_ = int(s_), int(a_); b_, e_ = [int(x) for x in r_.split('-')]
    t = T['a'][s_][a_]
    if s_ not in (1, 9) and a_ == 1: t = ' '.join(t.split(' ')[4:])
    ws = [w for w in t.split(' ') if not isaret(w)]
    assert 0 <= b_ <= e_ < len(ws), ('belâgat kelime aralığı', s_, a_, r_)
    BL.append({'s': s_, 'a': a_, 'b': b_, 'e': e_, 'w': ' '.join(ws[b_:e_ + 1]), 't': t_, 'lv': int(lv_), 'h': [x for x in h_.split(';') if x], 'x': ac_})
json.dump(BL, open(os.path.join(KOK, 'veri', 'belagat.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print("belâgat testi:", len(BL), 'soru')
# Belâgat notları okuma ekranında da gösterilir: veri/NNN.json → 'bl': âyet başına [[başlangıç, bitiş, terim, açıklama], …] ya da 0
blS = collections.defaultdict(dict)
for x in BL: blS[x['s']].setdefault(x['a'], []).append([x['b'], x['e'], x['t'], x['x']])
for s_, d_ in blS.items():
    f_ = os.path.join(KOK, 'veri', '%03d.json' % s_); o_ = json.load(open(f_, encoding='utf-8'))
    o_['bl'] = [d_.get(i + 1, 0) for i in range(len(o_['a']))]
    json.dump(o_, open(f_, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- index.html ----
import base64
ADLAR = """Fâtiha|الفاتحة
Bakara|البقرة
Âl-i İmrân|آل عمران
Nisâ|النساء
Mâide|المائدة
En'âm|الأنعام
A'râf|الأعراف
Enfâl|الأنفال
Tevbe|التوبة
Yûnus|يونس
Hûd|هود
Yûsuf|يوسف
Ra'd|الرعد
İbrâhîm|إبراهيم
Hicr|الحجر
Nahl|النحل
İsrâ|الإسراء
Kehf|الكهف
Meryem|مريم
Tâhâ|طه
Enbiyâ|الأنبياء
Hac|الحج
Mü'minûn|المؤمنون
Nûr|النور
Furkân|الفرقان
Şuarâ|الشعراء
Neml|النمل
Kasas|القصص
Ankebût|العنكبوت
Rûm|الروم
Lokmân|لقمان
Secde|السجدة
Ahzâb|الأحزاب
Sebe'|سبإ
Fâtır|فاطر
Yâsîn|يس
Sâffât|الصافات
Sâd|ص
Zümer|الزمر
Mü'min|غافر
Fussılet|فصلت
Şûrâ|الشورى
Zuhruf|الزخرف
Duhân|الدخان
Câsiye|الجاثية
Ahkâf|الأحقاف
Muhammed|محمد
Fetih|الفتح
Hucurât|الحجرات
Kâf|ق
Zâriyât|الذاريات
Tûr|الطور
Necm|النجم
Kamer|القمر
Rahmân|الرحمن
Vâkıa|الواقعة
Hadîd|الحديد
Mücâdele|المجادلة
Haşr|الحشر
Mümtehine|الممتحنة
Saf|الصف
Cuma|الجمعة
Münâfikûn|المنافقون
Teğâbün|التغابن
Talâk|الطلاق
Tahrîm|التحريم
Mülk|الملك
Kalem|القلم
Hâkka|الحاقة
Meâric|المعارج
Nûh|نوح
Cin|الجن
Müzzemmil|المزمل
Müddessir|المدثر
Kıyâme|القيامة
İnsân|الإنسان
Mürselât|المرسلات
Nebe'|النبإ
Nâziât|النازعات
Abese|عبس
Tekvîr|التكوير
İnfitâr|الانفطار
Mutaffifîn|المطففين
İnşikâk|الانشقاق
Bürûc|البروج
Târık|الطارق
A'lâ|الأعلى
Ğâşiye|الغاشية
Fecr|الفجر
Beled|البلد
Şems|الشمس
Leyl|الليل
Duhâ|الضحى
İnşirâh|الشرح
Tîn|التين
Alak|العلق
Kadr|القدر
Beyyine|البينة
Zilzâl|الزلزلة
Âdiyât|العاديات
Kâria|القارعة
Tekâsür|التكاثر
Asr|العصر
Hümeze|الهمزة
Fîl|الفيل
Kureyş|قريش
Mâûn|الماعون
Kevser|الكوثر
Kâfirûn|الكافرون
Nasr|النصر
Tebbet|المسد
İhlâs|الإخلاص
Felak|الفلق
Nâs|الناس""".split('\n')
assert len(ADLAR) == 114
SURE = [[a.split('|')[0], a.split('|')[1], n] for a, n in zip(ADLAR, sayi)]
t = open(os.path.join(K, 'sablon.html'), encoding='utf-8').read()
t = t.replace('/*AMIRI*/', base64.b64encode(open(os.path.join(K, 'amiri.woff'), 'rb').read()).decode())
t = t.replace('/*SURELER*/', json.dumps(SURE, ensure_ascii=False, separators=(',', ':')))
import hashlib  # sürüm eki: telefonun internetsiz çalışma için sakladığı eski dosya yeni sayfayla karışmasın (27 Aralık 2026'da okuma modu bu yüzden açılmadı)
MUSV = hashlib.md5(b''.join(open(os.path.join(KOK, 'veri', x), 'rb').read() for x in ('mushaf.json', 'mushaf.woff2'))).hexdigest()[:8]
t = t.replace('/*MUSV*/', MUSV)
t = t.replace('/*SAYFALAR*/', json.dumps([x for p in SAYFA for x in p], separators=(',', ':')))
t = t.replace('<!--BILDIR-->', open(os.path.join(K, 'bildir.html'), encoding='utf-8').read().strip())
t = t.replace('<!--ALTCUBUK-->', open(os.path.join(K, 'altcubuk.html'), encoding='utf-8').read().strip())
assert '/*AMIRI*/' not in t and '/*SAYFALAR*/' not in t and '/*SURELER*/' not in t and '<!--ALTCUBUK-->' not in t and '<!--BILDIR-->' not in t
open(os.path.join(KOK, 'index.html'), 'w', encoding='utf-8').write(t)
print('index.html yazıldı:', len(t)//1024, 'KB')
