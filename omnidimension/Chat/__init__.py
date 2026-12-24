from typing import Any, Dict, Optional


class Chat():
    def __init__(self, client):
        self.client = client

    def create_session(self, agent_id: int, mode: Optional[str] = None,
                       custom_variables: Optional[Dict[str, Any]] = None,
                       tool_results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        data = {'agent_id': agent_id}
        optional = {'mode': mode, 'custom_variables': custom_variables,
                    'tool_results': tool_results}
        data.update({k: v for k, v in optional.items() if v is not None})
        return self.client.post("chat/sessions/create", data=data)

    def send_message(self, session_id: int, message: str,
                     tool_results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        data = {'message': message}
        if tool_results is not None:
            data['tool_results'] = tool_results
        return self.client.post(f"chat/sessions/{session_id}/message", data=data)

    def end_session(self, session_id: int) -> Dict[str, Any]:
        return self.client.post(f"chat/sessions/{session_id}/end")

    def get_session(self, session_id: int) -> Dict[str, Any]:
        return self.client.get(f"chat/sessions/{session_id}")
