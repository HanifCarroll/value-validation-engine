from pathlib import Path

import pytest

from gtm.stages.ingest import normalize_domain, read_accounts_csv


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Example.com", "example.com"),
        ("www.example.com", "example.com"),
        ("https://www.example.com/careers", "example.com"),
        ("", None),
        (None, None),
    ],
)
def test_normalize_domain(raw: str | None, expected: str | None) -> None:
    assert normalize_domain(raw) == expected


def test_read_accounts_csv_dedupes_by_domain(tmp_path: Path) -> None:
    csv_path = tmp_path / "accounts.csv"
    csv_path.write_text(
        "\n".join(
            [
                "name,domain,source_url,discovery_query",
                "Acme,acme.example,https://example.com/acme,query",
                "Acme Duplicate,https://www.acme.example/jobs,https://example.com/acme/jobs,query",
                "Beta,beta.example,https://example.com/beta,query",
            ]
        )
    )

    result = read_accounts_csv(csv_path)

    assert result.source_row_count == 3
    assert result.duplicate_count == 1
    assert [account.name for account in result.accounts] == ["Acme", "Beta"]
    assert [account.domain for account in result.accounts] == ["acme.example", "beta.example"]


def test_read_accounts_csv_requires_expected_columns(tmp_path: Path) -> None:
    csv_path = tmp_path / "accounts.csv"
    csv_path.write_text("name,domain\nAcme,acme.example\n")

    with pytest.raises(ValueError, match="Missing required CSV columns"):
        read_accounts_csv(csv_path)
