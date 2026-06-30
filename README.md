# gmpx

A command-line tool for reading Gmail using the Gmail API.

## Preface

Lots of people working with coding agents think "I know, let's get this thing
to read my email, then it can solve all my problems". Then they look for a tool
and decide to write their own, which I think is what Google's AI mode really pushed
me towards. Using a [coding agent](https://pi.dev/), that's pretty easy
and sort of fun!
(Here's a [blog post about it by some dude](https://raf.dev/blog/gmail-cli/))
A week after making this, I discovered
[pi-skills](https://github.com/badlogic/pi-skills), by the creator of
[pi](https://pi.dev/), which references _his_ version of a [gmail
CLI](https://www.npmjs.com/package/@mariozechner/gmcli), as well as one for
[Google Calendar](https://www.npmjs.com/package/@mariozechner/gccli) and for
[Google Drive](https://www.npmjs.com/package/@mariozechner/gdcli). Since they
have 10x-100x more users than this, I'd use those.
Google AI mode alsa pointed me to [gogcli](https://gogcli.sh/) from the Openclaw
project which looks very extensive and [Google Workspace CLI](https://github.com/googleworkspace/cli)
which comes from Google itself.

## Requirements

- A [Google Cloud](https://console.cloud.google.com/) project with the Gmail
  API enabled
- [mise](https://mise.jdx.dev/) (will install uv and Python)
- [uv](https://docs.astral.sh/uv/) (can install Python)
- Python 3.13+

## Development Setup

Install toolchain versions:

```bash
mise install
```

Install dependencies:

```bash
uv sync
```

## Gmail Setup

1. Create or select a Google Cloud project.
2. Enable the Gmail API.
3. Create an OAuth Client ID for a Desktop Application.
4. Download the OAuth credentials JSON.
5. Place the file at `~/.config/gmpx/credentials.json` and restrict permissions
   (the tool requires the directory to be `0700` and the file to be `0600`):

```bash
mkdir -p ~/.config/gmpx && chmod 700 ~/.config/gmpx
mv ~/Downloads/client_secret_*.json ~/.config/gmpx/credentials.json
chmod 600 ~/.config/gmpx/credentials.json
```

Or provide it explicitly:

```bash
gmpx auth --credentials-file /path/to/credentials.json
```

Or via environment variable:

```bash
export GMAIL_CREDENTIALS_FILE=/path/to/credentials.json
```

(If you provide the credentials file via `--credentials-file` or the
`GMAIL_CREDENTIALS_FILE` environment variable, it will **not** be saved)

## Authentication

```bash
gmpx auth
```

Force a new OAuth flow:

```bash
gmpx auth --force
```

## Development Usage

```bash
uv run gmpx list
```

Examples:

```bash
uv run gmpx auth
uv run gmpx list
uv run gmpx search "newer_than:7d"
uv run gmpx read MESSAGE_ID
```

## Installation

Install as a local tool:

```bash
uv tool install .
```

Reinstall after changes:

```bash
uv tool install . --reinstall
```

Run directly:

```bash
gmpx list
```

## Commands

### Authenticate

```bash
gmpx auth
```

Options:

```bash
gmpx auth --force
gmpx auth --credentials-file /path/to/credentials.json
```

### List Messages

```bash
gmpx list
```

Options:

```bash
gmpx list --limit 50
gmpx list --page-token TOKEN
```

Displays message ID, sender, date, and subject.

### Search Messages

```bash
gmpx search "from:alice@example.com"
```

Options:

```bash
gmpx search "label:important" --limit 100
gmpx search "newer_than:30d" --page-token TOKEN
```

Uses standard Gmail search syntax.

### Read a Message

```bash
gmpx read MESSAGE_ID
```

Displays the message subject, sender, and plain-text body.

### Install Agent Skill

```bash
gmpx skill
```

Install the gmpx Agent Skill into a project at its default location.

```bash
gmpx skill /path/to/project
```

Options:

```bash
gmpx skill                           # install in current directory
gmpx skill /path/to/project          # install in a specific project
gmpx skill ~/Documents/code/my-app   # install with an absolute path
```

Installs the gmpx Agent Skill (SKILL.md) into `<project-dir>/.agents/skills/gmpx/`.
This skill teaches AI coding agents how to use gmpx commands (`list`, `search`,
`read`, `auth`) with full documentation of Gmail search syntax, pagination,
and workflow patterns. After installation, agents working in the project will
know how to read and search Gmail on your behalf.

## Testing

Run tests:

```bash
pytest
```

Or:

```bash
pytest -q
```
