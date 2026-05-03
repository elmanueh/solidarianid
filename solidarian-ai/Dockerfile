FROM cgr.dev/chainguard/python:latest-dev AS builder

ARG TORCH_VARIANT=cpu
ARG INSTALL_BITSANDBYTES=false

ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

# Keep dependency installation cache-friendly by copying only dependency metadata first.
COPY pyproject.toml /build/pyproject.toml

RUN python - <<'PY'
import tomllib
import re
from pathlib import Path

project = tomllib.loads(Path('/build/pyproject.toml').read_text(encoding='utf-8'))
deps = project['project']['dependencies']

def dep_name(spec: str) -> str:
    spec_no_marker = spec.split(';', 1)[0].strip()
    match = re.match(r'([A-Za-z0-9_.-]+)', spec_no_marker)
    return (match.group(1) if match else spec_no_marker).lower()

core_deps: list[str] = []
torch_dep = ''
bitsandbytes_dep = ''

for dep in deps:
    name = dep_name(dep)
    if name == 'torch':
        torch_dep = dep
        continue
    if name == 'bitsandbytes':
        bitsandbytes_dep = dep
        continue
    core_deps.append(dep)

Path('/build/requirements-core.txt').write_text(
    '\n'.join(core_deps) + '\n',
    encoding='utf-8',
)
if torch_dep:
    Path('/build/requirements-torch.txt').write_text(torch_dep + '\n', encoding='utf-8')
if bitsandbytes_dep:
    Path('/build/requirements-bitsandbytes.txt').write_text(
        bitsandbytes_dep + '\n',
        encoding='utf-8',
    )
PY

RUN python -m venv /build/.venv \
  && /build/.venv/bin/pip install --upgrade pip \
  && /build/.venv/bin/pip install --no-cache-dir --requirement /build/requirements-core.txt \
  && if [ -f /build/requirements-torch.txt ]; then \
  TORCH_SPEC="$(cat /build/requirements-torch.txt)"; \
  if [ "$TORCH_VARIANT" = "cpu" ]; then \
  /build/.venv/bin/pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "$TORCH_SPEC"; \
  else \
  /build/.venv/bin/pip install --no-cache-dir "$TORCH_SPEC"; \
  fi; \
  fi \
  && if [ "$INSTALL_BITSANDBYTES" = "true" ] && [ -f /build/requirements-bitsandbytes.txt ]; then \
  /build/.venv/bin/pip install --no-cache-dir --requirement /build/requirements-bitsandbytes.txt; \
  fi

# Create dedicated user and groups metadata to copy into distroless runtime image.
RUN mkdir -p /build/runtime/etc \
  && cp /etc/passwd /build/runtime/etc/passwd \
  && cp /etc/group /build/runtime/etc/group \
  && printf 'solidarian:x:10001:10001:Solidarian Service User:/home/solidarian:/sbin/nologin\n' >> /build/runtime/etc/passwd \
  && printf 'solidarian:x:10001:\n' >> /build/runtime/etc/group \
  && printf 'solidarian-ml:x:10002:solidarian\n' >> /build/runtime/etc/group \
  && mkdir -p /build/runtime/models \
  && mkdir -p /build/runtime/home/solidarian


FROM cgr.dev/chainguard/python:latest AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  PATH=/code/.venv/bin:$PATH \
  HOME=/home/solidarian \
  HF_HOME=/home/solidarian/.cache/huggingface \
  TRANSFORMERS_CACHE=/home/solidarian/.cache/huggingface/transformers

WORKDIR /code

USER root

COPY --from=builder /build/.venv /code/.venv
COPY --from=builder /build/runtime/etc/passwd /etc/passwd
COPY --from=builder /build/runtime/etc/group /etc/group
COPY --chown=10001:10001 --from=builder /build/runtime/models /code/models
COPY --chown=10001:10001 --from=builder /build/runtime/home/solidarian /home/solidarian

COPY --chown=10001:10001 main.py /code/main.py
COPY --chown=10001:10001 src /code/src
COPY --chown=10001:10001 tf-idf /code/tf-idf

USER solidarian

# Ensure runtime uses the virtualenv interpreter with installed app dependencies.
ENTRYPOINT ["/code/.venv/bin/python"]

EXPOSE 8000

# Run FastAPI as a Python module using the virtualenv interpreter entrypoint.
CMD ["-m", "fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]