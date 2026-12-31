import pytest

from database import create_db, run_query


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.db")
    create_db(path)
    return path


def test_select(db):
    assert run_query("SELECT COUNT(*) FROM orders", db)[1] == [(100,)]


@pytest.mark.parametrize("sql", ["DELETE FROM orders", "DROP TABLE orders",
                                 "PRAGMA table_info(orders)"])
def test_blocks_non_reads(db, sql):
    with pytest.raises(Exception):
        run_query(sql, db)
      
