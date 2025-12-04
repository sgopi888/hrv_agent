# Use Python 3.11 as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (if any needed for scipy/numpy/matplotlib)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements files
COPY requirements.txt .
COPY requirements-mcp.txt .

# Install dependencies
# Combine both requirements files
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements-mcp.txt

# Copy application code
COPY . .

# Create directory for results
RUN mkdir -p mcp_results && chmod 777 mcp_results

# Expose port 8000
EXPOSE 8000

# Run the MCP server
CMD ["uvicorn", "mcp_server:mcp.app", "--host", "0.0.0.0", "--port", "8000"]
