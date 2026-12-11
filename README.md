# API Data Collector — Daily USD/EUR/BRL Exchange Rates

A small, clean Python script that collects real exchange-rate data from a free public API, cleans it, and saves it as a CSV file. No API key, no database, no paid service.

Built as a portfolio demo for freelance data-collection and API automation work.

## What it does

- Fetches the latest exchange rates for **USD → EUR and USD → BRL** from the Frankfurter API (`https://api.frankfurter.dev/v1`)
- Fetches the last **7 days** of history, so the output is useful for tracking, not just a single snapshot
- Cleans the data into a simple table: `date, base, currency, rate`
- Saves it to `data/rates.csv`
- Prints a short summary: period covered, number of rows, and the latest rates

## How to run

Requirements: Python 3.9 or newer. No packages to install.

```bash
python3 main.py
```

Example output:

```
Base currency: USD
Period: 2026-12-04 to 2026-12-10 (5 days)
Rows saved: 10 -> data/rates.csv
Latest USD -> EUR: 0.92123 (on 2026-12-10)
Latest USD -> BRL: 5.7119 (on 2026-12-10)
```

> Note: the Frankfurter API only returns business days, so a 7-day window usually yields 5 rows per currency.

## Output example — `data/rates.csv`

```csv
date,base,currency,rate
2026-12-04,USD,EUR,0.92584
2026-12-04,USD,BRL,5.7035
2026-12-07,USD,EUR,0.92039
2026-12-07,USD,BRL,5.6878
2026-12-08,USD,EUR,0.922
2026-12-08,USD,BRL,5.7637
2026-12-09,USD,EUR,0.91912
2026-12-09,USD,BRL,5.6887
2026-12-10,USD,EUR,0.92123
2026-12-10,USD,BRL,5.7119
```

## Project structure

```
api-data-collector/
├── main.py            # The collector: fetch, clean, save, summarize
├── requirements.txt   # Standard library only — nothing to install
├── data/
│   └── rates.csv      # Generated output (created by running the script)
└── README.md
```

## How it could be adapted for a client

- **Different currencies:** change `BASE_CURRENCY` and `CURRENCIES` in `main.py` (for example, EUR as base, or USD → GBP, JPY, MXN).
- **Different data sources:** the same pattern works for other free APIs — weather (Open-Meteo), public posts (JSONPlaceholder), product prices, or any JSON API.
- **Scheduled runs:** run it daily with cron (Linux/macOS) or Task Scheduler (Windows) to build a growing history file.
- **Google Sheets export:** instead of (or in addition to) the CSV, the rows can be appended to a Google Sheet, so a client can see the data update automatically.
- **Alerts:** add a rule such as "email me when USD → BRL goes above 5.80" — the script already isolates the latest rate, so that check is a few lines of code.
- **Dashboard:** the CSV feeds directly into Excel, Google Sheets, Power BI, or a simple chart.

## Tech

- Python 3, standard library only (`urllib`, `json`, `csv`, `datetime`)
- Timeout (15s) and error handling for network failures and API errors
- No API keys, no secrets, no scraping

---

## Em português

Este projeto coleta a cotação diária do dólar para euro e real usando uma API pública e gratuita, sem precisar de chave de acesso. Ele salva os dados em `data/rates.csv`, com as colunas `date, base, currency, rate`, e mostra um resumo no terminal.

Para rodar, basta ter o Python 3 instalado e executar `python3 main.py`.

Ele serve como demonstração do tipo de automação que pode ser feita para um cliente: trocar as moedas, trocar a fonte de dados, agendar a execução diária, exportar para o Google Sheets ou criar alertas quando uma cotação passar de um valor combinado.
