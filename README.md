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

curl -H "x-api-key:" http://localhost:8000/api/instagram/example




