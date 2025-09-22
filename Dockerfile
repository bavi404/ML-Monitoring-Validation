FROM python:3.11-slim

# Install system deps (Java for Spark, kafka tools, build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-17-jre-headless \
    curl \
    ca-certificates \
    build-essential \
  && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:$PATH"

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default ports
EXPOSE 8501 9000

# Default command starts the metrics server and the Streamlit dashboard
CMD ["bash", "-lc", "python -m app.monitoring.metrics_server & streamlit run app/dashboard.py --server.port 8501 --server.address 0.0.0.0"]


