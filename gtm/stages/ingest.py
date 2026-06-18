import csv
from pathlib import Path
from urllib.parse import urlparse

from gtm.models import AccountInput, IngestResult

REQUIRED_COLUMNS = {"name", "domain", "source_url", "discovery_query"}


def read_accounts_csv(path: Path) -> IngestResult:
    with path.open(newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = set(reader.fieldnames or [])
        missing_columns = sorted(REQUIRED_COLUMNS - fieldnames)
        if missing_columns:
            msg = f"Missing required CSV columns: {', '.join(missing_columns)}"
            raise ValueError(msg)

        accounts: list[AccountInput] = []
        seen_domains: set[str] = set()
        duplicate_count = 0
        source_row_count = 0

        for row_number, row in enumerate(reader, start=2):
            source_row_count += 1
            account = AccountInput(
                name=_required_text(row.get("name"), "name", row_number),
                domain=normalize_domain(row.get("domain")),
                source_url=_optional_text(row.get("source_url")),
                discovery_query=_optional_text(row.get("discovery_query")),
            )

            if account.domain is not None:
                if account.domain in seen_domains:
                    duplicate_count += 1
                    continue
                seen_domains.add(account.domain)

            accounts.append(account)

    return IngestResult(
        accounts=accounts,
        source_row_count=source_row_count,
        duplicate_count=duplicate_count,
    )


def normalize_domain(value: str | None) -> str | None:
    text = _optional_text(value)
    if text is None:
        return None

    parseable = text if "://" in text else f"https://{text}"
    parsed = urlparse(parseable)
    host = parsed.netloc or parsed.path.split("/", maxsplit=1)[0]
    normalized = host.lower().removeprefix("www.").strip()
    return normalized or None


def _required_text(value: str | None, field_name: str, row_number: int) -> str:
    text = _optional_text(value)
    if text is None:
        msg = f"Missing required value for {field_name!r} on row {row_number}"
        raise ValueError(msg)
    return text


def _optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    text = value.strip()
    return text or None
