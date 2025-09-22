# AI Scraper Browser VM Template
FROM python:3.11-slim

# Install system dependencies and setup GPG keyrings
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    gpg \
    xvfb \
    supervisor \
    mosquitto-clients \
    && mkdir -p /etc/apt/keyrings \
    && rm -rf /var/lib/apt/lists/*

# Install Chrome using modern GPG keyring approach (consistent with main Dockerfile)
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg && \
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list && \
    apt-get update && apt-get install -y google-chrome-stable && \
    rm -rf /var/lib/apt/lists/*

# Install Mosquitto MQTT Client (lightweight)
RUN apt-get update && apt-get install -y mosquitto-clients && rm -rf /var/lib/apt/lists/*

# Create non-root user for browser VM
RUN useradd -m -u 1001 -s /bin/bash aiagent && \
    mkdir -p /home/aiagent/{chrome-profile,logs,data} && \
    chown -R aiagent:aiagent /home/aiagent

# Set working directory
WORKDIR /app
RUN chown -R aiagent:aiagent /app

# Copy browser VM components
COPY --chown=aiagent:aiagent requirements.txt .
COPY --chown=aiagent:aiagent browser-vm/ ./browser-vm/
COPY --chown=aiagent:aiagent scripts/ ./scripts/
COPY --chown=aiagent:aiagent supervisord.conf ./supervisord.conf

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Node.js for MQTT WebSocket client
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs && \
    npm install -g mqtt && \
    rm -rf /var/lib/apt/lists/*

# Copy configuration files
COPY --chown=aiagent:aiagent supervisord.conf /etc/supervisor/conf.d/
COPY --chown=aiagent:aiagent scripts/ ./scripts/

# Make scripts executable
RUN chmod +x scripts/*.sh

# Switch to non-root user
USER aiagent

# Environment variables for browser VM
ENV DISPLAY=:99
ENV CHROME_BIN=/usr/bin/google-chrome-stable
ENV CHROME_PROFILE_DIR=/home/aiagent/chrome-profile
ENV EXTENSION_DIR=/app/extension
ENV MQTT_BROKER_HOST=host.docker.internal
ENV MQTT_BROKER_PORT=1883
ENV VM_INSTANCE_PREFIX=vm-browser-extension

# Expose debug port for this VM instance
EXPOSE 9222

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:9222/json || exit 1

# Start supervisor to manage all services
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]