"""WeMOi APROXIMADO desde presión diaria de estaciones ECA&D (lectura parcial del zip remoto por rango HTTP).

Definición oficial (Martín-Vide y López-Bustins 2006, Univ. de Barcelona): presión estandarizada de
San Fernando (Cádiz) menos Padua. En ECA&D la serie de Padova termina en 1997, así que se usa
Venezia Cavanis (id 27840) como sustituta. Contraste con la serie oficial UB (2010–2019): r ≈ 0.78.
Estandarización por mes natural con base 2010–2019. NO es el índice oficial.
Datos: ECA&D (uso no comercial; Klein Tank et al. 2002, Int. J. Climatol. 22, 1441–1453).
"""
import calendar, collections, io, statistics as S, time, urllib.request, zipfile

URL = "https://knmi-ecad-assets-prd.s3.amazonaws.com/download/ECA_blend_pp.zip"
UA = {"User-Agent": "climateindexes-bot/1.0"}
SF, PX = "PP_STAID027397.txt", "PP_STAID027840.txt"      # San Fernando, Venezia Cavanis
BASE, MINFRAC, MIN_BASE_YEARS = (2010, 2019), 0.8, 8

class _Remote(io.RawIOBase):
    """Archivo remoto de solo lectura sobre HTTP Range (S3 lo admite)."""
    def __init__(s):
        s.pos = 0
        s.size = int(urllib.request.urlopen(urllib.request.Request(URL, method="HEAD", headers=UA), timeout=60).headers["Content-Length"])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, o, w=0):
        s.pos = o if w == 0 else s.pos + o if w == 1 else s.size + o
        return s.pos
    def readinto(s, b):
        if s.pos >= s.size: return 0
        end = min(s.pos + len(b), s.size) - 1
        for k in range(3):
            try:
                d = urllib.request.urlopen(urllib.request.Request(URL, headers={**UA, "Range": f"bytes={s.pos}-{end}"}), timeout=120).read()
                break
            except Exception:
                if k == 2: raise
                time.sleep(5)
        b[:len(d)] = d; s.pos += len(d)
        return len(d)

def _daily(z, name):
    out = {}
    for l in z.read(name).decode("latin1").splitlines():
        p = [x.strip() for x in l.split(",")]
        if len(p) == 5 and len(p[2]) == 8 and p[2].isdigit():
            try: v, q = int(p[3]), int(p[4])
            except ValueError: continue
            if v != -9999 and q == 0: out[p[2]] = v / 10.0          # 0,1 hPa → hPa; q=0 válido
    return out

def _monthly(d):
    c = collections.defaultdict(list)
    for k, v in d.items(): c[(int(k[:4]), int(k[4:6]))].append(v)
    return {k: S.mean(v) for k, v in c.items() if len(v) >= MINFRAC * calendar.monthrange(*k)[1]}

def _standardize(m):
    st = {}
    for mo in range(1, 13):
        v = [x for (y, mm), x in m.items() if mm == mo and BASE[0] <= y <= BASE[1]]
        if len(v) < MIN_BASE_YEARS: raise ValueError(f"base insuficiente para el mes {mo}")
        st[mo] = (S.mean(v), S.pstdev(v))
    return {k: (x - st[k[1]][0]) / st[k[1]][1] for k, x in m.items()}

def wemoi_series():
    z = zipfile.ZipFile(io.BufferedReader(_Remote(), buffer_size=1 << 20))
    a, b = _standardize(_monthly(_daily(z, SF))), _standardize(_monthly(_daily(z, PX)))
    return [(f"{y}-{m:02d}", round(a[(y, m)] - b[(y, m)], 3)) for (y, m) in sorted(set(a) & set(b))]
