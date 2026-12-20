"""Публичные точки входа, которые Vulture не видит при проверке только src."""

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.Client import Client

# Получение менеджера для диагностики и проверки состояния извне.
Client.get_account_manager

# Предопределённые ответы исходного API. Каждый доступен клиентам библиотеки.
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
