from pathlib import Path
from threading import RLock
from tempfile import NamedTemporaryFile
from typing import Protocol
import os
from openpyxl import Workbook, load_workbook
from .models import Application

FIELDS = tuple(Application.model_fields)

class Repository(Protocol):
    def add(self, application: Application) -> None: ...
    def list(self) -> list[Application]: ...

class ExcelRepository:
    """Single-process demonstration storage; atomic replacement, never formula cells."""
    def __init__(self, path):
        self.path = Path(path)
        self.lock = RLock()

    def list(self):
        with self.lock:
            if not self.path.exists():
                return []
            book = load_workbook(self.path, read_only=True, data_only=True)
            try:
                rows = iter(book.active.values)
                if tuple(next(rows, ())) != FIELDS:
                    raise ValueError("Unexpected workbook schema")
                return [Application.model_validate({k: (v if v is not None else "") for k,v in zip(FIELDS,row)}) for row in rows]
            finally:
                book.close()

    def add(self, application):
        with self.lock:
            items = self.list()
            if any(a.id == application.id for a in items):
                raise ValueError("Duplicate application ID")
            book = Workbook()
            sheet = book.active
            sheet.title = "Applications"
            sheet.append(FIELDS)
            for app in [*items, application]:
                row = [getattr(app,k) for k in FIELDS]
                sheet.append(row)
                for cell, value in zip(sheet[sheet.max_row], row):
                    if isinstance(value,str):
                        cell.data_type = "s"
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=self.path.parent, suffix=".xlsx", delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                book.save(tmp_path)
                os.replace(tmp_path, self.path)
            finally:
                book.close()
                tmp_path.unlink(missing_ok=True)

def make_repository():
    return ExcelRepository(os.environ.get("OPENHIRE_EXCEL_PATH", "var/applications.xlsx"))


from sqlalchemy import MetaData, Table, Column, String, Text, Boolean, create_engine, select, update

class SqlRepository:
    def __init__(self, url):
        if url.startswith("sqlite:///") and url != "sqlite:///:memory:":
            Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True,exist_ok=True)
        self.engine = create_engine(url)
        self.metadata = MetaData()
        self.table = Table("applications",self.metadata,
            Column("id",String(36),primary_key=True),
            Column("name",String(100),nullable=False),
            Column("email",String(254),nullable=False),
            Column("job_id",String(50),nullable=False),
            Column("note",Text,nullable=False),
            Column("consent",Boolean,nullable=False),
            Column("created_at",String(40),nullable=False,index=True),
            Column("status",String(20),nullable=False,index=True))
        self.metadata.create_all(self.engine)

    def add(self, application):
        with self.engine.begin() as conn:
            conn.execute(self.table.insert().values(**application.model_dump()))

    def list(self):
        with self.engine.connect() as conn:
            return [Application.model_validate(dict(row)) for row in conn.execute(select(self.table).order_by(self.table.c.created_at.desc())).mappings()]

    def set_status(self, application_id, status):
        from .models import STATUSES
        if status not in STATUSES:
            raise ValueError("Invalid status")
        with self.engine.begin() as conn:
            result = conn.execute(update(self.table).where(self.table.c.id==application_id).values(status=status))
            return result.rowcount == 1


def make_repository():
    return SqlRepository(os.environ.get("OPENHIRE_DATABASE_URL", "sqlite:///var/applications.db"))
