# Use a lightweight Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements if you have any (optional)
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# Copy your extractor script into the container
COPY extract_transactions.py .

# Expose a folder for persistent data (optional)
VOLUME ["/data"]

# Default command to run your script
CMD ["python", "extract_transactions.py"]
