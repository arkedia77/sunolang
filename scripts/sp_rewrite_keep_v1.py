"""SP 고쳐 쓰기 자 v1 (Suno 6.1 prereg §2 · 2026-12-16)
남은 몫 = 입력 style 의 낱말 2-그램 중 Suno 저장 tags 에도 있는 몫(소문자 · 하이픈=공백 · 문장부호 뺌).
길이 비 = len(tags)/len(style)."""
import re, json, gzip, random, sys

def toks(s):
    s = (s or "").lower().replace("-", " ")
    return re.findall(r"[a-z0-9&']+", s)

def bigrams(s):
    t = toks(s)
    return set(zip(t, t[1:]))

def keep(style, tags):
    b = bigrams(style)
    if not b:
        return None
    return len(b & bigrams(tags)) / len(b)

def controls(pair_path, n=100, seed=20261216):
    rows = [json.loads(l) for l in gzip.open(pair_path, "rt")]
    rows = [r for r in rows if r.get("sp_input_from_db") not in (None, "None") and r.get("sp_suno") not in (None, "None")]
    rnd = random.Random(seed)
    pick = rnd.sample(rows, n)
    ident = [keep(r["sp_input_from_db"], r["sp_input_from_db"]) for r in pick]
    others = [r["sp_suno"] for r in pick]
    rnd.shuffle(others)
    shuf = [keep(r["sp_input_from_db"], o) for r, o in zip(pick, others)]
    real = [keep(r["sp_input_from_db"], r["sp_suno"]) for r in pick]
    med = lambda v: sorted(v)[len(v) // 2]
    return {"n": n, "identity_min": min(ident), "shuffled_median": med(shuf), "shuffled_max": max(shuf),
            "real_pairs_median(참고·Variety2~4)": med(real),
            "pass": min(ident) == 1.0 and med(shuf) <= 0.10}

if __name__ == "__main__":
    print(json.dumps(controls(sys.argv[1]), ensure_ascii=False))
