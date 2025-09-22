# AI Scraper VM - Production Ready
FROM python:3.11-slim

# Install system dependencies, Chrome, and Mosquitto
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    xvfb \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libxss1 \
    libasound2 \
    libgtk-3-0 \
    libx11-xcb1 \
    libxcb-dri3-0 \
    libxcb-shm0 \
    libxcb1 \
    libxss1 \
    libxtst6 \
    fonts-liberation \
    lsb-release \
    python3-dev \
    gnupg \
    && mkdir -p /etc/apt/keyrings \
    && wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && apt-get install -y mosquitto mosquitto-clients \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1001 scraper

# Set working directory
WORKDIR /app
RUN chown -R scraper:scraper /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium

# Copy application files
COPY --chown=scraper:scraper scripts/ /app/scripts/
COPY --chown=scraper:scraper src/ /app/src/
COPY --chown=scraper:scraper extension/ /app/extension/
COPY --chown=scraper:scraper mqtt/ /app/mqtt/

# Create data directories
RUN mkdir -p /app/data /app/logs /app/chrome-profile && \
    chown -R scraper:scraper /app/data /app/logs /app/chrome-profile

# Switch to non-root user
USER scraper

# Environment variables
ENV PYTHONPATH=/app
ENV CHROME_BIN=/usr/bin/google-chrome
ENV MQTT_BROKER=localhost
ENV MQTT_PORT=1883

# Expose ports
EXPOSE 1883 9001 9222

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import requests; requests.get('http://localhost:9222/json')" || exit 1

# Default command
CMD ["python3", "src/orchestrator.py"]
