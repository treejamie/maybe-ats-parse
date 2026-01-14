FROM python:3.12-slim

# Install Node.js, Go, and poppler
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    poppler-utils \
    golang-go \
    inotify-tools \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency files first (for layer caching)
COPY requirements.txt package.json ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Node dependencies
RUN npm install --omit=dev

# Copy Go files and build
COPY go.mod go.sum parsepdf.go ./
RUN go build -o parsepdf-go parsepdf.go

# Copy the rest
COPY parsepdf.py parsepdf.js parse ./

# Make scripts executable
RUN chmod +x parse parsepdf.py parsepdf.js

# Create input/output directory
RUN mkdir /data

# Set default directory to /data
ENV PARSEPDF_DIR=/data

ENTRYPOINT ["./parse"]
