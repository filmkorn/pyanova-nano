# Development

## Requirements

- Python 3.11 or newer
- Git

## Setup

Create a virtual environment and install Hatch in it:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip hatch
```

Install the project with development tools (Hatch creates its environment automatically):

```bash
hatch run pip install -e ".[dev]"
```

If you also need to regenerate the protobuf stubs, include the `proto` extra:

```bash
hatch run pip install -e ".[dev,proto]"
```

## Run tests

```bash
hatch run test:test
```

Hatch creates the test environment automatically. To use a specific Python version (for example if the default `3.12` is not installed):

```bash
hatch run +py=3.13 test:test
```

Run tests with coverage:

```bash
hatch run test:cov
```

## Regenerate protobuf stubs

After changing `pyanova_nano/proto/messages.proto` (and with the `proto` extra installed as shown above):

```bash
hatch run python -m grpc_tools.protoc \
  -I pyanova_nano/proto \
  --python_out=pyanova_nano/proto \
  --pyi_out=pyanova_nano/proto \
  pyanova_nano/proto/*.proto
```

## Formatting

Formatting is enforced with `black` and `isort` (configuration in `pyproject.toml`). The generated protobuf stubs are excluded.

Check formatting (this is what CI runs):

```bash
hatch run lint:check
```

To apply formatting:

```bash
hatch run lint:format
```

Hatch creates the lint environment automatically, so no extra install step is needed.
