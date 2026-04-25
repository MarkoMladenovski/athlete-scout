# AthleteScout

A desktop recruitment platform for professional athlete scouts. Track prospects, score them, and identify the next big thing.

**Stack:** Python · CustomTkinter · SQLite

---

## Features

- **Add & manage athletes** — name, sport, position, age, nationality
- **3-axis scoring** — Performance, Market Impact, Future Potential
- **Status pipeline** — Watching → Strong Prospect → Hot Prospect → Next Big Thing → Signed
- **Leaderboard** — ranked by weighted overall score
- **Search & filter** — by name, sport, or status
- **Persistent storage** — all data saved locally in SQLite

---

## Getting Started

```bash
# Install dependency
pip install customtkinter

# Run the app
python main.py
```

---

## Scoring System

| Metric | Weight | Description |
|--------|--------|-------------|
| Performance Score | 40% | Current ability based on stats and observation |
| Market Impact | 30% | Social media, fan base, brand appeal |
| Future Potential | 30% | Projected growth and development |

**Overall = (Performance × 0.4) + (Impact × 0.3) + (Potential × 0.3)**
