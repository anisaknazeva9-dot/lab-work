from app.domain.eligibility import CustomerEligibilityRule
from app.support.types import CheckResult

class LegacyAdapter(CustomerEligibilityRule):
    def __init__(self, legacy):
        self._legacy = legacy

    def check(self, entity, context):
        if not self._legacy.accepts(entity.category):
            return CheckResult(False, "CUSTOMER_CATEGORY_DENIED")
        return CheckResult(True)
