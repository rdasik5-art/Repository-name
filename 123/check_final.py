# -*- coding: utf-8 -*-
from collections import Counter, defaultdict

ROWS = [
    ("Мера",        "Символ",         "Впечатления"),
    ("Впечатление", "Творчество",     "Знания"),
    ("Знание",      "Искусство",      "Внимания"),
    ("Внимание",    "Дух",            "Различения"),
    ("Различение",  "Душа",           "Осознания"),
    ("Осознание",   "Разум",          "Восприятия"),
    ("Восприятие",  "Ум",             "Ощущения"),
    ("Ощущение",    "Чувство",        "Возбуждения"),
    ("Возбуждение", "Эмоция",         "Восприятия"),
    ("Восприятие",  "Ощущение",       "Ума"),
    ("Ум",          "Восприятие",     "Разума"),
    ("Разум",       "Осознание",      "Души"),
    ("Душа",        "Различение",     "Духа"),
    ("Дух",         "Отождествление", "Абсолюта"),
    ("Абсолют",     "Форма",          "Просветления"),
    ("Просветление","Образ",          "Бодрствования"),
    ("Бодрствование","Сущность",      "Сознания"),
    ("Сознание",    "Внимание",       "Сущности"),
    ("Сущность",    "Бытие",          "Формы"),
    ("Форма",       "Сосредоточие",   "Влияния"),
    ("Влияние",     "Суть",           "Бытия"),
    ("Бытие",       "Мера",           "Времени"),
    ("Время",       "Влияние",        "Возможного"),
    ("Возможное",   "Игра",           "Мер"),
]

CANON = {"Мера":"Мера","Меры":"Мера","Мер":"Мера","Душа":"Душа","Души":"Душа",
         "Время":"Время","Времени":"Время","Сущность":"Сущность","Сущности":"Сущность",
         "Ума":"Ум","Осознание":"сознание","Осознания":"сознание","Сознание":"сознание",
         "Сознания":"сознание","Отождествление":"отождествление","Отождествления":"отождествление"}

def stem(w):
    w = w.strip()
    if w in CANON: return CANON[w]
    for suf in ("ами","ями","иях","ях","ого","его","ому","ему","ых","их","ым","им",
                "ая","яя","ое","ее","ую","юю","ом","ем","ам","ям","ия","ие",
                "а","я","и","ы","е","у","ю","й"):
        if len(w) > 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w

def key_cut(w):
    s = stem(w)
    if s == "сознание":
        return "осознание_O+" if w.startswith("Осо") else "сознание_O-"
    return s

def key_whole(w):
    return stem(w)

# coordinates of each root under both regimes
coord_cut = defaultdict(list); coord_whole = defaultdict(list)
for i, r in enumerate(ROWS):
    for p in (1,2,3):
        coord_cut[key_cut(r[p-1])].append((i+1, p))
        coord_whole[key_whole(r[p-1])].append((i+1, p))

print("=== корни: шов-разрез", len(coord_cut), "| цельный", len(coord_whole))

# --- 1. рельсы 23 + шов ---
ok = sum(1 for k in range(1,24) if key_cut(ROWS[k-1][2]) == key_cut(ROWS[k][0]))
seam = key_cut(ROWS[23][2]) == key_cut(ROWS[0][0])
print("1. рельсы 23/23:", ok==23, ok, "| шов:", seam, "| смена числа:", ROWS[23][2]!=ROWS[0][0])

# --- 2. ветвления: in/out по корню субъекта ---
inn = Counter(); out = Counter()
for k in range(24):
    out[key_cut(ROWS[k][0])] += 1
    nxt = (k+1)%24
    if key_cut(ROWS[k][2]) == key_cut(ROWS[nxt][0]):
        inn[key_cut(ROWS[nxt][0])] += 1
branch_out = sum(1 for v in out.values() if v != 1)
branch_in  = sum(1 for v in inn.values() if v != 1)
print("2. ветвлений (out!=1):", branch_out, "| (in!=1):", branch_in)

# --- 3. падежный чек ---
p3 = {r[2] for r in ROWS}; p12 = {r[0] for r in ROWS} | {r[1] for r in ROWS}
print("3. поз.3 ∩ поз.1/2 =", len(p3 & p12))

# --- 4. 04/05: все три слова «уходят в верхний регистр» (встречаются в строках 13-24) ---
def upper_reach(row_idx, regime):
    # корень каждого слова появляется где-то в строках >=13?
    cs = coord_cut if regime=="cut" else coord_whole
    ks = [ (key_cut if regime=="cut" else key_whole)(ROWS[row_idx-1][p-1]) for p in (1,2,3)]
    return all(any(r>=13 for r,p in cs[k]) for k in ks)

low = [i for i in range(1,13)]
both = [i for i in low if upper_reach(i,"cut") and upper_reach(i,"whole")]
print("4. строки нижней половины, у которых все 3 корня есть в строках 13-24:")
print("   шов-разрез:", [i for i in low if upper_reach(i,"cut")])
print("   цельный:    ", [i for i in low if upper_reach(i,"whole")])

# --- 5. коллинеарность троек ---
def collinear(pts):
    (x1,y1),(x2,y2),(x3,y3) = pts
    return (x2-x1)*(y3-y1) == (x3-x1)*(y2-y1)

# класс-3 корни при разрезе (3 входа)
c3 = [k for k,v in Counter({k:len(vs) for k,vs in coord_cut.items()}).items() if v==3]
print("5. класс-3 (шов-разрез, 3 входа):", len(c3))
coll = 0; tot = 0
for k in c3:
    pts = coord_cut[k]
    for a in range(len(pts)):
        for b in range(a+1,len(pts)):
            for c in range(b+1,len(pts)):
                tot += 1
                if collinear([pts[a],pts[b],pts[c]]): coll += 1
# восприятие: C(5,3)
vp = coord_cut["Восприят"] if "Восприят" in coord_cut else coord_whole["восприятие"]
v3 = 0; vtot = 0
for a in range(len(vp)):
    for b in range(a+1,len(vp)):
        for c in range(b+1,len(vp)):
            vtot += 1
            if collinear([vp[a],vp[b],vp[c]]): v3 += 1
print("   коллинеарных троек класс-3:", coll, "/", tot, "| восприятие:", v3, "/", vtot)

# --- 6. пути из двух рельсов подряд (3 строки, 9 позиций): 22 из 22 ---
cnt = 0
for k in range(22):
    if key_cut(ROWS[k][2])==key_cut(ROWS[k+1][0]) and key_cut(ROWS[k+1][2])==key_cut(ROWS[k+2][0]):
        cnt += 1
print("6. путей из двух рельсов подряд (0..21):", cnt, "/ 22")

# --- 7. рождение: первый вход корня (шов-разрез), позиционная сводка ---
first = {}
for i,r in enumerate(ROWS):
    for p in (1,2,3):
        k = key_cut(r[p-1])
        if k not in first: first[k] = (i+1,p)
b1=sum(1 for k,v in first.items() if v[1]==1); b2=sum(1 for k,v in first.items() if v[1]==2); b3=sum(1 for k,v in first.items() if v[1]==3)
print("7. рождение: поз.1=%d, поз.2=%d, поз.3=%d, всего=%d" % (b1,b2,b3,b1+b2+b3))
print("   субъект-рождённые:", [k for k,v in first.items() if v[1]==1])

# --- 8. полюсные строки ---
print("8. 06:", [(key_cut(w),w) for w in ROWS[5]])
print("   18:", [(key_cut(w),w) for w in ROWS[17]])

# --- 9. пары same-root (неупорядоченные) ---
def pairs(coord):
    tot=0
    for k,vs in coord.items():
        n=len(vs); tot += n*(n-1)//2
    return tot
print("9. same-root пар (шов-разрез):", pairs(coord_cut), "| цельный:", pairs(coord_whole))

# --- 10. тождества словоформ на рёбрах: пара (p3(k),p1(k+1)) с одинаковым написанием ---
edge_same = 0
for k in range(24):
    if ROWS[k][2] == ROWS[(k+1)%24][0]: edge_same += 1
print("10. тождеств написаний на 24 рёбрах:", edge_same)