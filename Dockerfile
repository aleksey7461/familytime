FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && test -f /usr/share/zoneinfo/UTC
COPY familytime/__init__.py familytime/rules.py ./familytime/
COPY server ./server/
EXPOSE 8443
CMD ["python","-m","server.app"]
