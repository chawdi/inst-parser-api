cp .env.example .env

redis (docker)
docker run -p 6379:6379 -d --name redis redis:7-alpine

docker
docker build -t instagram-parser-api .
docker run --env-file .env -p 8000:8000 --link redis instagram-parser-api

local
python -m venv .venv && . .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

curl -H "x-api-key: YOUR_KEY" http://localhost:8000/api/instagram/example

REDIS_URL`: e.g. `redis://localhost:6379/0`
CACHE_TTL_SECONDS`: default `420` (7 min)
RATE_LIMIT_RPM`: default `15`
LOG_LEVEL`: default `INFO`



