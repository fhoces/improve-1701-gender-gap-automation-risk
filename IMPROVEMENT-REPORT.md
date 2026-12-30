# Improvement report: Is technology widening the gender gap? (US shares at high risk of automation)

| | |
|---|---|
| Study | Is Technology Widening the Gender Gap? Automation and the Future of Female Employment |
| Authors | Mariya Brussevich, Era Dabla-Norris and Salma Khalid, 2019 |
| Version used | IMF Working Paper 19/91, May 2019, https://www.imf.org/en/publications/wp/issues/2019/05/06/is-technology-widening-the-gender-gap-automation-and-the-future-of-female-employment-46684 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: the chain runs from public files and the main number misses; mark "our code, from public files; main number missed" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 6.10 dollars at API list prices: 2.59 for the searches, the code and its checks and 3.51 for the second check and this repository |

## 1. Summary
The authors published no code and no data, and the paper leaves the link between occupation codes and the stopping rule of its estimation unstated. This repository rebuilds the whole chain from public files: the OECD PIAAC public-use files of 25 countries, the Frey and Osborne probabilities and the US Bureau of Labor Statistics crosswalk of occupation codes, with every open choice fixed in writing before the first run. It runs from end to end, but it misses the paper's US shares: 13.25 percent of women and 21.90 percent of men at high risk, against 9.46 and 9.20 in Table A6.

## 2. What the authors published
The paper and its IMF page. No code, data or supplementary file. Places searched for the census score (22 and 23 December 2026): the IMF page and its list of files, the IMF eLibrary (refused the script), GitHub, Zenodo, OSF and openICPSR (server errors), Harvard Dataverse (refused the script), Hugging Face, Crossref and web searches: nothing. Searched again on 29 December 2026: the IMF page (no link to data or code), GitHub repositories by title and by author (none), DataCite by title, authors and DOI (none).

## 3. What was improved
Code in `code/` that goes from the public files to the main number in one command. It reads the PIAAC answers of employed workers in 25 countries, builds the regressors listed in Table A5 of the paper, links each worker's 2-digit ISCO-08 occupation to every Frey and Osborne occupation (SOC 2010) of that group through the BLS crosswalk, and fits the paper's expectation-maximization loop: a fractional generalized linear model whose duplicate lines are reweighted by the normal density of the gap between predicted and listed probability (page 14 of the paper). It then gives the share of US women and men with a predicted probability of at least 0.70.

The reading of the Frey and Osborne table, the reading of the crosswalk and the loop itself come from the census project's earlier improvements of two studies by Arntz, Gregory and Zierahn, whose method this paper applies: https://github.com/fhoces/improve-394-revisiting-risk-of-automation and https://github.com/fhoces/improve-575-risk-of-automation-oecd-countries. The regressors, the pooled sample with country fixed effects and the weights rule are new here.

`test/` holds the checks against the printed numbers, three tests that must fail and seven diagnostics.

## 4. How it was checked
- Input check: the number of employed workers in each public-use file equals Table A1 of the paper (3,560 in the US; one country differs by one). The authors used the same samples; for Austria, Canada, Estonia and Finland they also had 2-digit occupations, which the public files do not carry.
- Main number, US women: ours 13.25, paper 9.46: missed. US men: ours 21.90, paper 9.20: missed. Before the second check's fix (below): 13.30 and 22.40.
- Side numbers: US mean probability 0.486 for women and 0.521 for men, paper 0.39 and 0.39: missed. Ratio of shares 0.61, paper 1.03: missed. Pooled sample 70,683 workers, paper 65,876 (the country sets differ).
- Tests that must fail, all failed as they should: probabilities shuffled across occupations (0.00 and 0.00); a wrong merge key at the 1-digit level (8.65 and 15.66); a wrong denominator (9.68 and 16.08).
- Diagnostics, never candidates for the result: probit link 12.79 and 20.87; plain shares 12.38 and 20.56; survey weights in the estimation 10.48 and 19.84; one line per pair of 4-digit ISCO and SOC codes 10.76 and 15.53; hourly earnings deciles 14.37 and 20.87; the weights density on the percent scale 18.28 and 25.69 (305 rounds; before the fix it did not converge in 500); the form that fits the coefficients of Arntz, Gregory and Zierahn best (added after the result) 8.04 and 15.97.
- A run from a clean copy gives the same output.
- A second check by a new agent (29 December 2026) wrote its own version of the main step from the paper and the frozen choices before reading this code. With the same codings it gives the same numbers (13.30 and 22.40, pooled sample 69,145). It found one error: education code 16 (ISCED 5A or 6 without distinction, used for 1,903 workers in the United Kingdom and 13 in France) was set to missing, so these workers left the sample. Coded as high education, the US shares moved from 13.30 to 13.25 for women and from 22.40 to 21.90 for men; the diagnostics below are those after the fix. A planted error (unemployed workers kept) was caught by the input check. Other readings of the link (broad and older SOC codes of the Frey and Osborne list filled in) and of the weights (the normal density scaled by the residual spread) leave the US mean at 0.48 to 0.51; none brings it near 0.39.

## 5. What it does not do
It does not reproduce the paper's US numbers. In every variant men come out well above women, while the paper finds them nearly equal. The mean predicted probability (about 0.49) stays near the plain average of the Frey and Osborne probabilities linked to each worker's occupation group, well above the paper's 0.39. On the 0 to 1 scale the weights the paper describes move on average by less than 4 percent from equal shares (at most by about 30 percent), so the loop cannot pull the mean down; with a fractional logit model and a constant, the mean prediction equals the mean of the weighted target. No reading of the link or of the weights tried here closes the gap. Other steps the paper does not print may matter too: the US may have been estimated with one of the three other models (page 14, footnote 13), and the pooled sample includes countries whose public files have no 2-digit occupation. It also does not rebuild the other three models of the paper, the 29 other countries of Table A6, or the robustness index of Brynjolfsson, Mitchell and Rock.

## 6. Choices the paper does not state
All are fixed in `code/settings.py` and listed in `out/choices.tsv`, with the page of the paper.
- Link between classifications: 2-digit ISCO-08, then every 4-digit code of the group, then its SOC 2010 codes in the BLS crosswalk; one duplicate line per distinct SOC code with a probability. Crosswalk codes that are not among the 702 drop out, among them physicians, registered nurses and postsecondary teachers, which the Frey and Osborne list gives under broader or older codes; filling them in moves the US shares by less than one point (second check).
- Model: the Table A5 regressors for every country, the US included, since it is the only model whose regressors are printed; coded as Arntz, Gregory and Zierahn define them.
- Income deciles: monthly earnings with bonuses, deciles within country.
- Workers who do not use a computer keep the value "never" for computer tasks.
- Education: ISCED 3C short (code 4) counted as low, as in the OECD's own grouping; foreign qualifications (code 15) missing.
- Sample: employed with a 2-digit occupation and complete answers (the self-employed are not asked about firm size, managing staff or the experience required, so they leave the sample), pooled over the 25 countries whose public file has 2-digit occupations (Austria, Canada, Estonia and Finland do not; Cyprus has no file at the OECD address).
- Link function: logit; probabilities on the 0 to 1 scale; the predicted probability enters the weights.
- Survey weights: none in the estimation; the final weight for the US shares.
- Stopping rule: the largest change of any weight below 1e-8, at most 500 rounds.

## 7. How to get the data
- OECD PIAAC public-use files, CSV, free without sign-in: https://webfs.oecd.org/piaac/cy1-puf-data/CSV/ (one file per country; the US file is prgusap1_2012.csv).
- Frey and Osborne (2013), The Future of Employment, appendix table, free: https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf
- US Bureau of Labor Statistics, ISCO-08 to 2010 SOC crosswalk: https://www.bls.gov/soc/isco_soc_crosswalk.xls. The site refuses scripted downloads; open it in a browser. The copy used here came from a public replication package of another study.
The repository holds no data.

## 8. How to run it
Python 3 with numpy, pandas, scipy, openpyxl and PyMuPDF. Put the inputs in one folder: the PIAAC files in its subfolder `piaac/`, the Frey and Osborne PDF as `frey_osborne_2013.pdf` and the crosswalk as `isco_soc_crosswalk.xlsx` beside it (see `inputs/SOURCES.tsv`). From the folder `improved/`:

    python3 code/run_all.py <inputs folder>          # the main number, under ten seconds
    python3 test/check.py <inputs folder> out        # checks, tests that must fail, diagnostics, about fifteen minutes

## 9. Files
`improved/code/` (settings, model, run), `improved/test/` (checks against the printed numbers, tests that must fail, diagnostics), `improved/out/` (result, coefficients, checks, choices), `improved/log/frozen.txt` (the choices written before the first run, with the clock), `improved/inputs/SOURCES.tsv` (each input with its address and checksum; the inputs themselves are not included).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
