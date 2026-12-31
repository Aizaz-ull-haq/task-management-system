# Jenkins plus the tools our pipeline needs: Docker CLI, Python and Azure CLI.
FROM jenkins/jenkins:lts-jdk21

USER root
RUN apt-get update \
  && apt-get install -y --no-install-recommends python3 python3-venv \
  && rm -rf /var/lib/apt/lists/* \
  && python3 -m venv /opt/azure-cli \
  && /opt/azure-cli/bin/pip install --no-cache-dir azure-cli==2.94.1 \
  && ln -s /opt/azure-cli/bin/az /usr/local/bin/az
COPY --from=docker:29-cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:29-cli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx
USER jenkins

RUN jenkins-plugin-cli --plugins workflow-aggregator workflow-multibranch git \
  credentials-binding junit timestamper pipeline-graph-view matrix-auth
