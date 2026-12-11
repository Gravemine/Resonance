# Resonance

**AI-powered personal music discovery.**

Resonance is an independent music discovery platform designed to help people find music based on their current mood, desired atmosphere, and personal musical taste.

Instead of relying only on listening history or broad genre recommendations, Resonance combines AI-generated musical direction with music metadata and personal preferences.

## Features

- Natural-language mood and music descriptions.
- AI-powered mood analysis and musical direction.
- Personal taste profiles based on selected genres and favourite songs.
- Music discovery using MusicBrainz metadata.
- Recording-level tag matching and compatibility scoring.
- Spotify track matching and links.
- Persistent user preferences stored in PostgreSQL.
- Dark, responsive web interface.

## Technology

### Frontend
- React
- TypeScript
- Vite
- React Router

### Backend
- Python
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL

### External services
- OpenRouter for AI-powered analysis.
- MusicBrainz for music metadata and discovery.
- Spotify Web API for track matching.

## Project structure

```text
resonance/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Requirements

- Python 3.11 or newer.
- Node.js compatible with the Vite version in package.json.
- npm.
- Docker and Docker Compose.
- API credentials for OpenRouter and Spotify.

## Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd resonance
```

### 2. Configure environment variables

Create the PostgreSQL environment file:

```bash
cp .env.example .env
```

Create the backend environment file:

```bash
cp backend/.env.example backend/.env
```

Edit both files and provide your own credentials.

Never commit real `.env` files or API keys.

### 3. Start PostgreSQL

From the project root:

```bash
docker compose up -d db
```

The database is configured to listen on localhost port 5432.

### 4. Set up the backend

```bash
cd backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Apply database migrations:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Set up the frontend

Open another terminal:

```bash
cd resonance/frontend

npm install
npm run dev
```

Vite will display the local development URL in the terminal, usually:

```text
http://localhost:5173
```

## Configuration

| Variable | Location | Purpose |
|---|---|---|
| POSTGRES_DB | Root `.env` | PostgreSQL database name |
| POSTGRES_USER | Root `.env` | PostgreSQL username |
| POSTGRES_PASSWORD | Root `.env` | PostgreSQL password |
| SPOTIFY_CLIENT_ID | `backend/.env` | Spotify application ID |
| SPOTIFY_CLIENT_SECRET | `backend/.env` | Spotify application secret |
| OPENROUTER_API_KEY | `backend/.env` | OpenRouter API key |
| OPENROUTER_MODEL | `backend/.env` | OpenRouter model identifier |

## Notes

- MusicBrainz is used for music metadata and recording discovery.
- Spotify is used to find matching tracks and provide listening links.
- AI analysis is generated through OpenRouter.
- Music discovery results depend on the availability and quality of external metadata.
- This project is under active development. Features and architecture may change.

## License

Resonance is licensed under the MIT License.

You are free to use, modify and distribute this software under the terms of the license.

## Feedback and Contributions

Resonance is an independent project currently under active development.

I’m sharing it to gather feedback, hear new ideas and improve the experience. Whether you have suggestions for features, improvements to the recommendation system, UI feedback or technical ideas, I’d love to hear them.

Feel free to open an issue or start a discussion. All constructive feedback is welcome!