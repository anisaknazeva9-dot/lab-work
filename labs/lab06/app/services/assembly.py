from app.services.customer_service import CustomerService
from app.support.types import Repository
from app.domain.eligibility import (
    AllowedCategoryRule,
    AllowedOperationRule,
    OnlineConsentRule,
    EligibilityRuleGroup,
)

def build_service(repository=None, rules=None):
    # Создать репозиторий, если он не был передан.
    repository = repository if repository is not None else Repository("customer_id")

    # Если правила не переданы, собрать стандартную группу правил.
    if rules is None:
        rule_group = EligibilityRuleGroup([
            AllowedCategoryRule({"STANDARD", "PREMIUM"}),
            AllowedOperationRule({"PURCHASE"}),
            OnlineConsentRule(),
        ])

        # Передать сервису список, содержащий группу правил.
        rules = [rule_group]

    # Если правила переданы явно, использовать именно их.
    return CustomerService(repository, rules)
