"""Action metadata for agent-discoverable instrument methods."""

from __future__ import annotations

import inspect
from dataclasses import asdict, dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class ActionMeta:
    """Self-description for an instrument action."""

    name: str
    long_running: bool = False
    cancellable: bool = False
    chart_type: str = ""
    param_schema: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_ACTION_META_ATTR = "_ylab_action_meta"


def action(
    *,
    long_running: bool = False,
    cancellable: bool = False,
    chart_type: str = "",
    param_schema: dict[str, Any] | None = None,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Mark a method as an agent-callable instrument action."""

    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        setattr(
            fn,
            _ACTION_META_ATTR,
            ActionMeta(
                name=fn.__name__,
                long_running=long_running,
                cancellable=cancellable,
                chart_type=chart_type,
                param_schema=param_schema or {},
            ),
        )
        return fn

    return decorator


def collect_actions(obj: Any) -> dict[str, ActionMeta]:
    """Collect public methods decorated with ``@action``."""

    actions: dict[str, ActionMeta] = {}
    for name in dir(obj):
        if name.startswith("_"):
            continue
        method = getattr(obj, name)
        fn = getattr(method, "__func__", method)
        meta = getattr(fn, _ACTION_META_ATTR, None)
        if meta is None:
            continue
        if not callable(method):
            continue
        if inspect.iscoroutinefunction(fn):
            continue
        actions[name] = meta
    return actions

