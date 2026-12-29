"""Reading the inputs, the Table A5 regressors, the fractional GLM with the EM weights of Ibrahim (1990).
The reading of the Frey and Osborne table and of the BLS crosswalk, and the EM routine, come from the census project's code for
the improvement of "The Risk of Automation for Jobs in OECD Countries" (Arntz, Gregory and Zierahn 2016)."""
import os, re, sys
import numpy as np, pandas as pd, fitz
from scipy.stats import norm

TASKS = ("F_Q02A F_Q02B F_Q02C F_Q02D F_Q02E F_Q03A F_Q03B F_Q03C F_Q04A F_Q04B F_Q05A F_Q05B F_Q06B F_Q06C G_Q01A G_Q01D "
         "G_Q01E G_Q01F G_Q02B G_Q02D G_Q03C G_Q03H G_Q05C G_Q05G G_Q05H").split()      # the 25 task rows of Table A5
OTHER = "G_Q01B G_Q01C G_Q01G G_Q01H G_Q02A G_Q02C G_Q03B G_Q03D G_Q03F G_Q03G G_Q05A G_Q05D G_Q05E G_Q05F".split()
SCALE = {1: 0.0, 2: 1 / 30, 3: 1 / 7, 4: 4 / 7, 5: 1.0}
GROUPS = dict(age=list(range(2, 11)), edu=[2, 3], firm=[2, 3], inc=list(range(2, 11)))
ORDER = ["gender", "age", "edu", "num", "lit", "sector", "firm", "resp", "exp", "inc", "comp", "coop"] + TASKS + ["nochal", "train"]
LINKS = dict(logit=(lambda e: 1 / (1 + np.exp(-e)), lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2), probit=(norm.cdf, norm.pdf))


def need(path):
    if not os.path.exists(path):
        sys.exit("STOP, input missing: " + os.path.basename(path))
    return path


def frey_osborne(path):
    t = "\n".join(p.get_text() for p in fitz.open(need(path))); t = t[t.index("Computerisable"):]
    fo = pd.DataFrame(re.findall(r"(?m)^\s*(\d{1,3})\.\s+(0?\.?\d*\.?\d*)\s+(?:[01]\s+)?(\d\d-\d{4})", t), columns=["rank", "p", "soc"])
    fo["p"] = fo.p.astype(float); fo["rank"] = fo["rank"].astype(int)
    if list(fo["rank"]) != list(range(1, 703)) or fo.soc.duplicated().any() or not fo.p.is_monotonic_increasing:
        sys.exit("STOP: the printed list of 702 probabilities was not read completely")
    return fo


def pairs_by_isco2(cw_path, fo, rule):
    c = pd.read_excel(need(cw_path), dtype=str)
    c = pd.DataFrame(dict(soc=c["occ_code"].str.strip(), i4=c["ISCO-08 Code"].str.strip()))
    c["i2"] = c.i4.str[:2].astype(int)
    c = c.merge(fo[["soc", "p"]], on="soc")                       # SOC codes outside the 702 drop here
    if rule == "distinct_soc":
        c = c.drop_duplicates(["i2", "soc"])
    return {k: g.p.values for k, g in c.groupby("i2")}


def read_country(path):
    keep = set("C_D05 ISCO2C ISCO1C GENDER_R AGEG5LFS B_Q01A EDCAT7 D_Q03 D_Q06A D_Q08A D_Q12C G_Q04 F_Q01B F_Q07A F_Q07B SPFWT0 "
               "EARNMTHALLDCL EARNHRDCL".split() + TASKS + OTHER + [f"PV{p}{i}" for p in ("LIT", "NUM") for i in range(1, 11)])
    d = pd.read_csv(need(path), low_memory=False, usecols=lambda v: v.upper() in keep, dtype=str)
    d.columns = d.columns.str.upper()
    return d


def variables(d, S):
    n = lambda v: pd.to_numeric(d[v], errors="coerce") if v in d else pd.Series(np.nan, index=d.index)
    f = lambda q, cond: pd.Series(np.where(q.isna(), np.nan, cond), index=q.index, dtype=float)
    x = pd.DataFrame(index=d.index)
    x["gender"] = n("GENDER_R") - 1; x["age"] = n("AGEG5LFS")
    if n("B_Q01A").notna().any():
        b = n("B_Q01A"); x["edu"] = np.select([b <= 4, b <= 11, (b <= 14) | (b == 16)], [1, 2, 3], np.nan)  # 16 = ISCED 5A/6 without distinction (high); 15 = foreign, missing
    else:
        x["edu"] = n("EDCAT7").map({1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 3, 7: 3})
    for k, p in dict(lit="LIT", num="NUM").items():
        x[k] = pd.concat([n(f"PV{p}{i}") for i in range(1, 11)], axis=1).mean(axis=1, skipna=False)
    x["sector"] = f(n("D_Q03"), n("D_Q03") > 1); x["firm"] = n("D_Q06A").map({1: 1, 2: 2, 3: 2, 4: 2, 5: 3})
    x["resp"] = n("D_Q08A") - 1; x["exp"] = f(n("D_Q12C"), n("D_Q12C") >= 5)
    x["inc"] = n(S["income_var"]).where(n(S["income_var"]).between(1, 10))
    x["comp"] = n("G_Q04") - 1; x["coop"] = n("F_Q01B")
    x["nochal"] = n("F_Q07A") - 1; x["train"] = n("F_Q07B") - 1
    cols = []
    for v in TASKS + OTHER:
        s = n(v).map(SCALE)
        if S["skip_as_zero"]:
            s = s.where(d[v].str.strip() != "V", 0.0)
        cols.append(s.rename(v))
    h = pd.concat(cols, axis=1)
    x[TASKS] = h[TASKS].div(h.sum(axis=1, skipna=False).replace(0, np.nan), axis=0)
    x["isco"] = n("ISCO2C")
    if S["isco_from_1digit"]:
        x["isco"] = n("ISCO1C") * 10 + 1
    x["w"] = n("SPFWT0")
    emp = n("C_D05") == 1
    return x[emp & n("ISCO2C").between(11, 96)], int(emp.sum())


def design(x, countries):
    cols, names = [np.ones(len(x))], ["constant"]
    for v in ORDER:
        if v in GROUPS:
            for g in GROUPS[v]:
                cols.append((x[v].values == g).astype(float)); names.append(f"{v}{g}")
        else:
            cols.append(x[v].values.astype(float)); names.append(v)
    for c in countries[1:]:
        cols.append((x["cty"].values == c).astype(float)); names.append("cty_" + c)
    return np.column_stack(cols), names


def em(X, xi, pairs, sw, link, scale, tol, on="prob"):
    """Fractional GLM fitted in rounds. A worker's duplicate lines enter through their weighted mean (the quasi-likelihood score is
    linear in y, so this equals the fit on the duplicated data). Weight of a duplicate: normal density of (predicted probability -
    its probability), divided by the worker's sum (p. 14 of the paper)."""
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    F, f = LINKS[link]; k = np.abs(X).max(axis=0); k[k == 0] = 1; Z = X / k; b = np.zeros(X.shape[1]); w = 1 / J[idx]
    for it in range(1, 501):
        t = np.bincount(idx, w * y)
        for _ in range(200):
            e = Z @ b; m = np.clip(F(e), 1e-12, 1 - 1e-12); d = f(e); v = m * (1 - m)
            s = np.linalg.solve(Z.T @ (Z * (sw * d * d / v)[:, None]), Z.T @ (sw * d * (t - m) / v)); b = b + s
            if np.abs(s).max() < 1e-10: break
        else: sys.exit("STOP: the model did not converge")
        pr = (F(Z @ b) if on == "prob" else Z @ b)[idx]   # on='index': the linear index (diagnostic D7 only)
        q = -.5 * (scale * (pr - y)) ** 2; q = q - np.maximum.reduceat(q, np.r_[0, np.cumsum(J)[:-1]])[idx]
        q = np.exp(q); nw = q / np.bincount(idx, q)[idx]; c = np.abs(nw - w).max(); w = nw
        if c < tol: return dict(b=b / k, F=F, it=it)
    sys.exit("STOP: the weights did not converge")
