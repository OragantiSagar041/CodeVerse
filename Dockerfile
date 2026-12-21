FROM node:22-bookworm-slim AS web
WORKDIR /app
COPY package*.json tsconfig.json vite.config.js ./
RUN npm ci
COPY frontend ./frontend
RUN npm run build

FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10001 --create-home explorer
COPY backend ./backend
COPY --from=web /app/dist ./dist
RUN mkdir /app/var && chown explorer:explorer /app/var
USER explorer
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.api:api","--host","0.0.0.0","--port","8000"]

