# export-ledger

[![tests](https://github.com/philipp-gandolfi/export-ledger/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/export-ledger/actions/workflows/tests.yml)

**An export figure travels without its fine print. export-ledger keeps the fine print attached: every record says what it covers, how it was assigned to a place and which release it comes from, and every comparison names the reasons it may mislead.**

Independent open-source project. Not affiliated with or endorsed by the U.S. Census Bureau, BEA or the International Trade Administration.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/export-ledger?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `export-ledger demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/export-ledger
cd export-ledger
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
export-ledger demo
```

## What you will see

```text
United States, 2025, goods: $2,191,920 million
   EL-00 A gross export value: not domestic value added, profit or wages.
   EL-02 Goods only: services exports are not in this figure.
   EL-05 Includes re-exports of foreign goods, which were not produced here.
United States, 2025, services: $1,237,893 million
   EL-00 A gross export value: not domestic value added, profit or wages.
Services share of 2025 U.S. exports: 36.1%

Goods exports by metro area, millions of dollars (Census, release of March 12, 2026):
Metro area                                 2024     2025  Change  Share 2025
Chicago-Naperville-Elgin, IL-IN          56,663   56,424   -0.4%       2.59%
Houston-Pasadena-The Woodlands, TX      180,958  177,336   -2.0%       8.14%
Dallas-Fort Worth-Arlington, TX          51,041   53,557    4.9%       2.46%
Los Angeles-Long Beach-Anaheim, CA       58,906   62,566    6.2%       2.87%
San Francisco-Oakland-Fremont, CA        23,832   27,853   16.9%       1.28%
Share: of the table's own 2025 total, $2,178,489 million.
Every metro figure:
   EL-00 A gross export value: not domestic value added, profit or wages.
   EL-03 Assigned by the exporter's address, which need not be where the goods were made.
   EL-02 Goods only: services exports are not in this figure.
   EL-05 The source does not say whether re-exports are included.
Every change from 2024 to 2025:
   EL-04 Years compared in nominal dollars: price changes are included.
   EL-05 Unknown for both figures whether re-exports are included.
The table total ($2,178,489 million) is not the national goods figure ($2,191,920 million):
   EL-01 Different releases (Census metro release 2026-03-12 vs BEA 2026-06-09).
   EL-03 Different attribution (exporter address (USPPI; OM-ZIP series) vs residency (balance of payments)).
   EL-05 Unknown for one figure whether re-exports are included.
```

## The problem

"Our region exports $50 billion" sounds like income created here. It may be goods only, assigned by the exporter's mailing address, partly re-exports of foreign goods, and compared with last year's figure from a different release in nominal dollars. Each of those is documented by the statistical agencies; the headline rarely carries any of it.

## What it does

Three things every metro export figure in this repository carries with it:

- **Gross exports are not value added.** A dollar of exports includes inputs bought from elsewhere, so it is not domestic value added, profit or wages (EL-00).
- **The metro follows the exporter's address, not the plant.** The Census series assigns each export to the metro area of the U.S. Principal Party in Interest (USPPI) in the Origin of Movement ZIP-code series; ITA's methodology notes that this party is not necessarily the producer (EL-03).
- **Services are separate.** The metro series covers goods only; no sub-national series exists for services exports, so the national services figure stands on its own line (EL-02).

The data: `export-ledger fetch-metros --quarter q42025` downloads the Census table *U.S. Exports by Metropolitan Area* (release of March 12, 2026) and keeps the five metros and the table total; the extract and its source note are in `data/`. The workflow **snapshot public data** runs it in GitHub Actions and pushes the result to a review branch. A test checks that the bundled ledger equals the extract.

The ledger itself: each record states area, year, value, coverage, attribution, release, price basis, whether re-exports are included (true, false or unknown) and the source. `compare(a, b)` and `share(part, whole)` name the reasons a comparison may mislead: different releases (EL-01), coverage (EL-02), attribution (EL-03), nominal dollars across years (EL-04), re-exports (EL-05). The demo puts the two national figures for 2025 from the June 2026 annual revision (Census Bureau and BEA, Exhibit 1) beside the metro figures.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

Figures are nominal dollars and not seasonally adjusted. The metro series is not revised, so its total ($2,178,489 million for 2025) differs from the revised national goods figure; shares here use the table's own total. The source does not say whether re-exports are included, so the flag is "unknown". Value added and wages need other sources, such as input-output or employment data, which are not included. MSA definitions follow the 2023 delineation used in the release.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/export-ledger`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
