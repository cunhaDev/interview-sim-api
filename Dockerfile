# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required for audio/TTS and build tools
RUN apt-get update && apt-get install -y \
    build-essential \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose the port (Render will override this, but good for local)
EXPOSE 10000

# Command to run the application using the PORT env var provided by Render
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-10000}
