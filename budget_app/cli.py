import argparse
from pathlib import Path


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


def handle_add(args: argparse.Namespace) -> None:
    print("handle_add 호출")


def handle_list(args: argparse.Namespace) -> None:
    print(f"handle_list 호출 (limit={args.limit})")


def handle_update(args: argparse.Namespace) -> None:
    print(f"handle_update 호출 (id={args.id})")


def handle_delete(args: argparse.Namespace) -> None:
    print(f"handle_delete 호출 (id={args.id})")


def handle_search(args: argparse.Namespace) -> None:
    print(f"handle_search 호출 (category={args.category})")


def handle_summary(args: argparse.Namespace) -> None:
    print(f"handle_summary 호출 (month={args.month}, top={args.top})")


def handle_budget_set(args: argparse.Namespace) -> None:
    print(f"handle_budget_set 호출 (month={args.month}, amount={args.amount})")


def handle_category_add(args: argparse.Namespace) -> None:
    print("handle_category_add 호출")


def handle_category_list(args: argparse.Namespace) -> None:
    print("handle_category_list 호출")


def handle_category_remove(args: argparse.Namespace) -> None:
    print("handle_category_remove 호출")


def handle_import(args: argparse.Namespace) -> None:
    print(f"handle_import 호출 (file_path={args.file_path})")


def handle_export(args: argparse.Namespace) -> None:
    print(f"handle_export 호출 (file_path={args.file_path})")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    args.handler(args)

    return 0