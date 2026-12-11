from app.support.types import CheckResult, checked
from abc import ABC, abstractmethod
from app.support.types import CheckResult, checked, identifier, choice, boolean, date_only, Repository
from app.support.types import name as valid_name, country as valid_country
from app.support.errors import DomainError

class CustomerEligibilityRule(ABC):
    @abstractmethod
    def check(self, entity, context):
        raise NotImplementedError

class AllowedCategoryRule(CustomerEligibilityRule):
    def __init__(self, values):
        self._values = frozenset(values)
        for value in self._values:
            choice(value, ('STANDARD', 'PREMIUM', 'BUSINESS'), "INVALID_CONFIG")

    def check(self, entity, context):
        if entity.category not in self._values:
            return CheckResult(False, 'CUSTOMER_CATEGORY_DENIED')
        return CheckResult(True)

class AllowedOperationRule(CustomerEligibilityRule):
    def __init__(self, values):
        self._values = frozenset(values)
        for value in self._values:
            choice(value, ('PURCHASE', 'CASH_WITHDRAWAL'), "INVALID_CONFIG")

    def check(self, entity, context):
        if context.operation_type not in self._values:
            return CheckResult(False, 'OPERATION_DENIED')
        return CheckResult(True)

class OnlineConsentRule(CustomerEligibilityRule):

    def check(self, entity, context):
        # Требовать согласие клиента для интернет покупок.
        if context.channel == "ONLINE" and not entity.online_consent:
            return CheckResult(False, "ONLINE_CONSENT_REQUIRED")
        return CheckResult(True)

class EligibilityRuleGroup(CustomerEligibilityRule):
    """Последовательность правил: первый отказ, без изменения входных объектов."""

    def __init__(self, rules):
        # Сохранить отдельный кортеж ссылок на переданные правила.
        self._rules = tuple(rules)

        # Проверить, что каждое правило реализует общий интерфейс.
        for rule in self._rules:
            if not isinstance(rule, CustomerEligibilityRule):
                raise DomainError("INVALID_CONFIG")

    def check(self, entity, context):
        # Проверять правила по порядку до первого отказа.
        for rule in self._rules:
            result = checked(rule.check(entity, context))
            if not result.allowed:
                return result

        # Если все правила разрешили операцию, вернуть успех.
        return CheckResult(True)

class ChannelEligibilityRule(CustomerEligibilityRule):
    def __init__(self, allowed_channels):
        # Преобразовать каналы в множество и обработать неверную конфигурацию.
        try:
            self._allowed_channels = frozenset(allowed_channels)
        except TypeError:
            raise DomainError("INVALID_CONFIG") from None
        # Проверить, что указаны только поддерживаемые каналы.
        for channel in self._allowed_channels:
            choice(channel, ("POS", "ONLINE"), "INVALID_CONFIG")

    def check(self, entity, context):
        # Запретить операцию, если канал не входит в разрешённый набор.
        if context.channel not in self._allowed_channels:
            return CheckResult(False, "CUSTOMER_CHANNEL_DENIED")

        # Разрешить операцию, если канал подходит.
        return CheckResult(True)
