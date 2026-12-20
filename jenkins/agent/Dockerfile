FROM jenkins/inbound-agent:latest-jdk21
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-pip python3-venv curl git \
    && rm -rf /var/lib/apt/lists/*
COPY entrypoint.sh /usr/local/bin/agent-entrypoint.sh
RUN chmod +x /usr/local/bin/agent-entrypoint.sh
USER jenkins
ENTRYPOINT ["/usr/local/bin/agent-entrypoint.sh"]
