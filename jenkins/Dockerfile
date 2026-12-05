FROM jenkins/jenkins:lts
USER root
RUN apt-get update && \
    apt-get install -y docker.io python3 python3-pip python3-venv curl && \
    rm -rf /var/lib/apt/lists/*
USER root