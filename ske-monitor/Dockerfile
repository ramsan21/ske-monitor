# ============================================================
# SKE Monitor - Python-only Docker Image
# Multi-stage build for minimal production image
# ============================================================

# ── Stage 1: Builder ─────────────────────────────────────
FROM artifactory.global.standardchartered.com/gr-images-products/ech-bases/gte-10775/python:3.9-micro-055961 AS BUILD

WORKDIR /opt/app

# Install build dependencies
RUN yum install -y --setopt=tsflags=nodocs \
    gcc \
    gcc-c++ \
    python3-devel \
    libffi-devel \
    openssl-devel \
    && yum clean all

# Copy requirements first for layer caching
COPY ci/requirements.txt /opt/app/ci/requirements.txt

# Install Python dependencies
RUN pip3 install --user --no-cache-dir -r ci/requirements.txt \
    && pip3 list | grep -i oracle

# ── Stage 2: Runtime ──────────────────────────────────────
FROM artifactory.global.standardchartered.com/gr-images-products/ech-bases/gte-10775/python:3.9-micro-055961 AS RUNTIME

# Set up user (same as base image convention)
RUN groupadd -g 29001 -o testuser \
    && useradd -m N testuser -u 29001 -g 29001 -s /bin/bash testuser

ARG BUILD_ARTIFACT
ENV ARG_BUILD_ARTIFACT=${BUILD_ARTIFACT}

ENV PATH=$PATH:/usr/local/bin \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/opt/app

# Copy installed packages from builder
COPY --from=BUILD /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application files
COPY --chown=testuser:testuser main.py /opt/app/
COPY --chown=testuser:testuser src/ /opt/app/src/
COPY --chown=testuser:testuser config/ /opt/app/config/

# Set timezone
RUN ln -snf /usr/share/zoneinfo/Asia/Hong_Kong /etc/localtime \
    && echo "Asia/Hong_Kong" > /etc/timezone \
    || true

USER testuser

WORKDIR /opt/app

# Headless Qt for container deployment
ENV QT_QPA_PLATFORM=offscreen
ENV DISPLAY=:99

CMD ["python3", "main.py"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python3 -c "import src.core.config_loader; print('OK')" || exit 1
