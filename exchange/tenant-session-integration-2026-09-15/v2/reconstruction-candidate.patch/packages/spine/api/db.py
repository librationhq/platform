"""Owned tenant transactions for migrated API database units."""
from contextlib import contextmanager
import os

import psycopg

from packages.spine.tenancy import tenant_transaction


def _connection():
    return psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)


@contextmanager
def tenant_connection(tenant_id: str):
    """Keep LOCAL tenant context and commit/rollback within one checkout."""
    with _connection() as conn:
        with tenant_transaction(conn, tenant_id=tenant_id):
            yield conn
