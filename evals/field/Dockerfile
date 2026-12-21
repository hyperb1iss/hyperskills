# Both coding agents plus the tools the cases use. Build from this directory:
#   docker build --build-arg CLAUDE_VERSION=X.Y.Z --build-arg CODEX_VERSION=X.Y.Z -t hyperskills-field:local .
FROM ghcr.io/astral-sh/uv:0.9.30 AS uv
FROM node:22-bookworm-slim
ARG CLAUDE_VERSION
ARG CODEX_VERSION
ENV UV_PYTHON_INSTALL_DIR=/opt/python \
    PYTHONDONTWRITEBYTECODE=1
COPY --from=uv /uv /usr/local/bin/uv
RUN test -n "$CLAUDE_VERSION" && test -n "$CODEX_VERSION" \
    && apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git procps ripgrep \
    && npm install --global "@anthropic-ai/claude-code@$CLAUDE_VERSION" "@openai/codex@$CODEX_VERSION" \
    && uv venv --python 3.13 /opt/venv \
    && uv pip install --python /opt/venv/bin/python pytest==9.0.2 ruff==0.17.0 \
    && rm -r /var/lib/apt/lists/* /root/.npm /root/.cache
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /workspace
