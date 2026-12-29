"""Checks against the printed targets (they live here only), the tests that must fail, and the diagnostics of log/frozen.txt.
Usage: python3 test/check.py <inputs folder> <out folder>"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from settings import S as DEFAULT
from run_all import run

T = dict(share_female=(9.46, 9.5, 1), share_male=(9.20, 9.2, 1))          # Table A6, US row; census digits 9.5 and 9.2
SIDE = dict(mean_female=(0.39, 2), mean_male=(0.39, 2), ratio=(1.03, 2))   # Table A6, US row


def ok(v, k):
    t, printed, dig = T[k]
    return abs(v - t) <= 0.04 * t and round(v, dig) == printed


def main(inp, out):
    lines = []
    def show(s): print(s, flush=True); lines.append(s)
    base = json.load(open(os.path.join(out, "result.json")))
    m = all(ok(base[k], k) for k in T)
    for k in T:
        show(f"MAIN {k}: ours {base[k]:.2f}, paper {T[k][0]} (census {T[k][1]}): {'PASSED' if ok(base[k], k) else 'FAILED'}")
    show(f"MAIN overall: {'MATCH' if m else 'MISS'}")
    for k, (t, d) in SIDE.items():
        show(f"side {k}: ours {base[k]:.3f}, paper {t}: {'PASSED' if round(base[k], d) == t else 'FAILED'}")
    show(f"side pooled N: ours {base['n_pooled']}, Table A5 65876 (diagnostic; our country set differs)")
    show(f"input check US employed: ours {base['us_employed']}, Table A1 3560: {'PASSED' if base['us_employed'] == 3560 else 'FAILED'}")
    runs = dict(
        T1_shuffled_probabilities=dict(shuffle_seed=1701), T2_wrong_merge_key=dict(isco_from_1digit=True),
        T3_wrong_aggregation=dict(zero_for_missing=True))
    diag = dict(D1_probit=dict(glm_link="probit"), D2_unweighted_shares=dict(share_weight=None), D3_spfwt0_in_estimation=dict(est_weight="SPFWT0"),
                D4_isco4_soc_pairs=dict(link_rule="pairs"), D5_earnhrdcl=dict(income_var="EARNHRDCL"), D6_em_percent_scale=dict(em_scale=100.0),
                D7_after_result_probit_index_spfwt0=dict(glm_link="probit", em_on="index", est_weight="SPFWT0"))
    for name, ch in list(runs.items()) + list(diag.items()):
        S = dict(DEFAULT); S.update(ch)
        try:
            r = run(inp, S, log=lambda s: None)
        except SystemExit as e:
            show(f"{name}: no result ({e}); " + ("must fail: FAILED as it should" if name.startswith("T") else "diagnostic")); continue
        both = all(ok(r[k], k) for k in T)
        tag = ("must fail: " + ("FAILED as it should" if not both else "PASSED, the test is weak")) if name.startswith("T") else "diagnostic"
        show(f"{name}: women {r['share_female']:.2f}, men {r['share_male']:.2f}, mean {r['mean_female']:.3f}/{r['mean_male']:.3f}, "
             f"EM rounds {r['em_rounds']}; {tag}")
    open(os.path.join(out, "checks.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
