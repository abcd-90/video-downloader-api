FROM python:3.11-slim

# ✅ Install ONLY essentials - NO Chrome/Headless
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --upgrade --no-cache-dir yt-dlp

COPY . .

# ✅ Environment variables to disable browser features
ENV YTDLP_NO_CHECK=1
ENV NUSER=app

EXPOSE 5000
VOLUME ["/tmp/videos"]

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "--timeout", "300", "app:app"]