# ivai CV Processing Tool - Docker Configuration
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    pandoc \
    nodejs \
    npm \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy package.json and install Node.js dependencies
COPY package.json .
RUN npm install

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p workspace/input workspace/output workspace/temp workspace/reports logs

# Set permissions
RUN chmod +x main.py
RUN chmod +x tools/scripts/*.py

# Create non-root user for security
RUN useradd -m -u 1000 cvprocessor && \
    chown -R cvprocessor:cvprocessor /app
USER cvprocessor

# Expose port for web viewer
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

# Default command
CMD ["python", "main.py", "viewer", "--host", "0.0.0.0", "--port", "5000"]
