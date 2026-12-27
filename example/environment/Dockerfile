FROM python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY text_tools.py .
RUN git init -q && git add -A && git -c user.name=task -c user.email=task@example.invalid commit -q -m "Start"
