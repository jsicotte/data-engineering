# Dev container for editing the dbt project in VS Code.
#
# Python 3.15 matches .python-version and pyproject.toml. The project's
# dependencies (dbt-core, dbt-clickhouse, ...) are installed by `uv sync`,
# which devcontainer.json runs as its postCreateCommand.
FROM mcr.microsoft.com/devcontainers/python:3.15

# uv manages this project's Python environment (see uv.lock).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# The workspace is bind-mounted from the host, where .venv holds the macOS
# build of the same dependencies. Point uv at /venv outside the mount so the
# two platforms never clobber each other's environment.
ENV UV_PROJECT_ENVIRONMENT=/venv
RUN install -d -o vscode -g vscode /venv

# sqlfmt (published as shandy-sqlfmt) formats the dbt SQL models. Installed
# as an isolated uv tool, not into /venv: `uv sync` prunes anything not pinned
# in uv.lock, which would remove it. The tool dirs live outside /root and the
# binary on the global PATH, so every user in the container can run `sqlfmt`.
ENV UV_TOOL_DIR=/opt/uv-tools \
    UV_TOOL_BIN_DIR=/usr/local/bin
RUN uv tool install shandy-sqlfmt

# No database client package is needed: ClickHouse speaks plain HTTP, so
# ad-hoc checks from the integrated terminal go through curl, e.g.:
#   curl 'http://clickhouse:8123/' --data-binary \
#     "SELECT count() FROM oltp.purchases" -u dbt:dbt
