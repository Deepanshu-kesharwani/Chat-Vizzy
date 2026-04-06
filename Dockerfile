FROM python:3.10-slim

WORKDIR /app

# ✅ Install ALL required system dependencies for Manim
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libcairo2 \
    libcairo2-dev \
    libpango-1.0-0 \
    libpango1.0-dev \
    libpangocairo-1.0-0 \
    libglib2.0-0 \
    pkg-config \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY . /app

RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

RUN chmod +x start.sh

EXPOSE 7860
EXPOSE 8000

CMD ["bash", "start.sh"]