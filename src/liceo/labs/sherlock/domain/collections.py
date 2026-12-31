from typing import Generic, TypeVar, Callable


T = TypeVar("T")
K = TypeVar("K")


class TrackedCollection(Generic[T, K]):
    def __init__(
        self,
        items=(),
        id_getter: Callable[[T], K] = lambda item: item.id,
    ):
        self._id_getter = id_getter
        self._items: dict[K, T] = {
            id_getter(item): item for item in items
        }
        self._removed: dict[K, T] = {}

    @property
    def removed(self) -> tuple[T, ...]:
        return tuple(self._removed.values())

    def get(self, item_id: K) -> T | None:
        return self._items.get(item_id)

    def append(self, item: T) -> None:
        item_id = self._id_getter(item)
        self._items[item_id] = item
        self._removed.pop(item_id, None)

    def remove_by_id(self, item_id: K) -> T:
        item = self._items.pop(item_id)
        self._removed[item_id] = item
        return item

    def remove(self, item: T) -> T:
        return self.remove_by_id(item.id)


    @property
    def first(self) -> T | None:
        return next(iter(self._items.values()), None)

    @property
    def last(self) -> T | None:
        return next(reversed(self._items.values()), None)


    @property
    def last_id(self) -> K | None:
        if not self._items:
            return None

        return next(reversed(self._items))

    def __contains__(self, item_id: K) -> bool:
        return item_id in self._items

    def __iter__(self):
        return iter(self._items.values())

    def __len__(self) -> int:
        return len(self._items)