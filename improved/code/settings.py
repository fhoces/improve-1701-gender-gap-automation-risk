"""Every choice the paper leaves open, one switch each, with its place in the paper (see log/frozen.txt and out/choices.tsv)."""
S = dict(
    link_rule="distinct_soc",   # C1, p. 13-14: one duplicate per distinct SOC code in the 2-digit ISCO group ("pairs": per ISCO4 x SOC)
    income_var="EARNMTHALLDCL", # C3, Table A5 "Income decile": monthly earnings incl. bonuses, deciles
    skip_as_zero=True,          # C4: valid skip of a task item (non-users of a computer) = "never"
    countries="bel chl cze deu dnk esp fra gbr grc irl isr ita jpn kor ltu nld nor nzl pol sgp svk svn swe tur usa".split(),  # C5
    glm_link="logit",           # C6, p. 14: fractional binomial GLM
    em_scale=1.0,               # C7, p. 14: density of (p_hat - p) on the 0-1 scale (100 = percent scale)
    est_weight=None,            # C8: no survey weight in the estimation ("SPFWT0" to use it)
    share_weight="SPFWT0",      # C8: Table A6 shares weighted within the US (None = plain shares)
    em_on="prob",             # C7: the predicted probability enters the density ("index": diagnostic D7, added after the result)
    tol=1e-8,                   # C9, p. 14: largest change of an EM weight
    cut=0.70,                   # C10, Table A6 note
    shuffle_seed=None,          # test T1
    isco_from_1digit=False,     # test T2 (planted wrong merge key)
    zero_for_missing=False,     # test T3 (planted wrong aggregation)
)
