import csv
import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from tempfile import TemporaryDirectory

from .models import Transaction

Row = dict[str, str]
Fields = tuple[str, ...]

CSV_FIELDS = ("date", "type", "category", "amount", "memo", "tags")


# CSV 파일 읽기
def read_rows(path: Path, fields: Fields, *, optional: Fields = ()) -> Iterator[Row]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        header = reader.fieldnames or []

        # 헤더 검증
        missing = set(fields) - set(header)
        extra = set(header) - set(fields) - set(optional)

        if missing or extra or len(header) != len(set(header)):
            raise ValueError(f"{path.name}의 CSV 헤더를 확인하세요.")

        # 한 행씩 반환
        for row in reader:
            if None in row or any(row[name] is None for name in fields):
                raise ValueError(
                    f"{path.name} {reader.line_num}행의 열 개수를 확인하세요."
                )

            for name in optional:
                row[name] = row.get(name) or ""

            yield row


# CSV 파일 저장
def write_rows(path: Path, fields: Fields, rows: Iterable[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=path.parent) as temp_dir:
        temp_path = Path(temp_dir) / "data.csv"

        with temp_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fields)

            writer.writeheader()
            writer.writerows(rows)

            file.flush()
            os.fsync(file.fileno())

        # 모든 행을 기록한 뒤에만 원본을 교체
        os.replace(temp_path, path)


# CSV 파일 초기화
def initialize_csv(
    path: Path,
    fields: Fields,
    defaults: Iterable[Row] | None = None,
) -> None:
    if path.exists() and path.stat().st_size > 0:
        first = next(read_rows(path, fields), None)

        if first is not None or defaults is None:
            return

    write_rows(path, fields, defaults or ())


# Transaction 객체를 CSV 행으로 변환
def to_row(tx: Transaction) -> Row:
    return {
        "date": tx.date,
        "type": tx.type,
        "category": tx.category,
        "amount": str(tx.amount),
        "memo": tx.memo,
        "tags": ",".join(tx.tags),
    }


# CSV 행을 Transaction 객체로 변환
def from_row(row: Row, transaction_id: int) -> Transaction:
    kind = row["type"]

    if kind not in ("income", "expense"):
        raise ValueError("거래 타입은 income 또는 expense여야 합니다.")

    return Transaction(
        id=transaction_id,
        type=kind,
        date=row["date"],
        amount=int(row["amount"]),
        category=row["category"],
        memo=row.get("memo", ""),
        tags=[tag.strip() for tag in row.get("tags", "").split(",") if tag.strip()],
    )


# 외부 CSV 가져오기
def read_import(path: Path, first_id: int) -> Iterator[Transaction]:
    rows = read_rows(path, CSV_FIELDS[:4], optional=CSV_FIELDS[4:])

    for transaction_id, row in enumerate(rows, start=first_id):
        yield from_row(row, transaction_id)


# 외부 CSV 내보내기
def write_export(path: Path, transactions: Iterable[Transaction]) -> None:
    write_rows(path, CSV_FIELDS, (to_row(tx) for tx in transactions))