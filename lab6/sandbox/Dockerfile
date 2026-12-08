# Sandbox chay ma do DataAnalysisAgent sinh ra (Lab 6, ADR-0004)
# Build:  docker build -t imrs-sandbox:1.0 lab6/sandbox
FROM python:3.12-slim

# Chi cai thu vien phan tich can thiet, co dinh phien ban (khong cai pip luc chay)
RUN pip install --no-cache-dir pandas==2.2.3 matplotlib==3.9.2 \
    && rm -rf /root/.cache

# Tao user khong co quyen root, khong co shell dang nhap
RUN groupadd --system sandbox \
    && useradd --system --gid sandbox --home-dir /work --shell /usr/sbin/nologin sandbox \
    && mkdir -p /work \
    && chown sandbox:sandbox /work

WORKDIR /work
USER sandbox

# Ma duoc truyen qua stdin, khong mount ma nguon hay secrets cua backend vao container
ENTRYPOINT ["python", "-I", "-"]
