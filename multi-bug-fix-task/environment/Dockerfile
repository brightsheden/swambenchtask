FROM python:3.11-slim

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Clone Flask repository at stable version
RUN git clone https://github.com/pallets/flask.git /workspace/flask \
    && cd /workspace/flask \
    && git checkout 3.0.0

# Install Flask in development mode with test dependencies
WORKDIR /workspace/flask
RUN pip install --no-cache-dir -e . \
    && pip install --no-cache-dir pytest pytest-cov

# Create required log directories
RUN mkdir -p /logs/agent /logs/verifier

# Set up git config for commits
RUN git config --global user.email "agent@swambench.test" \
    && git config --global user.name "SwarmBench Agent"

WORKDIR /workspace
