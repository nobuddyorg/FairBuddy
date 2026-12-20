# FairBuddy

![Python](https://img.shields.io/badge/python-3.14%2B-blue?logo=python&logoColor=white)
![UV](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/Onyx-Nostalgia/uv/8b198970a10b3dd9abd284715349abb855019dc2/assets/badge/v0.json)
![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)
![Ty](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ty/main/assets/badge/v0.json)
[![CI](https://github.com/nobuddyorg/FairBuddy/actions/workflows/ci.yml/badge.svg)](https://github.com/nobuddyorg/FairBuddy/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/nobuddyorg/FairBuddy/graph/badge.svg?token=YLKGK4Y3YA)](https://codecov.io/gh/nobuddyorg/FairBuddy)
![Pytest](https://img.shields.io/badge/tested_with-pytest-blue?logo=pytest)
![Mutation score](https://nobuddyorg.github.io/FairBuddy/badges/mutation-badge.svg)
![OpenGrep](https://img.shields.io/badge/security-opengrep-blue)
![Zizmor](https://img.shields.io/badge/security-zizmor-blue)
![CodeQL](https://img.shields.io/badge/security-CodeQL-blue?logo=github)
![Pulumi](https://img.shields.io/badge/infrastructure-pulumi-orange?logo=pulumi)
![AWS](https://img.shields.io/badge/cloud-aws-orange?logo=amazon-aws)
![Activity](https://img.shields.io/github/last-commit/nobuddyorg/FairBuddy?logo=github)
![GitHub stars](https://img.shields.io/github/stars/nobuddyorg/FairBuddy?style=social)
[![License](https://img.shields.io/github/license/nobuddyorg/FairBuddy)](https://github.com/nobuddyorg/FairBuddy/blob/main/LICENSE)

To install the dependencies, run:

```bash
./boot.sh
```

_**Note**: This bootstrap script is designed for Unix-like environments (Linux/macOS) and relies on common tools such as bash and standard CLI utilities. Supporting native Windows (e.g., PowerShell) would introduce additional maintenance overhead and platform-specific complexity. Since this bootstrap is intended for developer use only and not part of the end-user product, Linux/macOS are the primary supported environments. Windows users are encouraged to use WSL2 as a compatible execution environment._

## Architecture

The decisions are in [docs/decisions.md](docs/decisions.md). The diagrams are in [docs/architecture.drawio](docs/architecture.drawio).

![User flow](docs/architecture-user.png)

![Deployment](docs/architecture-deployment.png)

## Run FairBuddy

Use `./buddy.sh` in CLI to gain access to all features.
With `./buddy.sh --help` you will get the complete usage overview (auto-generated).

E.g. run:

```bash
./buddy.sh test unit
```

for a unit test execution.

## Pre-commit Hooks

This project uses [prek](https://prek.j178.dev/) to enforce code quality before each commit.

### Setup

The hooks are installed automatically by `boot.sh`. To install them manually:

```bash
uv run prek install
uv run prek install --hook-type commit-msg
```

They can always be run by:

```bash
uv run prek run --all-files
```

or

```bash
./buddy.sh test precommit
```

The same check is done remotely during PullRequest action runs.

### Commit Message Format

Commit messages must follow Conventional Commits:

```text
feat: add expense splitting
fix: correct DynamoDB table name
docs: update README with setup instructions
chore: bump ruff to 0.15.1
```

## Docker Desktop Installation (for macOS)

This is required to run GitHub Actions locally with act.

You can install Docker Desktop using their own installer from [https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/) or using HomeBrew.

- Install Docker Desktop via Homebrew Cask:

    ```bash
    brew install --cask docker
    ```

- Open Docker Desktop from `/Applications`.

    Wait until the whale icon says “Docker is running”.

- Verify installation:

    ```bash
    docker info
    docker run hello-world
    ```

## Running GitHub Actions Locally (act)

Once Docker Desktop is running:

- act is installed by `./boot.sh` (see `.brewfile`).

- Create a `.secrets` file if your workflow uses secrets:

    ```config
    AWS_ACCESS_KEY_ID=your_aws_access_key_id_here
    AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here
    AWS_DEFAULT_REGION=your_default_region_here
    PULUMI_CONFIG_PASSPHRASE=your_pulumi_passphrase_here
    ```

- Run the Pull Request workflow:

    ```bash
    act pull_request --secret-file .secrets
    ```

    or

    ```bash
    ./buddy.sh test action
    ```

Choose `medium`-Image if asked.
