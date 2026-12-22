# b2b-lead-generation-demo

Two small pieces of a lead-generation pipeline: scoring companies against an
ideal-customer profile (ICP), and pulling contact details and buying signals out
of saved company pages.

> **Demonstration project.** Every company, contact address, headcount and
> signal in `data/` and `pages/` is invented for this repository. Nothing here
> comes from a paid engagement, and no real contact data is included.

## Overview

`lead_pipeline.py`

- Reads a company list and an ICP definition (`config/icp.json`)
- Scores each company 0-100 on industry, headcount, country, observed signals
  and whether a direct contact exists
- Assigns a tier (A/B/C), sorts the list and writes a CSV with the reason for
  each score, so a human can check the ranking instead of trusting it

`extract_contacts.py`

- Parses saved HTML pages with the standard library's `HTMLParser`
- Extracts email addresses (including `mailto:` links), phone numbers, and
  simple signals: contact form, careers page, mentions of manual spreadsheet work
- Writes one row per page

## Installation

Python 3.9 or newer. No third-party packages.

```bash
git clone https://github.com/YahyaKarram/b2b-lead-generation-demo.git
cd b2b-lead-generation-demo
```

## Usage

```bash
python3 lead_pipeline.py --input data/companies.json --config config/icp.json \
    --output data/ranked_leads.csv

python3 extract_contacts.py --pages pages --output data/contacts.csv
```

Adjust `config/icp.json` to change the profile: industries, employee range,
target countries and the signals that count.

## Example output

```
$ python3 lead_pipeline.py --input data/companies.json --config config/icp.json --output data/ranked_leads.csv
14 companies scored: 5 tier A, 7 tier B, 2 tier C
written: data/ranked_leads.csv

company                      tier score why
Muller Maschinenbau          A    100   industry match | headcount in range (180) | target country | signals: ...
Nordwind Logistik            A    100   industry match | headcount in range (320) | target country | signals: ...
Kern Precision               A    94    industry match | headcount in range (65) | target country | signals: ...
```

```
$ python3 extract_contacts.py --pages pages --output data/contacts.csv
3 pages parsed -> data/contacts.csv
atlas-robotics.html    emails=y.benali@example.ma      form=no  careers=yes
mueller-maschinenbau.html emails=a.mueller@example.de  form=yes careers=yes
nordwind-logistik.html emails=sales@example.de         form=yes careers=no
```

## Notes on scope

The scoring is deliberately simple and explainable. It does not claim to predict
who will buy; it sorts a list so the first hour of work goes to the companies
that fit the profile best.

## Dependencies

Python standard library only (`csv`, `json`, `re`, `html.parser`, `argparse`).

## License

MIT, see `LICENSE`.
