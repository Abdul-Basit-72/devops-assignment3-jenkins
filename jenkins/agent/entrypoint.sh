#!/bin/bash
set -e
: "${JENKINS_URL:?JENKINS_URL is required}"
: "${AGENT_NAME:?AGENT_NAME is required}"

echo "Waiting for Jenkins controller at $JENKINS_URL ..."
until curl -sf "$JENKINS_URL/login" > /dev/null; do sleep 5; done

echo "Fetching connection secret for node $AGENT_NAME ..."
SECRET=""
until [ -n "$SECRET" ]; do
    SECRET=$(curl -sf "$JENKINS_URL/computer/$AGENT_NAME/jenkins-agent.jnlp" \
        | grep -oE '<argument>[a-f0-9]{64}</argument>' | head -1 | sed -E 's#</?argument>##g' || true)
    [ -n "$SECRET" ] || sleep 5
done

export JENKINS_SECRET="$SECRET"
export JENKINS_AGENT_NAME="$AGENT_NAME"
export JENKINS_WEB_SOCKET=true
export JENKINS_AGENT_WORKDIR=/home/jenkins/agent

echo "Connecting agent $AGENT_NAME to $JENKINS_URL"
exec /usr/local/bin/jenkins-agent
