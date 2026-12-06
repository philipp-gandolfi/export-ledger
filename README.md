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
Services share of 2025 exports: 36.1%

Metro A (MODEL), 2025, goods: $52,000 million
   EL-00 A gross export value: not domestic value added, profit or wages.
   EL-03 Assigned by the exporter's address, which need not be where the goods were made.
   EL-02 Goods only: services exports are not in this figure.
   EL-05 Includes re-exports of foreign goods, which were not produced here.
Metro A (MODEL) as a share of U.S. goods exports: 2.37%
   EL-01 Different releases (MODEL release 2 vs BEA 2026-06-09).
   EL-03 Different attribution (exporter address vs residency (balance of payments)).
Metro A (MODEL) growth 2024 to 2025: 4.0%
   EL-01 Different releases (MODEL release 1 vs MODEL release 2).
   EL-04 Years compared in nominal dollars: price changes are included.
```

## The problem

"Our region exports $50 billion" sounds like income created here. It may be goods only, assigned by the exporter's mailing address, partly re-exports of foreign goods, and compared with last year's figure from a different release in nominal dollars. Each of those is documented by the statistical agencies; the headline rarely carries any of it.

## What it does

Each record in a CSV states the area, year, value, coverage (goods, services or both), attribution (residency, exporter address, origin of movement), release, price basis, whether re-exports are included, and the source.

- `notes_for(record)` lists what the figure is not: gross value, not value added (EL-00); goods only (EL-02); assigned by exporter address (EL-03); includes re-exports (EL-05).
- `compare(a, b)` and `share(part, whole)` name the reasons a comparison may mislead: different releases (EL-01), coverage (EL-02), attribution (EL-03), nominal dollars across years (EL-04), re-exports on one side only (EL-05).

The demo uses the two real national figures for 2025 from the June 2026 annual revision (goods $2,191,920 million, services $1,237,893 million; Census Bureau and BEA, Exhibit 1) and two invented metro records marked MODEL.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The tool checks labels you supply; it cannot tell whether a label is right. It does not download data: enter figures from the source you use and keep its release date. Value added and wages need other sources, such as input-output or employment data, which are not included.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/export-ledger`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
