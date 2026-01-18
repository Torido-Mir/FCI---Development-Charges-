# Use the official Microsoft Playwright image (Linux-based)
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# Set the working directory inside the Linux container
WORKDIR /app

# Install system dependencies for Excel and PDF processing
RUN apt-get update && apt-get install -y \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-install the Chromium browser
RUN playwright install chromium

# Copy the rest of your code
COPY . .
# 1. Add /app to the python path so imports like "from src..." work correctly
ENV PYTHONPATH="${PYTHONPATH}:/app"

# 2. Point to the file inside the src folder
CMD ["python", "src/webscraping.py"]

