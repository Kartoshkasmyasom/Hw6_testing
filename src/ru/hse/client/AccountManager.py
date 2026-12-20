from collections import deque
from threading import Lock

from ru.hse.Account import Account, SessionId
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


class AccountManager:
    _SERVER_ERRORS = (
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
    )

    def __init__(
        self,
        serv: IAuthorizationSource | None,
        server_accounts_data: IAccountDataSource | None,
    ) -> None:
        self._initialized = False
        self.init(serv, server_accounts_data)
        self.exceptions_list: deque[OperationException] = deque()
        self.active_accounts: dict[str, Account] = {}
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()

    def init(
        self,
        auth_source: IAuthorizationSource | None,
        data_source: IAccountDataSource | None,
    ) -> None:
        if self._initialized:
            raise OperationException(OperationResponse.ALREADY_INITIATED_RESPONSE)
        if auth_source is None or data_source is None:
            raise OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source
        self._initialized = True

    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None

    def register(self, login: str | None, password: str | None) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self._record_error(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            if login in self.active_accounts:
                self._record_error(OperationResponse.ALREADY_INITIATED)
                return None
            return self._store_account(login, self.call_register(login, encoded))

    def login(self, login: str | None, password: str | None) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self._record_error(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is not None:
                self._record_error(
                    OperationResponse.ALREADY_LOGGED, active.active_session
                )
                return None
            return self._store_account(login, self.call_login(login, encoded))

    def _store_account(self, login: str, response: OperationResponse) -> Account | None:
        if response.code != OperationResponse.SUCCEED:
            self.register_exception(OperationException(response))
            return None
        account = response.body
        if not isinstance(account, Account):
            self._record_error(OperationResponse.INCORRECT_RESPONSE, response)
            return None
        self.active_accounts[login] = account
        return account

    def call_register(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.register(login, password)
        if response.code in (*self._SERVER_ERRORS, OperationResponse.ALREADY_INITIATED):
            return response
        return self._session_response(login, response)

    def call_login(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.login(login, password)
        if response.code in (
            *self._SERVER_ERRORS,
            OperationResponse.NO_USER_INCORRECT_PASSWORD,
            OperationResponse.ALREADY_LOGGED,
        ):
            return response
        return self._session_response(login, response)

    def _session_response(
        self, login: str, response: OperationResponse
    ) -> OperationResponse:
        session = response.body
        if (
            response.code != OperationResponse.SUCCEED
            or type(session) is not int
            or session < 0
        ):
            return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
        account = Account(login)
        account.active_session = SessionId(session)
        account.init_data_storage(self.server_accounts_data)
        return OperationResponse(OperationResponse.SUCCEED, account)

    def call_logout(self, account: Account) -> OperationResponse:
        session = account.get_active_session()
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in (
            *self._SERVER_ERRORS,
            OperationResponse.SUCCEED,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        ):
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def logout(self, account: Account | None) -> bool:
        if account is None or not account.get_login():
            self._record_error(OperationResponse.NULL_ARGUMENT)
            return False

        login = account.get_login()
        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is None:
                self._record_error(OperationResponse.NOT_LOGGED)
                return False
            response = self.call_logout(active)
            if response.code != OperationResponse.SUCCEED:
                self.register_exception(OperationException(response))
                return False
            del self.active_accounts[login]
            return True

    def _record_error(self, code: int, body: object = None) -> None:
        self.register_exception(OperationException(OperationResponse(code, body)))

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
