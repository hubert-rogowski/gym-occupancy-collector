# Gym Occupancy Collector

An hourly data pipeline that records how many people are inside a gym and enriches each reading with calendar and weather features. It builds a training dataset for an occupancy forecasting model.

- **Running in production since 13 June 2026** on an Ubuntu VPS (cron, every hour)
- **4,100+ hourly readings** collected so far (as of December 2026), in monthly CSV files
- **99.6% data completeness**, 13 June – 30 November 2026 (4,087 of 4,104 expected hourly rows)
- **Stack:** Python, Selenium (headless Chrome), OpenWeather API, pandas, `holidays`, cron, Linux

<!-- TODO: add heatmap once generated
![Average occupancy by weekday and hour](docs/heatmap_weekday_hour.png)
-->

---

## Problem

I wanted to know when my gym is quiet, and later to predict it. The gym's member portal shows only a live count of people inside. It doesn't show history or trends, so there was no dataset to learn from.

## My role

Solo project: data design, scraper, weather integration, deployment, monitoring and data-quality checks.

## Solution

Every hour, `main.py`:

1. **Logs in to the gym's member portal** with headless Chrome (Selenium) and reads the live member count (`bot.py`)
2. **Calls the OpenWeather API** for current conditions (`open_weather.py`)
3. **Adds calendar features:** weekday, month, season, Polish public holidays, weekend, school and academic breaks
4. **Appends one row** to the month's CSV (`reports/report_<month>_<year>.csv`)
5. **On any failure**, writes a timestamped entry to `errorLogs/errors_<month>_<year>.csv` instead of crashing silently

The pipeline is designed in two layers. This repo is the **raw layer** and stores readings exactly as collected. A separate **feature layer** (planned) will clean and recompute derived columns before modelling.

## Results so far

- Stable hourly collection since 13 June 2026: 99.6% of expected rows present, and October 2026 is 100% complete
- Clear daily pattern in the data: on weekdays, occupancy peaks at **19:00–20:00 (average ~31 people)** and bottoms out at **03:00–04:00**
- Data-quality issues found and fixed through manual checks (see *Known data issues*)

## Data schema

One row per hour. The data itself isn't published: it describes one specific gym.

| Column | Type | Description |
|---|---|---|
| `date` | date | Reading date (local time, Europe/Warsaw) |
| `hour` | int | Hour of the reading, 0–23 |
| `week_day` | int | 0 = Monday … 6 = Sunday |
| `month` | int | 1–12 |
| `season` | str | 0 = spring, 1 = summer, 2 = autumn, 3 = winter (mapping in `.env`) |
| `holiday` | bool | Polish public holiday |
| `weekend` | bool | Saturday or Sunday |
| `school_holiday` | bool | Inside the summer school break (configured range) |
| `academic_holiday` | bool | Inside the summer university break (configured range) |
| `Members` | int | People inside the gym (a count only, no personal data) |
| `weather_id`, `weather_main` | int, str | OpenWeather condition code and group |
| `temp` | float | Air temperature, °C |
| `feels_like` | float | Perceived temperature, °C |
| `pressure`, `humidity` | int | hPa, % |
| `wind_speed` | float | m/s |
| `weather_time`, `sunrise`, `sunset` | int | Unix timestamps (UTC) |
| `is_day` | bool | Reading taken between sunrise and sunset |

## Known data issues

I document these rather than editing history, because the raw layer should stay as collected:

- **Season labels before 2 Dec 2026 are wrong for some months.** The `SEASONS` config used 0-indexed months, while Python's are 1-indexed. August and November got the wrong season, and early December rows have none. Fix: config corrected, and the feature layer will recompute `season` from `month`.
- **Files before 2 Dec 2026 use an older schema.** There, `temp` holds the "feels like" value, there's no `feels_like` column, and there's an `avg_temp` column that has since been dropped. Since then, `feels_like` and the real `temp` are separate columns. The December rows with the old schema were kept as `report_12_2026_v1.csv`.
- **School and academic break flags cover only the summer break.** Christmas, winter and spring breaks will be added in the feature layer from a separate calendar file.

## Scope & limitations

- Built for **one specific gym's member portal**. The gym isn't named, for privacy. The page selectors in `bot.py` are specific to that site, so using it with another gym means rewriting the scraping step.
- The reusable parts are the scheduling, the weather enrichment, the CSV schema and the error logging.

## Run it

Requires Python 3 and Google Chrome.

```bash
git clone https://github.com/hubert-rogowski/gym-occupancy-collector.git
cd gym-occupancy-collector
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in your values
python main.py
```

Set `MODE = 'TEST'` in `main.py` to skip the scraper and use `TEST_MEMBERS` from `.env`.

Hourly schedule (cron on Linux):

```
0 * * * * cd /path/to/gym-occupancy-collector && /path/to/gym-occupancy-collector/venv/bin/python main.py >> cron.log 2>&1
```

## Project structure

```
main.py           # orchestration: calendar features, weather, member count, CSV output, error log
bot.py            # Selenium scraper for the gym portal
open_weather.py   # OpenWeather API client
.env.example      # configuration template (copy to .env)
requirements.txt  # pinned dependencies
```

## Roadmap

- [ ] Feature layer: recompute `season`, add the full school and academic calendar, add lag features
- [ ] Occupancy forecasting model (planned as my postgraduate final project, PJAIT)
- [ ] An agent that answers "when should I go to the gym today?" from the forecast
