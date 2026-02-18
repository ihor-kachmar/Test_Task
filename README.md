## Features

- **Affiliate Link Generation** — Paste Amazon URL or ASIN → get tagged affiliate link
- **Commission Rates** — View all 38 Amazon Associates commission categories  
- **Transaction Simulation** — Simulate purchases and calculate affiliate income
- **Accounting Dashboard** — Real-time stats and transaction history table
- **Redirect Mechanism** — Click tracking with 302 redirect to Amazon
- **CLI Interface** — Full functionality from the command line
- **Hot-Swap API** — Switch between mock and live Amazon PA-API via env var

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+

### Backend

```bash
cd backend
pip install -r requirements.txt
python run.py
```

Backend runs at `http://localhost:8000` (API docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

### CLI

```bash
cd backend
python -m app.cli generate-link "https://www.amazon.com/dp/B09V3KXJPB"
python -m app.cli list-links
python -m app.cli simulate-buy 1
python -m app.cli report
python -m app.cli rates
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AMAZON_API_MODE` | `mock` | `mock` or `live` |
| `AMAZON_ACCESS_KEY` | — | PA-API access key (live mode only) |
| `AMAZON_SECRET_KEY` | — | PA-API secret key (live mode only) |
| `AMAZON_PARTNER_TAG` | `demo-affiliate-20` | Associates partner tag |
| `DATABASE_URL` | `sqlite:///./affiliate.db` | Database connection string |

## Switching to Live API

1. Register at [Amazon Associates](https://affiliate-program.amazon.com/)
2. Get PA-API credentials from Associates Central
3. Update `.env`:
   ```
   AMAZON_API_MODE=live
   AMAZON_ACCESS_KEY=your-key
   AMAZON_SECRET_KEY=your-secret
   AMAZON_PARTNER_TAG=your-tag-20
   ```
4. Install the SDK: `pip install paapi5-python-sdk`
5. Restart the backend

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/links/generate` | Generate affiliate link |
| `GET` | `/api/links` | List all links |
| `GET` | `/api/rates` | Commission rates |
| `POST` | `/api/transactions/simulate` | Simulate purchase |
| `GET` | `/api/transactions` | List transactions |
| `GET` | `/api/dashboard` | Full dashboard data |
| `GET` | `/r/{id}` | Redirect to Amazon |

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Click
- **Frontend:** React 19, Material-UI 6, Axios, React Router 7
- **Database:** SQLite
- **Build:** Vite 6
