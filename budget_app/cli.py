import argparse
import csv
import sys
from pathlib import Path

from .repositories import BudgetRepository, CategoryRepository, TransactionRepository
from .services import BudgetService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("data"))

    subparsers = parser.add_subparsers(dest="command", required=True)

    # 거래 추가
    add_parser = subparsers.add_parser("add")
    add_parser.set_defaults(handler=handle_add)

    # 목록 조회
    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("--limit", type=int, default=10)
    list_parser.set_defaults(handler=handle_list)

    # 수정
    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("--id", type=int, required=True)
    update_parser.add_argument("--date")
    update_parser.add_argument("--type", choices=["income", "expense"])
    update_parser.add_argument("--category")
    update_parser.add_argument("--amount", type=int)
    update_parser.add_argument("--memo")
    update_parser.add_argument("--tags")
    update_parser.set_defaults(handler=handle_update)

    # 삭제
    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("--id", type=int, required=True)
    delete_parser.set_defaults(handler=handle_delete)

    # 검색
    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("--from", dest="start_date")
    search_parser.add_argument("--to", dest="end_date")
    search_parser.add_argument("--category")
    search_parser.add_argument("--type", choices=["income", "expense"])
    search_parser.add_argument("--q")
    search_parser.add_argument("--tag")
    search_parser.set_defaults(handler=handle_search)

    # 월별 요약
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("--month", required=True)
    summary_parser.add_argument("--top", type=int, default=3)
    summary_parser.set_defaults(handler=handle_summary)

    # 예산
    budget_parser = subparsers.add_parser("budget")
    budget_subparsers = budget_parser.add_subparsers(dest="budget_command", required=True)

    budget_set_parser = budget_subparsers.add_parser("set")
    budget_set_parser.add_argument("--month", required=True)
    budget_set_parser.add_argument("--amount", type=int, required=True)
    budget_set_parser.set_defaults(handler=handle_budget_set)

    # 카테고리 관리
    category_parser = subparsers.add_parser("category")
    category_subparsers = category_parser.add_subparsers(dest="category_command", required=True)

    category_subparsers.add_parser("add").set_defaults(handler=handle_category_add)
    category_subparsers.add_parser("list").set_defaults(handler=handle_category_list)
    category_subparsers.add_parser("remove").set_defaults(handler=handle_category_remove)

    # 가져오기
    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("--from", dest="file_path", type=Path, required=True)
    import_parser.set_defaults(handler=handle_import)

    # 내보내기
    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--out", dest="file_path", type=Path, required=True)
    export_parser.add_argument("--month")
    export_parser.add_argument("--from", dest="start_date")
    export_parser.add_argument("--to", dest="end_date")
    export_parser.set_defaults(handler=handle_export)

    return parser


def handle_add(service: BudgetService, args: argparse.Namespace) -> None:
    print("handle_add 호출")


def handle_list(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_list 호출 (limit={args.limit})")


def handle_update(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_update 호출 (id={args.id})")


def handle_delete(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_delete 호출 (id={args.id})")


def handle_search(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_search 호출 (category={args.category})")


def handle_summary(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_summary 호출 (month={args.month}, top={args.top})")


def handle_budget_set(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_budget_set 호출 (month={args.month}, amount={args.amount})")


def handle_category_add(service: BudgetService, args: argparse.Namespace) -> None:
    name = input("카테고리명: ").strip()
    service.add_category(name)
    print(f"[추가 완료] {name}")


def handle_category_list(service: BudgetService, args: argparse.Namespace) -> None:
    for name in service.list_categories():
        print(f"- {name}")


def handle_category_remove(service: BudgetService, args: argparse.Namespace) -> None:
    name = input("삭제할 카테고리명: ").strip()
    service.remove_category(name)
    print(f"[삭제 완료] {name}")


def handle_import(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_import 호출 (file_path={args.file_path})")


def handle_export(service: BudgetService, args: argparse.Namespace) -> None:
    print(f"handle_export 호출 (file_path={args.file_path})")


def create_service(data_dir: Path) -> BudgetService:
    transaction_repo = TransactionRepository(data_dir)
    category_repo = CategoryRepository(data_dir)
    budget_repo = BudgetRepository(data_dir)

    transaction_repo.initialize()
    category_repo.initialize()
    budget_repo.initialize()

    return BudgetService(transaction_repo, category_repo, budget_repo)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        service = create_service(args.data_dir)
        args.handler(service, args)
    except (ValueError, OSError, csv.Error, EOFError) as error:
        print(f"[오류] {error}", file=sys.stderr)
        print("[힌트] 입력값과 저장 파일을 확인하세요.", file=sys.stderr)
        return 1

    return 0
