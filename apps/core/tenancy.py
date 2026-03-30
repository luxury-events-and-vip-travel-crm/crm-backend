from contextvars import ContextVar


_current_org_id: ContextVar[str | None] = ContextVar("current_org_id", default=None)
_current_user_id: ContextVar[int | None] = ContextVar("current_user_id", default=None)


def set_current_org_id(org_id: str | None):
    return _current_org_id.set(org_id)


def reset_current_org_id(token):
    _current_org_id.reset(token)


def get_current_org_id() -> str | None:
    return _current_org_id.get()


def set_current_user_id(user_id: int | None):
    return _current_user_id.set(user_id)


def reset_current_user_id(token):
    _current_user_id.reset(token)


def get_current_user_id() -> int | None:
    return _current_user_id.get()
