"""US share of women and men at high risk of automation (probability >= 0.70), Table A6 of the paper, rebuilt from public files.
Usage: python3 code/run_all.py <inputs folder> [<out folder>]"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from settings import S as DEFAULT
from model import frey_osborne, pairs_by_isco2, read_country, variables, design, em, ORDER


def run(inp, S, log=print):
    fo = frey_osborne(os.path.join(inp, "frey_osborne_2013.pdf"))
    if S["shuffle_seed"] is not None:
        fo["p"] = np.random.default_rng(S["shuffle_seed"]).permutation(fo.p.values)
    pairs = pairs_by_isco2(os.path.join(inp, "isco_soc_crosswalk.xlsx"), fo, S["link_rule"])
    xs, us_emp = [], None
    for c in S["countries"]:
        name = "prgusap1_2012.csv" if c == "usa" else f"prg{c}p1.csv"
        x, emp = variables(read_country(os.path.join(inp, "piaac", name)), S); x["cty"] = c
        if c == "usa": us_emp = emp
        xs.append(x)
    x = pd.concat(xs, ignore_index=True)
    n_occ = len(x)
    x = x[x.isco.isin(list(pairs))]
    x = x.dropna(subset=[v for v in ORDER] + ["w"]).reset_index(drop=True)
    X, names = design(x, S["countries"])
    sw = np.ones(len(x)) if S["est_weight"] is None else x["w"].values
    fit = em(X, x.isco.astype(int).values, pairs, sw, S["glm_link"], S["em_scale"], S["tol"], S.get("em_on", "prob"))
    x["p"] = fit["F"](X @ fit["b"])
    res0 = {}
    log(f"pooled: employed with 2-digit ISCO {n_occ}, estimation sample {len(x)}, EM rounds {fit['it']}")
    u = x[x.cty == "usa"]
    res = dict(n_pooled=len(x), n_us=len(u), em_rounds=fit["it"], us_employed=us_emp)
    for g, lab in ((1, "female"), (0, "male")):
        s = u[u.gender == g]
        w = np.ones(len(s)) if S["share_weight"] is None else s["w"].values
        hi = (s.p >= S["cut"]).astype(float)
        if S["zero_for_missing"]:   # planted wrong aggregation (test T3): every US employed of this sex in the denominator
            res[f"share_{lab}"] = 100 * hi.sum() / (us_emp * len(s) / len(u))
        else:
            res[f"share_{lab}"] = 100 * np.average(hi, weights=w)
        res[f"mean_{lab}"] = float(np.average(s.p, weights=w)); res[f"n_{lab}"] = len(s)
    res["ratio"] = res["share_female"] / res["share_male"] if res["share_male"] > 0 else float("nan")
    res["coef"] = dict(zip(names, map(float, fit["b"])))
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    inp = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
    os.makedirs(out, exist_ok=True)
    r = run(inp, dict(DEFAULT))
    with open(os.path.join(out, "result.json"), "w") as fh:
        json.dump({k: v for k, v in r.items() if k != "coef"}, fh, indent=1)
    pd.Series(r["coef"]).rename("coefficient").to_csv(os.path.join(out, "coefficients.tsv"), sep="\t", index_label="variable")
    print(f"US women at high risk {r['share_female']:.2f} percent, men {r['share_male']:.2f}, ratio {r['ratio']:.3f}; "
          f"mean probability women {r['mean_female']:.3f}, men {r['mean_male']:.3f}; US n {r['n_us']}, pooled n {r['n_pooled']}")
