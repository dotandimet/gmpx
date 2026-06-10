from __future__ import annotations

import base64
from email import message_from_bytes
import os
import stat
from importlib import resources
from pathlib import Path

import typer
from google.auth.transport.requests import Request
import gmpx_skill
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from rich.console import Console
from rich.table import Table

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CONFIG_DIR = Path.home() / ".config" / "gmpx"
TOKEN_FILE = CONFIG_DIR / "token.json"
DEFAULT_CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"

app = typer.Typer(help="Read Gmail from the command line")
console = Console()


def ensure_config_dir() -> None:
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(mode=0o700)
        return

    mode = stat.S_IMODE(CONFIG_DIR.stat().st_mode)
    if mode != 0o700:
        raise typer.Exit(
            f"Config directory permissions must be 700, found {oct(mode)}: {CONFIG_DIR}"
        )


def ensure_secure_file(path: Path) -> None:
    if not path.exists():
        return

    mode = stat.S_IMODE(path.stat().st_mode)
    if mode != 0o600:
        raise typer.Exit(f"File permissions must be 600, found {oct(mode)}: {path}")


def get_credentials(
    credentials_file: str | None = None, force_auth: bool = False
) -> Credentials:
    ensure_config_dir()
    creds = None

    if not force_auth and TOKEN_FILE.exists():
        ensure_secure_file(TOKEN_FILE)
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json())
        TOKEN_FILE.chmod(0o600)
        ensure_secure_file(TOKEN_FILE)
        return creds

    credentials_path = Path(
        credentials_file
        or os.environ.get("GMAIL_CREDENTIALS_FILE", "")
        or DEFAULT_CREDENTIALS_FILE
    )

    if not credentials_path.exists():
        raise typer.BadParameter(
            f"Credentials file not found: {credentials_path}\n\n"
            "Provide a credentials file using one of:\n"
            "  --credentials-file /path/to/credentials.json\n"
            "  GMAIL_CREDENTIALS_FILE=/path/to/credentials.json\n"
            f"  {DEFAULT_CREDENTIALS_FILE} (default location)\n\n"
            "Download the OAuth client credentials JSON from Google Cloud Console and store it with permissions 0600."
        )

    ensure_secure_file(credentials_path)

    flow = InstalledAppFlow.from_client_secrets_file(
        str(credentials_path),
        SCOPES,
    )
    creds = flow.run_local_server(port=0)
    TOKEN_FILE.write_text(creds.to_json())
    TOKEN_FILE.chmod(0o600)
    ensure_secure_file(TOKEN_FILE)
    return creds


def gmail_service():
    return build("gmail", "v1", credentials=get_credentials())


def install_skill(destination: Path) -> Path:
    skill_dir = destination / ".agents/skills" / "gmpx"
    skill_dir.mkdir(parents=True, exist_ok=True)
    target = skill_dir / "SKILL.md"

    content = resources.files(gmpx_skill).joinpath("SKILL.md").read_text()
    target.write_text(content)

    return target


@app.command(name="auth")
def auth_mail(
    credentials_file: str | None = typer.Option(None, "--credentials-file"),
    force: bool = typer.Option(False, "--force", help="Recreate token even if valid"),
) -> None:
    """Authenticate with Gmail and persist a token."""
    get_credentials(credentials_file=credentials_file, force_auth=force)
    console.print("[green]Authentication successful[/green]")


@app.command(name="list")
def list_mail(limit: int = 10, page_token: str | None = None) -> None:
    """List recent messages."""
    service = gmail_service()
    result = (
        service.users()
        .messages()
        .list(userId="me", maxResults=limit, pageToken=page_token)
        .execute()
    )

    table = Table(title="Recent Gmail Messages")
    table.add_column("ID")
    table.add_column("From")
    table.add_column("Date")
    table.add_column("Subject")

    for msg in result.get("messages", []):
        full = service.users().messages().get(userId="me", id=msg["id"]).execute()
        headers = full["payload"].get("headers", [])
        subject = next(
            (h["value"] for h in headers if h["name"].lower() == "subject"),
            "(no subject)",
        )
        sender = next((h["value"] for h in headers if h["name"].lower() == "from"), "")
        date = next((h["value"] for h in headers if h["name"].lower() == "date"), "")
        table.add_row(msg["id"], sender, date, subject)

    console.print(table)

    next_page_token = result.get("nextPageToken")
    if next_page_token:
        console.print(f"\nNext page token: {next_page_token}")


@app.command(name="search")
def search_mail(query: str, limit: int = 10, page_token: str | None = None) -> None:
    """Search Gmail using Gmail query syntax."""
    service = gmail_service()
    result = (
        service.users()
        .messages()
        .list(
            userId="me",
            q=query,
            maxResults=limit,
            pageToken=page_token,
        )
        .execute()
    )

    table = Table(title="Search Results")
    table.add_column("ID")
    table.add_column("From")
    table.add_column("Date")
    table.add_column("Subject")

    for msg in result.get("messages", []):
        full = service.users().messages().get(userId="me", id=msg["id"]).execute()
        headers = full["payload"].get("headers", [])
        subject = next(
            (h["value"] for h in headers if h["name"].lower() == "subject"),
            "(no subject)",
        )
        sender = next((h["value"] for h in headers if h["name"].lower() == "from"), "")
        date = next((h["value"] for h in headers if h["name"].lower() == "date"), "")
        table.add_row(msg["id"], sender, date, subject)

    console.print(table)

    next_page_token = result.get("nextPageToken")
    if next_page_token:
        console.print(f"\nNext page token: {next_page_token}")


@app.command(name="skill")
def skill_mail(
    project_dir: Path = typer.Argument(Path(".")),
) -> None:
    """Install the gmpx Agent Skill into a project."""
    target = install_skill(project_dir.resolve())
    console.print(f"[green]Installed skill:[/green] {target}")


@app.command(name="read")
def read_mail(message_id: str) -> None:
    """Read a specific message."""
    service = gmail_service()
    msg = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="raw",
        )
        .execute()
    )

    raw = base64.urlsafe_b64decode(msg["raw"])
    email_message = message_from_bytes(raw)

    console.print(f"[bold]Subject:[/bold] {email_message.get('Subject', '')}")
    console.print(f"[bold]From:[/bold] {email_message.get('From', '')}")
    console.print()

    if email_message.is_multipart():
        for part in email_message.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    console.print(payload.decode(errors="replace"))
                    break
    else:
        payload = email_message.get_payload(decode=True)
        if payload:
            console.print(payload.decode(errors="replace"))


if __name__ == "__main__":
    app()
