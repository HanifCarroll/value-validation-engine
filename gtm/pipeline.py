from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from gtm.config import load_icp_config
from gtm.infra.db import DEFAULT_DB_PATH, connect_database, initialize_database, persist_run
from gtm.models import AccountRecord, PipelineRun, RunSummary
from gtm.stages.ingest import read_accounts_csv


def start_account_run(
    input_path: Path,
    icp_path: Path,
    db_path: Path = DEFAULT_DB_PATH,
) -> RunSummary:
    load_icp_config(icp_path)
    ingest_result = read_accounts_csv(input_path)

    created_at = datetime.now(UTC)
    run_id = f"run_{uuid4().hex}"
    run = PipelineRun(
        id=run_id,
        input_path=input_path,
        icp_path=icp_path,
        status="ingested",
        created_at=created_at,
        account_count=len(ingest_result.accounts),
        duplicate_count=ingest_result.duplicate_count,
    )
    accounts = [
        AccountRecord(
            id=f"acct_{uuid4().hex}",
            run_id=run_id,
            name=account.name,
            domain=account.domain,
            source_url=account.source_url,
            discovery_query=account.discovery_query,
            created_at=created_at,
        )
        for account in ingest_result.accounts
    ]

    connection = connect_database(db_path)
    try:
        initialize_database(connection)
        persist_run(connection, run, accounts)
    finally:
        connection.close()

    return RunSummary(
        run_id=run_id,
        status=run.status,
        account_count=run.account_count,
        duplicate_count=run.duplicate_count,
        input_path=input_path,
        icp_path=icp_path,
        db_path=db_path,
    )
