FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/backend
WORKDIR /app/backend

EXPOSE 8000
# create the schema + first admin, then serve (frontend is served by the same app)
CMD ["sh", "-c", "python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
