from .repositories import BudgetRepository, CategoryRepository, TransactionRepository


class BudgetService:
    def __init__(
        self,
        transaction_repo: TransactionRepository,
        category_repo: CategoryRepository,
        budget_repo: BudgetRepository,
    ) -> None:
        
        self.transaction_repo = transaction_repo
        self.category_repo = category_repo
        self.budget_repo = budget_repo

    def list_categories(self) -> list[str]:
        return self.category_repo.get_all()

    def add_category(self, name: str) -> None:
        self.category_repo.add(name)

    def remove_category(self, name: str) -> None:
        name = name.strip()

        if not self.category_repo.exists(name):
            raise ValueError("등록되지 않은 카테고리입니다.")

        if any(tx.category == name for tx in self.transaction_repo.iter_all()):
            raise ValueError(f"'{name}' 카테고리는 거래 내역에서 사용 중입니다.")

        self.category_repo.remove(name)
