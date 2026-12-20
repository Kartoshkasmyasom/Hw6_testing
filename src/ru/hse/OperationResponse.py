import base64
import struct
from typing import ClassVar


def _number_header(name: bytes, serial_uid: int, field_type: bytes) -> bytes:
    """Заголовок ObjectOutputStream для числа с единственным полем value.

    Идентификаторы serialVersionUID взяты из ObjectStreamClass.lookup в Java.
    Сравнение всего заголовка позволяет читать только числа известного формата.
    """
    return (
        b"\xac\xed\x00\x05sr"  # STREAM_MAGIC, версия 5, объект и описание класса
        + struct.pack(">H", len(name))
        + name
        + struct.pack(">qBHc", serial_uid, 2, 1, field_type)  # Serializable, 1 поле
        + b"\x00\x05valuexr\x00\x10java.lang.Number"
        + struct.pack(">qBH", -8742448824652078965, 2, 0)  # Number не хранит полей
        + b"xp"  # конец описания класса, нет сериализуемого предка
    )


_LONG = _number_header(b"java.lang.Long", 4290774380558885855, b"J")
_DOUBLE = _number_header(b"java.lang.Double", -9172774392245257468, b"D")
_INTEGER = _number_header(b"java.lang.Integer", 1360826667806852920, b"I")
_FORMATS = {_LONG: ">q", _DOUBLE: ">d", _INTEGER: ">i"}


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


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    # Предопределенные экземпляры
    ACCOUNT_MANAGER_RESPONSE: ClassVar["OperationResponse"]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar["OperationResponse"]
    UNDEFINED_ERROR_RESPONSE: ClassVar["OperationResponse"]
    NOT_LOGGED_RESPONSE: ClassVar["OperationResponse"]
    INCORRECT_SESSION_RESPONSE: ClassVar["OperationResponse"]
    SUCCEED_RESPONSE: ClassVar["OperationResponse"]
    NO_MONEY_RESPONSE: ClassVar["OperationResponse"]
    ENCODING_ERROR_RESPONSE: ClassVar["OperationResponse"]
    ALREADY_INITIATED_RESPONSE: ClassVar["OperationResponse"]
    NULL_ARGUMENT_EXCEPTION: ClassVar["OperationResponse"]
    CONNECTION_ERROR_RESPONSE: ClassVar["OperationResponse"]

    def __init__(self, code: int, body: object = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        return f"{self.code}|2|{_encode_number(self.body)}"

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        try:
            code_text, separator, body = string.partition("|")
            code = int(code_text)
            if code < 0:
                raise ValueError("Negative response code")
            if not separator:
                return cls(code)
            return cls(code, cls._parse_body(body))
        except (ValueError, struct.error, RecursionError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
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

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message


# Инициализация статических экземпляров после определения класса
OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
