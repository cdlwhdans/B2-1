from collections.abc import Iterator
from datetime import date
from heapq import merge
from pathlib import Path

from . import csv_io
from .models import Transaction


# 날짜 형식 검증
def _check_date(value: str) -> None:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"유효하지 않은 날짜입니다. {value}") from error

    if parsed.isoformat() != value:
        raise ValueError("날짜 형식은 YYYY-MM-DD여야 합니다.")


class CategoryRepository:
    FIELDS = ("name",)
    DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "etc")

    def __init__(self, data_dir: Path) -> None:
        self.file_path = data_dir / "categories.csv"

    # 카테고리 파일 초기화
    def initialize(self) -> None:
        defaults = ({"name": name} for name in self.DEFAULT_CATEGORIES)
        csv_io.initialize_csv(self.file_path, self.FIELDS, defaults)

    # 전체 카테고리 조회
    def get_all(self) -> list[str]:
        return [row["name"] for row in csv_io.read_rows(self.file_path, self.FIELDS)]

    # 카테고리 존재 여부 확인
    def exists(self, name: str) -> bool:
        return name in self.get_all()

    # 카테고리 추가
    def add(self, name: str) -> None:
        name = name.strip()
        names = self.get_all()

        if not name or name in names:
            raise ValueError("비어 있지 않은 새 카테고리명을 입력하세요.")

        names.append(name)
        self._save(names)

    # 카테고리 삭제
    def remove(self, name: str) -> None:
        names = self.get_all()

        if name not in names:
            raise ValueError("등록되지 않은 카테고리입니다.")

        names.remove(name)
        self._save(names)

    # 카테고리 저장
    def _save(self, names: list[str]) -> None:
        rows = ({"name": name} for name in names)
        csv_io.write_rows(self.file_path, self.FIELDS, rows)


class BudgetRepository:
    FIELDS = ("month", "amount")

    def __init__(self, data_dir: Path) -> None:
        self.file_path = data_dir / "budgets.csv"

    # 예산 파일 초기화
    def initialize(self) -> None:
        csv_io.initialize_csv(self.file_path, self.FIELDS)

    # 특정 월 예산 조회
    def get(self, month: str) -> int | None:
        for row in csv_io.read_rows(self.file_path, self.FIELDS):
            if row["month"] == month:
                return int(row["amount"])

        return None

    # 예산 등록 및 수정
    def set(self, month: str, amount: int) -> None:
        _check_date(f"{month}-01")

        if type(amount) is not int or amount <= 0:
            raise ValueError("예산은 양의 정수여야 합니다.")

        def rows() -> Iterator[csv_io.Row]:
            for row in csv_io.read_rows(self.file_path, self.FIELDS):
                if row["month"] != month:
                    yield row

            yield {"month": month, "amount": str(amount)}

        csv_io.write_rows(self.file_path, self.FIELDS, rows())


class TransactionRepository:
    FIELDS = ("id", *csv_io.CSV_FIELDS)

    def __init__(self, data_dir: Path) -> None:
        self.file_path = data_dir / "transactions.csv"

    # 거래 파일 초기화
    def initialize(self) -> None:
        csv_io.initialize_csv(self.file_path, self.FIELDS)

    # 전체 거래 스트리밍 조회
    def iter_all(self) -> Iterator[Transaction]:
        previous = None

        for row in csv_io.read_rows(self.file_path, self.FIELDS):
            tx = csv_io.from_row(row, int(row["id"]))
            key = (tx.date, tx.id)

            if previous is not None and key >= previous:
                raise ValueError("transactions.csv의 날짜와 ID 내림차순을 확인하세요.")

            previous = key
            yield tx

    # 다음 거래 ID 생성
    def next_id(self) -> int:
        return max((tx.id for tx in self.iter_all()), default=0) + 1

    # ID로 거래 조회
    def find_by_id(self, transaction_id: int) -> Transaction | None:
        for tx in self.iter_all():
            if tx.id == transaction_id:
                return tx

        return None

    # 거래 추가
    def add(self, transaction: Transaction) -> None:
        if self.find_by_id(transaction.id) is not None:
            raise ValueError("이미 존재하는 거래 ID입니다.")

        self._rewrite(insert=transaction)

    # 거래 수정
    def update(self, transaction: Transaction) -> bool:
        if self.find_by_id(transaction.id) is None:
            return False

        self._rewrite(remove_id=transaction.id, insert=transaction)
        return True

    # 거래 삭제
    def delete(self, transaction_id: int) -> bool:
        if self.find_by_id(transaction_id) is None:
            return False

        self._rewrite(remove_id=transaction_id)
        return True

    # 거래 파일 재작성
    def _rewrite(
        self,
        *,
        remove_id: int | None = None,
        insert: Transaction | None = None,
    ) -> None:
        if insert is not None:
            _check_date(insert.date)

            if any(type(n) is not int or n <= 0 for n in (insert.id, insert.amount)):
                raise ValueError("거래 ID와 금액은 양의 정수여야 합니다.")

            if insert.type not in ("income", "expense") or not insert.category.strip():
                raise ValueError("거래 타입과 카테고리를 확인하세요.")

        # 수정 또는 삭제할 기존 행 제외
        remaining = (tx for tx in self.iter_all() if tx.id != remove_id)
        added = () if insert is None else (insert,)

        # 날짜가 같으면 ID가 큰 거래를 먼저 저장
        ordered = merge(remaining, added, key=lambda tx: (tx.date, tx.id), reverse=True)
        rows = ({"id": str(tx.id), **csv_io.to_row(tx)} for tx in ordered)

        csv_io.write_rows(self.file_path, self.FIELDS, rows)