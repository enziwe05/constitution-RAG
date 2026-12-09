FROM python:3.13-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# build the search store at image-build time so the app starts ready
RUN python store.py

# Render sets $PORT; default to 8000 when running locally
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
