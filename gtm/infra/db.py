import sqlite3
from collections.abc import Sequence
from pathlib import Path

from gtm.models import AccountRecord, PipelineRun

DEFAULT_DB_PATH = Path(".gtm/gtm.db")


def connect_database(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        create table if not exists runs (
            id text primary key,
            input_path text not null,
            icp_path text not null,
            status text not null,
            created_at text not null,
            account_count integer not null,
            duplicate_count integer not null
        );

        create table if not exists accounts (
            id text primary key,
            run_id text not null references runs(id),
            name text not null,
            domain text,
            source_url text,
            discovery_query text,
            created_at text not null
        );

        create index if not exists idx_accounts_run_id on accounts(run_id);
        create unique index if not exists idx_accounts_run_domain
            on accounts(run_id, domain)
            where domain is not null;
        """
    )


def persist_run(
    connection: sqlite3.Connection,
    run: PipelineRun,
    accounts: Sequence[AccountRecord],
) -> None:
    with connection:
        connection.execute(
            """
            insert into runs (
                id,
                input_path,
                icp_path,
                status,
                created_at,
                account_count,
                duplicate_count
            )
            values (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.id,
                str(run.input_path),
                str(run.icp_path),
                run.status,
                run.created_at.isoformat(),
                run.account_count,
                run.duplicate_count,
            ),
        )
        connection.executemany(
            """
            insert into accounts (
                id,
                run_id,
                name,
                domain,
                source_url,
                discovery_query,
                created_at
            )
            values (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    account.id,
                    account.run_id,
                    account.name,
                    account.domain,
                    account.source_url,
                    account.discovery_query,
                    account.created_at.isoformat(),
                )
                for account in accounts
            ],
        )
