# AI Scraper VM - Production Ready
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    xvfb \
    libnss3 \
    libatk-bridge2.0-0 \
    libgtk-3-0 \
    libxss1 \
    libasound2 \
    libgbm1 \
    libu2f-udev \
    fonts-liberation \
    make \
    g++ \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Chrome
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list && \
    apt-get update && apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# Install Mosquitto MQTT Broker
RUN apt-get update && apt-get install -y mosquitto mosquitto-clients && rm -rf /var/lib/apt/lists/*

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
