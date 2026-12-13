"""Result type for handling success/failure without exceptions"""

from typing import TypeVar, Generic, Union, Callable
from dataclasses import dataclass

T = TypeVar("T")
E = TypeVar("E")


@dataclass
class Success(Generic[T]):
    """Represents a successful result"""

    value: T

    def is_success(self) -> bool:
        return True

    def is_failure(self) -> bool:
        return False

    def unwrap(self) -> T:
        return self.value

    def unwrap_or(self, default: T) -> T:
        return self.value

    def map(self, func: Callable[[T], Union[T, E]]) -> "Result[T, E]":
        try:
            return Success(func(self.value))
        except Exception as e:
            return Failure(e)


@dataclass
class Failure(Generic[E]):
    """Represents a failed result"""

    error: E

    def is_success(self) -> bool:
        return False

    def is_failure(self) -> bool:
        return True

    def unwrap(self):
        raise ValueError(f"Called unwrap on Failure: {self.error}")

    def unwrap_or(self, default):
        return default

    def map(self, func):
        return self


# Type alias for Result
Result = Union[Success[T], Failure[E]]
