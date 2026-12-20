# Data log

| Dataset | Source URL | Format | Resolution | Status (definitive/provisional) | Licence | Date accessed | Worked? | Notes/errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ABG 1-min X,Y,Z,F, 1-31 May 2024 (single request) | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | none | 1 minute | n/a | n/a | 2026-12-19 | No | Start 2024-05-01, duration 31, Best available: download did not complete. Cause as reported by team member: network connection problem on our side, not an error from the site. Not retried; used 10 and 11 day chunks instead |
| ABG 1-min X,Y,Z,F, 20-30 Apr 2024 | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240420vmin.min) | 1 minute | reported (header: from INTERMAGNET reported data file, final data later; Data Type Variation; published 2024-05-01) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes | 11 days, 15840 rows, no missing values; April, not needed for May baseline; marker 99999.00 |
| ABG 1-min X,Y,Z,F, 30 Apr to 9 May 2024 | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240430vmin.min) | 1 minute | reported (header: Data Type Variation; published 2024-05-10; source IIG) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes, partial | 14400 rows; all of 1 May missing (1440 rows of 99999), a second file confirming the gap; not used in the analysis |
| ABG 1-min X,Y,Z,F, 1-10 May 2024 | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240501vmin.min) | 1 minute | reported (header: from INTERMAGNET reported data file, final data later; Data Type Variation; published 2024-05-13) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes, partial | 14400 rows; all of 1 May missing (1440 rows of 99999); header Source of Data says Kyoto University, not IIG; header comment lines differ from the other files; values identical to the other files where they overlap |
| ABG 1-min X,Y,Z,F, 9-14 May 2024 (6-day test window) | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240509vmin.min) | 1 minute | reported (plot title: reported; header: from INTERMAGNET reported data file, final data later; Data Type Variation; published 2024-05-15) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes, partial | 8640 rows; marker 99999.00; all of 13 May missing; XYZF so compute H; storm visible from late 10 May; overlaps the month chunks; a second download (abg20240509vmin_1.min) is byte-identical |
| ABG 1-min X,Y,Z,F, 11-20 May 2024 | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240511vmin.min) | 1 minute | reported (header: from INTERMAGNET reported data file, final data later; Data Type Variation; published 2024-05-21) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes, partial | 14400 rows; all of 13 May missing (1440 rows of 99999), also missing in the 9-14 May file, so the gap is in the source |
| ABG 1-min X,Y,Z,F, 21-31 May 2024 | https://imag-data.bgs.ac.uk/GIN_V1/GINForms2 | IAGA-2002 .min (abg20240521vmin.min) | 1 minute | reported (header: from INTERMAGNET reported data file, final data later; Data Type Variation; published 2024-06-03) | INTERMAGNET, see Licences and citations | 2026-12-19 | Yes | 15840 rows, no missing values; marker 99999.00 |
| Kp 3-hourly, 1-31 May 2024 (kpdata.txt) | https://kp.gfz.de/kpdata?startdate=2024-05-01&enddate=2024-05-31&format=kp2#kpdatadownload-66 | text, one line per 3-hour interval: YYYY MM DD hh.h hh._m days days_m Kp ap D | 3-hourly | definitive (flag D = 1 on all 248 rows; D=1 means Kp definitive per GFZ format file Kp_ap.txt) | GFZ, CC BY 4.0, see Licences and citations | 2026-12-19 | Yes | 248 rows (31 x 8); no missing values (missing code would be -1); Kp 7.667 at 15 UT on 10 May; Kp 9.000 in the 00 UT and 09 UT intervals on 11 May |
| International quiet and disturbed days 2024 (QD_days2024.txt) | https://datapub.gfz.de/download/10.5880.Kp.0001/Quiet_Disturbed_Days/QD_days2024.txt | text table | monthly | as published by GFZ (derived from Kp) | GFZ, CC BY 4.0, see Licences and citations | 2026-12-19 | Yes | May 2024 row as printed: Q1-Q10 = 22 28 9 4K 25 8 29 20 7 14; D1-D5 = 11 10 12 2 13. Neither 1 May nor 13 May is a quiet day. 4K = K flag |
| Dst hourly, May 2024 (dst_2024_05.txt) | https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202405/index.html | text table, fixed-width | hourly | PROVISIONAL (page header; page last updated 2025-01-28 05:47 UT) | Kyoto: non-commercial only, see Licences and citations | 2026-12-19 | Yes | 31 days; minimum -406 nT on 11 May (column 3 = 02-03 UT); run-together numbers on 10 May so parse by regex or 4-character columns; downloaded by Jitesh Kumar S |
| SYM-H / ASY-H 1-min, May 2024 (symh_2024_05.txt) | https://wdc.kugi.kyoto-u.ac.jp/aeasy/index.html | IAGA-2002 text, columns ASY-D ASY-H SYM-D SYM-H | 1 minute | Provisional (header Data Type line); converted to IAGA2002 by WDC Kyoto 2026-12-19 | No terms stated; treated as non-commercial, see Licences and citations | 2026-12-19 | Yes | 44640 rows, no missing values; minimum -518 nT at 2024-05-11 02:14 UT; 15 non-data lines at top; may be built partly from Alibag, so timing reference only; downloaded by Jitesh Kumar S |

## Files in data_check/raw (all unedited)
Needed: abg20240501vmin.min, abg20240511vmin.min, abg20240521vmin.min (main ABG files, 1-31 May); kpdata.txt; QD_days2024.txt; dst_2024_05.txt; symh_2024_05.txt.
Kept as evidence, not used: abg20240420vmin.min (20-30 Apr), abg20240430vmin.min (30 Apr to 9 May; 1 May blank here too), abg20240509vmin.min (9-14 May test window, overlaps), abg_20240509_pt1m_1.cdf (ImagCDF test download).
Duplicates deleted: abg20240420vmin_1.min, abg20240501vmin_1.min, abg20240511vmin_1.min, abg20240521vmin_1.min, abg20240509vmin_1.min (all byte-identical to the file without _1).
Not in raw: data_log.md and data_log_jitesh.md (Jitesh's original log, unedited).

## Coverage summary (ABG, May 2024)
Usable: 2-12 May and 14-31 May. Missing in the source: 1 May and 13 May. 1 May is blank in two independent files (1-10 May with source Kyoto University, and 30 Apr to 9 May with source IIG); 13 May is blank in two files (9-14 May and 11-20 May).
Total ABG rows for 1-31 May across the three month files: 44,640. Of these, 2,880 minutes are the missing-value marker 99999 (all of 1 May and all of 13 May). Raw files are unedited. Where files overlap, values are identical (0.0 nT difference over 7,200 overlapping rows); no steps at the file joins.
Time in all files is UTC. Columns are ABGX, ABGY, ABGZ, ABGF (no H column; H is computed as the square root of X squared plus Y squared; headers say Reported XYZF, X north, Y east).
Data state: only "reported" data exists for May 2024. Definitive and quasi-definitive plots were empty when tried. According to the BGS web-service documentation (read 2026-12-19), "reported" (variometer) data is newly recorded data without a baseline, and it is a historic type that providers have been asked to stop sending. We therefore use only differences from a quiet-day curve, never the absolute level of H.
Header length is 20-21 lines; the first data row follows the line starting with DATE.
Baseline days (GFZ quiet days Q1-Q5): 22, 28, 9, 4, 25 May. All five are present in the ABG data.
Storm timeline from the files (UT): Kp 7.667 in the 15-18 interval on 10 May; SYM-H sudden-impulse peak +88 nT at 17:15 on 10 May; SYM-H minimum -518 nT at 02:14 on 11 May; Dst (provisional) minimum -406 nT in the 02-03 hour of 11 May; Kp 9.000 in the 00-03 and 09-12 intervals on 11 May.

## Validation checks (2026-12-19, Team A, unofficial)
Residual = Alibag H minus the mean daily curve (minute by minute) of GFZ quiet days 22, 28, 9, 4, 25 May.
File joins: overlapping rows identical to 0.0 nT (7,200 rows); join jumps 4.3 nT (11 May 00:00, during the storm; 99th percentile minute change is 6.1 nT) and -0.2 nT (21 May); no steps.
Baseline from four quiet days, tested on the fifth: RMS 10-18 nT. Quiet days outside the baseline (8, 7, 29, 20, 14 May): RMS 9, 11, 23, 17, 39 nT.
Daily mean residual vs daily mean Dst: r = 0.97 (10 quiet days), 0.98 (26 usable days excluding 10-13 May). Offsets track the slow Dst level; partly circular if Alibag feeds Dst.
Hourly residual vs Dst: 10-12 May r 0.95, RMS 40 nT; 2 May r 0.88, RMS 23 nT; 16 May r 0.92, RMS 8 nT; 17 May r 0.78, RMS 17 nT.
11 May gap (residual minus Dst): about +35 to +55 nT (less negative) at 00-07 UT, about -60 to -145 nT at 09-16 UT, within about 20 nT from 17 UT. Cause not tested; reported as unexplained.
SYM-H may include Alibag: timing reference only.
Quiet-day flag K (day 4): Ap <= 6 but one Kp > 3, or two Kp > 2+ (GFZ data description). Day 4 is still on GFZ's official list, so it is used.
Software check: storm_data.py reproduces every number above (44,640 ABG minutes, 2,880 missing, 248 Kp rows, Dst minimum -406, SYM-H minimum -518 at 02:14) via check_storm_data.py.

## Other stations
TIR (Tirunelveli): not found. Searched the INTERMAGNET Data Viewer "Observatory Details" page (imag-data.bgs.ac.uk) for "TIR": 0 of 0 matches, so neither the code nor the name is registered with the portal. Checked 2026-12-19. TIR is not available through INTERMAGNET. Other sources (SuperMAG, IIG / WDC Mumbai): not tried.
Decision: project uses Alibag only. The "EEJ effect" label becomes "daily (Sq) variation"; the station comparison step is dropped. Tirunelveli is listed as a limitation and future work.

## Station networks of the comparison indices (checked 2026-12-19 in Kyoto documents)
Dst: Hermanus, Kakioka, Honolulu and San Juan (https://wdc.kugi.kyoto-u.ac.jp/dstdir/dst2/onDstindex.html). The provisional Dst page's acknowledgement also names Alibag [IIG] but gives no role. [VERIFY]
SYM-H: the method document (https://wdc.kugi.kyoto-u.ac.jp/aeasy/asy.pdf) lists Alibag among 11 candidate stations, six used per month. The May 2024 combination is not stated there. [VERIFY at http://wdc.kugi.kyoto-u.ac.jp/asyplot/ or by email to wdc-service@kugi.kyoto-u.ac.jp]
Dst hour columns: column 1 is the 00:00-01:00 UT average, so column 3 is 02:00-03:00 UT. The -406 nT minimum on 11 May is in the 02-03 UT hour.
Baseline method: Dst and SYM-H both subtract an average daily curve built from the international five quietest days. Ours is simpler (no secular-variation fit).

## Licences and citations

### INTERMAGNET (all ABG files above)
Page where I downloaded: https://imag-data.bgs.ac.uk/GIN_V1/GINForms2
Page where I read the conditions: https://intermagnet.org/data_conditions.html (date read: 2026-12-19)
Source of Data in file headers: Indian Institute of Geomagnetism (Kyoto University for the 1-10 May file)
Is IIG on the page's exception list? No. The exception table lists only BCMT (IPGP and EOST) and Geoscience Australia; ABG is not listed. Checked 2026-12-19.
Embargo check: ABG row on the Observatory Details page of the INTERMAGNET Data Viewer (imag-data.bgs.ac.uk): data embargo 0 hours, plot embargo 0 hours, no notes. Checked 2026-12-19.
Conditions of use (exact wording): Unless otherwise noted, data downloaded through INTERMAGNET is licensed under a Creative Commons Attribution-NonCommercial 4.0 International License. A list of institutes with different license conditions is given at the end of this page. The data made available through INTERMAGNET are provided for non-commercial use. For commercial use or sale or bulk distribution to third parties please obtain written permission from the institute operating the observatory and their contact person.
Acknowledgement template used (template 2, filled in): The results presented in this paper rely on the data collected at Alibag. We thank the Indian Institute of Geomagnetism, for supporting its operation and INTERMAGNET for promoting high standards of magnetic observatory practice (www.intermagnet.org).
Note: non-commercial use only. Commercial use or distribution needs written permission from the operating institute (IIG).

### GFZ Potsdam (Kp, quiet days)
Date accessed: 2026-12-19. Downloaded by: Team A.
Files: kpdata.txt (request URL in the table) and QD_days2024.txt (unedited, saved from the URL in the table).
Kp status: definitive. The last column D is 1 on all 248 rows; GFZ's format description (https://kp.gfz.de/app/format/Kp_ap.txt, read 2026-12-19) defines D=1 as Kp definitive.
Licence: CC BY 4.0, stated in the header of QD_days2024.txt and in GFZ's format description. (Sunspot numbers in some GFZ files have a different licence, CC BY-NC 4.0, but we do not use them.)
GFZ asks users to name GFZ Helmholtz Centre for Geosciences as the data source (https://kp.gfz.de/en/about-kp, read 2026-12-19).
Citations requested by GFZ (both):
- Matzka, J., Bronkalla, O., Tornow, K., Elger, K., Stolle, C., 2021. Geomagnetic Kp index. V. 1.0. GFZ Data Services. https://doi.org/10.5880/Kp.0001
- Matzka, J., Stolle, C., Yamazaki, Y., Bronkalla, O., Morschhauser, A., 2021. The geomagnetic Kp index and derived indices of geomagnetic activity. Space Weather. https://doi.org/10.1029/2020SW002641
Quiet days are taken from GFZ's list as printed. We did not choose them.

### Kyoto WDC (Dst, SYM-H)
Downloaded by: Jitesh Kumar S, 2026-12-19 10:55 UTC. His original log is kept unedited as data_log_jitesh.md. Team A re-checked both files with a script on 2026-12-19: Dst minimum -406 nT; SYM-H 44640 rows, minimum -518 nT at 02:14 UT on 11 May, no missing values.
Dst: page https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202405/index.html; terms and acknowledgement page https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/index.html (read 2026-12-19). The page says the provisional index is calculated from data screened visually for artificial noise.
Dst terms (verbatim): "Note! These data are only for non-commercial purpose."
Dst acknowledgement: full verbatim wording is in data_log_jitesh.md (section "Dst (provisional)", line "Acknowledgement (verbatim)"). In short, it thanks the observatories Kakioka (JMA), Honolulu and San Juan (USGS), Hermanus (RSA) and Alibag (IIG), plus NiCT and INTERMAGNET.
SYM-H: page https://wdc.kugi.kyoto-u.ac.jp/aeasy/index.html; PDF https://wdc.kugi.kyoto-u.ac.jp/aeasy/asy.pdf (checked 2026-12-19). No terms of use or citation rule found. Treated as non-commercial use only until Kyoto confirms. [VERIFY with wdc-service@kugi.kyoto-u.ac.jp if used beyond the competition]

### Our own attribution (for README and app footer)
Magnetic data: Alibag (ABG) 1-minute data, reported (provisional, no baseline applied), via INTERMAGNET; we thank the Indian Institute of Geomagnetism and INTERMAGNET. Non-commercial use (CC BY-NC 4.0).
Kp and quiet days: GFZ Helmholtz Centre for Geosciences (CC BY 4.0); cite the two GFZ references above.
Dst and SYM-H indices: World Data Center for Geomagnetism, Kyoto (provisional values; non-commercial use).
All data is preliminary and may be revised. Educational and approximate, not an official index.

### Limits panel wording (for the app)
Our residual follows the timing and rough shape of Dst and SYM-H. Dst is built from four stations outside India; SYM-H uses a changing set of six mid-latitude stations that may include Alibag, so it is a timing reference, not independent validation. Alibag data is "reported" (no baseline applied) and provisional; we use only differences from a quiet-day curve. This is educational and approximate, not an official index. Data for 1 and 13 May is missing in the source.

## Hosted app data plan (decided 2026-12-19)
The hosted app must open without a login and cannot read the team's laptop folder, and raw data must not be committed.
- Alibag: fetched at app start from the INTERMAGNET web service (GetData, format iaga2002, minute data, up to 366 days per request; documented at https://imag-data.bgs.ac.uk/GIN_V1, read 2026-12-19). Files go to a temporary cache, never to the repo. Implemented in storm_data.fetch_abg_files(); tested only with a simulated network (the sandbox cannot reach the service), so TEST ON THE HOSTED APP.
- Kp and quiet days: CC BY 4.0, may be bundled in the repo (folder app_data/) with attribution and both citations.
- Dst: team decision needed (tiny file, non-commercial terms, redistribution not addressed). SYM-H: not bundled (3 MB, terms not stated). The code runs without either and omits those checks.
- Fallback if the web service fails: the app must show a clear message, not an error page (storm_data.ABGUnavailable).
- Emails to IIG and Kyoto drafted; status: (sent yes/no, date). Do not wait for replies.

## Competition rules that affect the data and the app (source: ATLAS_Hackathon_2026___Prompt_to_Product.pptx, read 2026-12-19)
Topic: Science, SC5 Climate and Space Data Explorer. Data rule: public or made-up data only; no personal data.
Submission package: PDF, public prototype link (must open without a login), AI and development log, pitch video of 60-90 seconds.
Deductions: missing or retrospective AI log caps AI score at 5/20; prototype needing a login or failing to open caps Prototype Quality at 5/20; video outside 60-90 seconds scores 0/5 for Pitch; pre-built or copied work can lead to disqualification after review.
Rubric (100): Problem Understanding 15, Innovation and Originality 20, Use of AI and Technology 20, Prototype Quality 20, Design and UX 10, Research and Evidence 10, Pitch 5.
Open question: the deck says both a 48-hour build window and (in its notes) a 40-minute build inside a 90-minute challenge. Confirm the real window and start time with the organisers or faculty. [VERIFY]

## Repo and open questions
- Repo https://github.com/atheris4200-stack/storm-or-not is Public (seen 2026-12-19). File list then: .gitignore, README.md, ai_log.md, app.py, requirements.txt. No data files.
- Live app: https://storm-or-not-lab.streamlit.app/ (Team A could not open it from its tools). Check in a private window: opens without login, shows real data, no errors. [VERIFY]
- .gitignore on GitHub: add data/, raw/, data_check/, *.min, *.cdf (confirm done: yes/no)
- AI log: must be written as we go, dated, and list every AI tool used. Do not backfill.
- User tests: 3 people minimum, results in the log. (done: yes/no)
- Commercial elements in the competition or organisation? (all sources are non-commercial licences)
