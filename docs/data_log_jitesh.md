```
# Data check 3: Kyoto WDC
```

```
Date and time (UTC): 2026-12-19 10:55
Done by: Jitesh Kumar S
```

```
## Kyoto WDC: Dst
- Page URL: https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202405/index.html
- Version label as printed on the page: Hourly Equatorial Dst Values
(PROVISIONAL), MAY 2024, unit=nT, UT
```

```
- Page last updated (as printed): 2025-01-28 05:47 UT
```

```
- Data contact on page: Dr. Shun Imajo, wdc-service@kugi.kyoto-u.ac.jp
- Notes at top of page (verbatim): none found on the monthly page (checked top
and bottom)
```

```
- File saved: raw/dst_2024_05.txt
- Check (script-verified): all 31 days parse to 24 values each; minimum = -406
nT, day 11, hour column 3
```

```
## Kyoto WDC: SYM-H
```

```
- Page URL: https://wdc.kugi.kyoto-u.ac.jp/aeasy/index.html
- Request: start 2024-05-01 00:00 UT, duration 31 days, ASY and SYM output,
IAGA2002-like format
- File header (verbatim): Format IAGA-2002; Source of Data WDC for Geomagnetism,
Kyoto; Station Name ASY/SYM Indices; Reported ASY-D,ASY-H,SYM-D,SYM-H; Data
Interval Type 1-minute; Data Type Provisional
- Header stamp: "Converted to IAGA2002 format by WDC for Geomagnetism, Kyoto.
2026-12-19"
```

```
- Resolution: 1 minute (confirmed from header)
- Column layout: DATE TIME DOY ASY-D ASY-H SYM-D SYM-H; SYM-H is the last column
(confirmed from header)
```

```
- File saved: raw/symh_2024_05.txt
- First row: 2024-05-01 00:00:00; last row: 2024-05-31 23:59:00
- Check (script-verified): whole-file SYM-H minimum = -518 nT at 2024-05-11
02:14 UT. Sudden impulse: peak +88 nT at 2024-05-10 17:15 UT. 44,640 rows = 31 x
1440, no gaps, no duplicates, no sentinel values.
```

```
## Problems or surprises
```

```
- Dst table is fixed-width: 3-digit negatives run together (day 10, hours 19-
24). Parse by 4-char columns, not whitespace.
- Provisional Dst min is -406 nT. Another source quoted -412 nT (likely
different version). [VERIFY]
```

- `Dst hour columns are labelled 1-24; confirm whether column 1 means 00-01 UT. [VERIFY] - SYM-H is Provisional, like the Dst. Both are preliminary and may be revised by Kyoto.` 

```
- SYM-H (1-minute) and Dst (hourly) have different time resolution and station
sets, so they will not match exactly. Compare timing and shape, not exact
values.
```

- `SYM-H file has 15 non-data lines (header plus column-name line) at the top; a parser must skip them.` 

- `Cross-check: hourly mean of SYM-H vs hourly Dst, r = 0.994 for May 2024; both minima in the 02:00 hour on 11 May (Dst -406, SYM-H hourly mean -436). Wholemonth correlation is dominated by the storm, so it does not prove the hour convention.` 

- `Acknowledgment thanks Alibag [IIG], so Alibag data may feed Dst. Validating an Alibag residual against Dst could be partly circular. [VERIFY via Kyoto "On Dst index" page]` 

# `## Licences and citations` 

# `### Dst (provisional)` 

```
- Source: https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/index.html
- Date copied: 2026-12-19
```

```
- Terms (verbatim): "Note! These data are only for non-commercial purpose."
```

- `Acknowledgement (verbatim): "Acknowledgments: We thank the geomagnetic` 

```
observatories (Kakioka [JMA], Honolulu and San Juan [USGS], Hermanus [RSA],
Alibag [IIG]), NiCT, INTERMAGNET, and many others for their cooperation to make
the provisional Dst index available."
```

```
- Description on page: "The provisional Dst index is calculated from geomagnetic
field data which were visually screened for artificial noises."
- Contact: Dr. Shun Imajo, wdc-service@kugi.kyoto-u.ac.jp
- Other pages checked with no licence text:
```

```
https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202405/index.html,
https://wdc.kugi.kyoto-u.ac.jp/index.html
```

# `### ASY/SYM (SYM-H)` 

```
- Source: "On ASY/SYM Indices" PDF, linked from
https://wdc.kugi.kyoto-u.ac.jp/aeasy/index.html
```

```
- PDF URL (from address bar): https://wdc.kugi.kyoto-u.ac.jp/aeasy/asy.pdf
- Date checked: 2026-12-19
```

- `Searched the PDF for "non-commercial", "cite", "acknowledg" and "reference". Found only an "Acknowledgments" page and a "References" list.` 

```
- Acknowledgments page: a data book credit list dated February 2010 (authors T.
Iyemori, M. Takeda, M. Nose, Y. Odagi, H. Toh). It thanks the observatories that
supplied data, including the Indian Institute of Geomagnetism (ABG), and
mentions JSPS grants 208041 and 218046. It is not a licence or usage rule.
```

```
- References page: scientific papers on the ASY/SYM method (e.g. Iyemori 1990,
J. Geomag. Geoelectr., 42, 1249-1265). It is not a "please cite this"
instruction.
```

```
- No "non-commercial" wording and no instruction on how to cite or credit the
data were found.
```

- `Terms of use for SYM-H data: not stated in the PDF. The non-commercial note applies to the Dst pages only. Until Kyoto confirms otherwise, we treat SYM-H as non-commercial use only. [VERIFY with wdc-service@kugi.kyoto-u.ac.jp if the project goes beyond the hackathon]` 

- `Method citation: confirm from the PDF's main text which paper defines SYM-H before citing any of the References. [VERIFY]` 

```
### Our own attribution (for README and app "Data sources" panel)
```

- `Dst and SYM-H indices: World Data Center for Geomagnetism, Kyoto (provisional values; non-commercial use).` 

- `Both datasets are provisional: preliminary and may be revised by Kyoto.` 

