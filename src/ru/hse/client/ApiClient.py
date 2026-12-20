import requests
from icmplib import ICMPLibError, ping as icmp_ping

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, data: dict[str, str | int | float]) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}/{path}", json=data, timeout=10
            )
            response.raise_for_status()
        except (requests.ConnectionError, requests.Timeout) as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except requests.RequestException as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))
        return OperationResponse.from_string(response.text)

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> OperationResponse:
        # Интерфейс называет сумму balance, прежний клиент принимал amount.
        if balance is not None and amount is not None:
            raise TypeError("Specify only one of balance or amount")
        value = balance if balance is not None else amount
        if value is None:
            raise TypeError("Missing deposit amount")
        return self._post(
            "account/deposit", {"login": login, "session": session, "amount": value}
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post("account/logout", {"login": login, "session": active_session})

    def ping(self, host: str, retry_count: int) -> bool:
        try:
            for _ in range(1 + max(0, retry_count)):
                if icmp_ping(host, count=1, timeout=2, privileged=False).is_alive:
                    return True
        except (ICMPLibError, OSError, ValueError):
            return False
        return False
