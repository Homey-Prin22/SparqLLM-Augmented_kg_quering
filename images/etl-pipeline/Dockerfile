FROM python:3.10-slim

RUN apt-get update && \
    apt-get install -y default-jdk && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set the JAVA_HOME environment variable
ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:${PATH}"

RUN pip install pandas requests

WORKDIR /root/etl-pipeline

CMD ["python", "pipeline.py","-a","-s","config.json"]