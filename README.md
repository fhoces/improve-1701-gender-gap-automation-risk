# Improvement of "Is Technology Widening the Gender Gap? Automation and the Future of Female Employment" (Brussevich, Dabla-Norris and Khalid)

IMF Working Paper 19/91, May 2019.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from public files to the paper's US shares of women and men at high risk of automation (Table A6). It runs
from end to end and misses the printed numbers. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://www.imf.org/en/publications/wp/issues/2019/05/06/is-technology-widening-the-gender-gap-automation-and-the-future-of-female-employment-46684.
  The authors published no code and no data for it. Section 2 of the report lists the places searched.
- **OECD PIAAC public-use files** (free, no sign-in), one CSV per country: https://webfs.oecd.org/piaac/cy1-puf-data/CSV/ (the US file is
  `prgusap1_2012.csv`; the 25 countries used are listed in `improved/inputs/SOURCES.tsv`).
- **Frey and Osborne (2013), The Future of Employment**, appendix table of 702 probabilities:
  https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf
- **US Bureau of Labor Statistics, ISCO-08 to 2010 SOC crosswalk**: https://www.bls.gov/soc/isco_soc_crosswalk.xls. The site refuses
  scripted downloads; open it in a browser and save it as `isco_soc_crosswalk.xlsx`.

## Running

Python 3 with numpy, pandas, scipy, openpyxl and PyMuPDF. From `improved/`, with the inputs in one folder as section 8 of the report says:

    python3 code/run_all.py <inputs folder>          # US shares at high risk, under ten seconds
    python3 test/check.py <inputs folder> out        # checks, tests that must fail, diagnostics, about fifteen minutes
