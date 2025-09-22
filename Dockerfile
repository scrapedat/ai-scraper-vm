# AI Scraper VM - Production Ready
FROM python:3.11-slim

# Install system dependencies and setup GPG keyrings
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
    gnupg \
    && mkdir -p /etc/apt/keyrings \
    && rm -rf /var/lib/apt/lists/*

# Install Docker using modern GPG keyring approach
RUN curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" > /etc/apt/sources.list.d/docker.list \
    && apt-get update \
    && apt-get install -y docker-ce docker-ce-cli containerd.io \
    && rm -rf /var/lib/apt/lists/*

# Install Chrome using modern GPG keyring approach
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg && \
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list && \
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
