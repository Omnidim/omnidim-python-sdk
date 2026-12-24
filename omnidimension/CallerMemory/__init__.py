from typing import Any, Dict, Optional


class CallerMemory():
    def __init__(self, client):
        self.client = client

    def list_callers(self, q: Optional[str] = None, conflicts: Optional[str] = None,
                     offset: Optional[int] = None,
                     user_id: Optional[int] = None) -> Dict[str, Any]:
        values = {'q': q, 'conflicts': conflicts, 'offset': offset, 'user_id': user_id}
        params = {k: v for k, v in values.items() if v is not None}
        return self.client.get("caller_memory/callers", params=params)

    def get_caller(self, caller_id: int, user_id: Optional[int] = None) -> Dict[str, Any]:
        params = {'user_id': user_id} if user_id is not None else None
        return self.client.get(f"caller_memory/callers/{caller_id}", params=params)
