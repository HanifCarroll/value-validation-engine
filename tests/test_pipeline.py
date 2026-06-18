import sqlite3
from pathlib import Path

from gtm.pipeline import start_account_run


def test_start_account_run_persists_run_and_deduped_accounts(tmp_path: Path) -> None:
    input_path = tmp_path / "accounts.csv"
    input_path.write_text(
        "\n".join(
            [
                "name,domain,source_url,discovery_query",
                "Acme,acme.example,https://example.com/acme,query",
                "Acme Duplicate,www.acme.example,https://example.com/acme/jobs,query",
                "Beta,beta.example,https://example.com/beta,query",
            ]
        )
    )
    icp_path = tmp_path / "icp.yaml"
    icp_path.write_text(
        "\n".join(
            [
                "name: test",
                "version: 0",
                "description: Test ICP",
                "criteria: []",
                "disqualifiers: []",
                "score:",
                "  qualification_threshold: 0",
            ]
        )
    )
    db_path = tmp_path / "state" / "gtm.db"

    summary = start_account_run(input_path=input_path, icp_path=icp_path, db_path=db_path)

    assert summary.status == "ingested"
    assert summary.account_count == 2
    assert summary.duplicate_count == 1

    connection = sqlite3.connect(db_path)
    try:
        run_row = connection.execute(
            "select id, account_count, duplicate_count from runs"
        ).fetchone()
        account_rows = connection.execute(
            "select name, domain from accounts order by name"
        ).fetchall()
    finally:
        connection.close()

    assert run_row is not None
    assert run_row[0] == summary.run_id
    assert run_row[1] == 2
    assert run_row[2] == 1
    assert account_rows == [("Acme", "acme.example"), ("Beta", "beta.example")]
