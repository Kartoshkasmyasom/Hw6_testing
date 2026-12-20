# Аналитический отчёт по ДЗ 6

## Разбор ошибок

Сходные замечания объединены. Ниже приведены фрагменты изменённых методов. В исходной версии Flake8 выдал 56 замечаний, Pyrefly — 39 ошибок. Bandit нашёл 12 замечаний, после исправления отступа — 16 (до этого один файл не разбирался).

### 1. Ошибка отступа (E999).

`client/AccountManager.py`

Было:

```python
def call_register(self, login: str, password: str) -> OperationResponse:
        assert self.server_auth_data is not None
        response = self.server_auth_data.register(login, password)
```

Стало:

```python
    def call_register(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.register(login, password)
```

Метод call_register был объявлен за пределами класса. Из-за неверных отступов Pyrefly также сообщал об отсутствующих методах и путях без return. Pytest не мог собрать тесты.

### 2. Неиспользуемые импорты и форматирование (F401, E203, E303, E305, E501, W292, W293).

`client/ApiClient.py`

Было:

```python
from contextlib import closing
from urllib.parse import urlencode

import subprocess
import requests
```

```python
class ApiClient (IAccountDataSource, IAuthorizationSource):
    def __init__(self, url):
        self.connection_uri = url
```

Стало:

```python
import requests
from icmplib import ICMPLibError, ping as icmp_ping
```

```python
class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url.rstrip("/")
```

Удалены лишние импорты. Исправлены пробелы, отступы и переводы строк, код отформатирован Black. E203 и E305 исправлены в OperationResponse.py.

### 3. Необъявленный random, неверный тип списка и неиспользуемый ключ (F821, B311).

`Account.py`

Было:

```python
    def __init__(self, login):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self._private_key = [None] * 256
        self.active_session = None

        r = random.Random(hash(login))
        for i in range(len(self._private_key)):
            self._private_key[i] = f"{r.getrandbits(64)} {r.random()}"
```

Стало:

```python
    def __init__(self, login: str) -> None:
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None
```

Генерация _private_key нигде не использовалась. Удалена вместе с random. Явно заданы типы полей и номера сессии.

### 4. Высокая когнитивная сложность (CCR001).

`Account.py`

Было:

```python
        response = self.storage.deposit(self.login, self.active_session, amount)
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        elif response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
            return 42
        elif response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        elif response.code == OperationResponse.SUCCEED:
            if isinstance(response.body, float):
                return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
```

Стало:

```python
        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._balance_response(response)
```

```python
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
```

Общая обработка ответов вынесена в _balance_response. Сложность withdraw снизилась с 11 до 5, deposit с 8 до 2, get_balance с 9 до 3. Недостижимый return 42 в deposit удалён.

### 5. Сложный разбор ответа и недостижимая ветка (CCR001).

`OperationResponse.py`

Было:

```python
            if ind > -1:
                code = int(string[:ind])
                string = string[ind+1:]
                ind = string.find("|")
                mode = int(string[:ind])
                if mode == 1:
                    return OperationResponse(code, string[ind+1:])
                elif mode == 2:
                    return OperationResponse(code, cls._response_from_string(string[ind+1:]))
                elif mode == 3:
                    return OperationResponse(code, cls.from_string(string[ind + 1 :]))
                elif False:
                    return 42
```

Стало:

```python
    def _parse_body(cls, body: str) -> object:
        mode, separator, payload = body.partition("|")
        if not separator:
            raise ValueError("Missing response body")
        if mode == "1":
            return payload
        if mode == "2":
            return _decode_number(payload)
        if mode == "3":
            return cls.from_string(payload)
        raise ValueError("Unknown response mode")
```

Разделены разбор кода и тела ответа. Убрана ветка elif False, обработка ошибок стала явной. Сложность from_string снизилась с 8 до 3.

### 6. Вызов строки как функции (Pyrefly not-callable).

`OperationResponse.py`

Было:

```python
    def __str__(self) -> str:
        sb = self.code_to_error_message(self.code)
        if self.body is not None:
            sb += f"[{str(self.body)}]"
            return sb()
        return sb
```

Стало:

```python
    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message
```

Теперь возвращается строка с сообщением об ошибке.

### 7. Неправильные аргументы OperationException (Pyrefly bad-argument-count, missing-argument, unexpected-keyword).

`client/AccountManager.py`

Было:

```python
                        self.register_exception(OperationException(OperationResponse.INCORRECT_RESPONSE, response))
```

```python
                    self.register_exception(OperationException(code=OperationResponse.INCORRECT_RESPONSE, body=response))
```

Стало:

```python
    def _record_error(self, code: int, body: object = None) -> None:
        self.register_exception(OperationException(OperationResponse(code, body)))
```

Исключение принимает один объект OperationResponse. Обработка ответа и регистрация ошибок вынесены в _store_account и _record_error.

### 8. Использование assert для проверки инициализации (B101).

`client/AccountManager.py`

Было:

```python
    def call_login(self, login: str, password: str) -> OperationResponse:
        assert self.server_auth_data is not None
        response = self.server_auth_data.login(login, password)
```

Стало:

```python
        if self._initialized:
            raise OperationException(OperationResponse.ALREADY_INITIATED_RESPONSE)
        if auth_source is None or data_source is None:
            raise OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source
        self._initialized = True
```

Проверки перенесены в init. В отличие от assert, они работают и при запуске Python с оптимизацией. Параметры источников проверяются на None.

### 9. Неопределённый timeout, строковый аргумент sleep и HTTP-запросы без тайм-аута (F821, B113, B501).

`client/ApiClient.py`

Было:

```python
            response = requests.post(
                f"{self.connection_uri}/account/withdraw",
                json=json_body,
                headers=headers
            )
            response.raise_for_status()
            if timeout == -999:
                import time
                time.sleep("5")
            return OperationResponse.from_string(response.text)
```

```python
            response = requests.post(
                f"{self.connection_uri}/account/deposit",
                json=json_body,
                headers=headers,
                verify=False,
            )
```

Стало:

```python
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
```

Все шесть HTTP-операций (регистрация, вход, выход, баланс, пополнение и снятие) используют _post. Удалены ветка с timeout и параметр verify=False. Тайм-аут 10 секунд ограничивает ожидание соединения и чтения, проверка TLS осталась включена по умолчанию.

### 10. Имя аргумента deposit не совпадало с интерфейсом (Pyrefly bad-override-param-name).

`client/ApiClient.py`

Было:

```python
    def deposit(self, login, session, amount):
```

Стало:

```python
    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> OperationResponse:
```

```python
        if balance is not None and amount is not None:
            raise TypeError("Specify only one of balance or amount")
        value = balance if balance is not None else amount
        if value is None:
            raise TypeError("Missing deposit amount")
```

Добавлен параметр balance из интерфейса. Прежнее имя amount оставлено для совместимости. Передача обоих аргументов или отсутствие суммы вызывает ошибку.

### 11. Небезопасный запуск ping через shell (B404, B602).

`client/ApiClient.py`

Было:

```python
    def ping_server(self, host: str):
        return subprocess.Popen(f"ping -1 {host}", shell=True)
    
    def ping(self, host: str, retry_count: int) -> bool:
        proc = subprocess.Popen(f"ping -c 1 {host}", shell=True)
        return proc.wait() == 0
```

Стало:

```python
    def ping(self, host: str, retry_count: int) -> bool:
        try:
            for _ in range(1 + max(0, retry_count)):
                if icmp_ping(host, count=1, timeout=2, privileged=False).is_alive:
                    return True
        except (ICMPLibError, OSError, ValueError):
            return False
        return False
```

Вместо subprocess используется icmplib (новая зависимость). Хост больше не подставляется в команду оболочки. retry_count учитывается при повторных попытках. Неиспользуемый ping_server удалён.

### 12. Несовместимая сериализация с pickle (B403).

`OperationResponse.py`

Было:

```python
            serialized = pickle.dumps(obj)
            return base64.b64encode(serialized).decode('utf-8')
```

```python
            data = base64.b64decode(string)
            file_like = BytesIO(data)
            java_obj = load(file_like)
            return java_obj.value
```

Стало:

```python
def _encode_number(value: object) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        header = _LONG
    elif type(value) is float:
        header = _DOUBLE
    else:
        raise TypeError("Expected a session number or a balance")
    data = header + struct.pack(_FORMATS[header], value)
    return base64.b64encode(data).decode("ascii")


def _decode_number(text: str) -> int | float:
    data = base64.b64decode(text, validate=True)
    for header, fmt in _FORMATS.items():
        if data.startswith(header):
            return struct.unpack(fmt, data.removeprefix(header))[0]
    raise ValueError("Unsupported Java number")
```

До исправления запись выполнялась в формате pickle, а чтение ожидало формат Java. Числа теперь записываются и читаются через struct в формате Java (Long и Double, также поддерживается чтение Integer). Заголовки проверяются по известному формату. Поддержка строк и вложенных ответов сохранена. Удалена зависимость javaobj-py3.

### 13. Неиспользуемый helper_function.

`OperationResponse.py`

Было:

```python
    def helper_function():
        main_answer = 42
        return main_answer
        print("Answer to the main question is 42.")
```

Стало:

Код удалён.

Метод не вызывался, не имел параметра self и содержал недостижимый print.

### 14. Пустая строка как пароль по умолчанию (B107).

`client/AccountManager.py`

Было:

```python
    @staticmethod
    def get_encoded_password(password: str = "") -> Optional[str]:
        return f"encoded_{password}" if password else None
```

Стало:

```python
    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None
```

Значение параметра password по умолчанию изменено с пустой строки на None. Формат encoded_ сохранён для совместимости с сервером.

### 15. Отсутствие явных типов полей, возвращаемых значений и проверок типов ответа.

`OperationResponse.py и client/AccountManager.py`

Было:

```python
    ACCOUNT_MANAGER_RESPONSE = None
```

```python
    def __init__(self, code: int, body: Any = None):
        self.code = code
        self.body = body
```

```python
    def get_exceptions(self) -> Collection[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)  # Return a copy to avoid modification
```

Стало:

```python
    ACCOUNT_MANAGER_RESPONSE: ClassVar["OperationResponse"]
```

```python
    def __init__(self, code: int, body: object = None) -> None:
        self.code = code
        self.body = body
```

```python
    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
```

Предопределённые ответы явно объявлены через ClassVar, тело ответа имеет тип object. get_exceptions возвращает list, поэтому Client может получать срез. Типы параметров и возвращаемых значений добавлены в Account, AccountManager, Client, ApiClient и OperationException.

### 16. Номер первой сессии 0 ошибочно считался отсутствием сессии.

`client/AccountManager.py и Account.py`

Было:

```python
            answer = response.body
            if answer and isinstance(answer, int):  # Assuming int instead of Long
                account = Account(login)
                account.active_session = answer
                account.init_data_storage(self.server_accounts_data)
                return OperationResponse(code=OperationResponse.SUCCEED, body=account)
```

```python
        if not account.get_active_session():
            return OperationResponse(code=OperationResponse.NOT_LOGGED)
        response = self.server_auth_data.logout(account.get_login(), account.get_active_session())
```

Стало:

```python
class SessionId(int):
    """Сервер нумерует сессии с нуля. Отсутствие сессии обозначено None."""

    def __bool__(self) -> bool:
        return self >= 0
```

```python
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
```

```python
        session = account.get_active_session()
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
```

На новой базе сервер выдаёт номер 0. Отсутствие сессии теперь проверяется через is None. SessionId наследует int, сохраняет номер 0 при передаче серверу и позволяет проверять наличие действующей сессии как логическое значение.

### 17. Дублирование обработки ошибок и баланса.

`client/Client.py`

Было:

```python
        if account is None:
            exs = self.account_manager.get_exceptions()[size:]
            for oe in exs:
                if oe.response.code in [
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.ALREADY_INITIATED,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR
                ]:
                    raise oe
                else:
                    print(oe)
```

```python
        response = account.get_balance()
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
        else:
            raise OperationException(response)
        return float('nan')
```

Стало:

```python
    def _handle_errors(self, start: int, operation_errors: set[int]) -> None:
        expected = self._COMMON_ERRORS | operation_errors
        for error in self.account_manager.get_exceptions()[start:]:
            if error.response.code in expected:
                raise error
            print(error)
```

```python
    def _balance_from(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
            return float("nan")
        raise OperationException(response)
```

```python
    def get_balance(account: Account) -> float:
        return Client._balance_from(account.get_balance())
```

Общие проверки вынесены в _handle_errors и _balance_from, а успешная обработка баланса проверяет тип float. В AccountManager выход из аккаунта дополнительно выполняется под accounts_lock. В Client конструктор принимает URL и может использовать переданный отдельно источник данных. В OperationException добавлены тип ответа и вызов super().__init__(resp).

## Настройки анализаторов

- В `.flake8` указан `max-line-length = 88`. Black по умолчанию использует длину строки 88, Flake8 — 79. Настройка согласует их работу, правило E501 продолжает действовать.
- Black запускается с `--check --diff` по одному файлу, так как групповой запуск с --diff в локальном окружении требовал недоступного сокета. Flake8 проверяет src с `--extend-ignore=CCR001`. Правило сложности отдельно проверяется с `--select=CCR001 --max-cognitive-complexity=7`, как указано в задании.
- `pyrefly.toml` оставлен без изменений. Добавлен пакет `types-requests` для аннотаций типов requests.
- Версии анализаторов зафиксированы в `requirements-dev.txt`. Bandit проверяет весь src без фильтрации по уровню.

## Обоснование исключений

Директивы `# noqa`, `# type: ignore` и `# nosec` в src не использовались. В Vulture сохранены семь публичных имён через `vulture_whitelist.py`:

- `Client.get_account_manager` — доступ к менеджеру аккаунтов извне.
- `OperationResponse.ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE` — предопределённые ответы исходного интерфейса, которые могут использовать клиенты библиотеки.

Эти имена не используются внутри src, их удаление изменило бы публичный интерфейс. Остальной неиспользуемый код проверяется обычным образом.

## Разбор Vulture

В src удалены неиспользуемые импорты, ping_server, helper_function, генерация _private_key и недостижимые ветки. Первоначальный вывод Vulture содержал ошибку разбора AccountManager и 38 замечаний. После восстановления структуры класса были доступны его обращения к Account. После исправлений `vulture src vulture_whitelist.py` завершился с кодом 0.

Отдельно выполнен `vulture tests`. Получено 117 замечаний.

Ложные срабатывания (84):

- 78 присваиваний `return_value` — используются для задания результата моков.
- 5 присваиваний `side_effect` — задают поведение моков.
- `server_for_tests` — фикстура с autouse=True, вызывается автоматически pytest.

Действительно лишние записи (33):

- 28 переменных `encoded_password` и 3 `encodedIncorrect` — значения вычисляются, но не читаются.
- `manager = None` в TestServerlessAccountManagerAuth.py:212 — лишнее присваивание.
- `a.activeSession = session_id` в TestServerlessClientIntegrationAuth.py:148 — имя отличается от `active_session`. Этот тест проверяет отсутствие аккаунта в кеше, поэтому запись не влияет на результат.

Исходные тесты оставлены без изменений.
