import unittest
from unittest.mock import Mock

from omnidimension import Client


def make_client() -> Client:
    client = Client('x' * 12)
    client.request = Mock(return_value={"status": 200, "json": {}})
    return client


class WireCase(unittest.TestCase):
    def setUp(self) -> None:
        self.client = make_client()

    def assert_sent(self, method: str, path: str, **expected: object) -> None:
        call = self.client.request.call_args
        self.assertEqual(call.args, (method, path))
        sent = {k: v for k, v in call.kwargs.items() if v not in (None, {})}
        self.assertEqual(sent, expected)


class TestChat(WireCase):
    def test_create_session_sends_only_what_is_given(self) -> None:
        self.client.chat.create_session(5)
        self.assert_sent("POST", "chat/sessions/create", json_data={'agent_id': 5})
        self.client.chat.create_session(5, mode="live", custom_variables={'a': 1},
                                        tool_results={})
        self.assert_sent("POST", "chat/sessions/create", json_data={
            'agent_id': 5, 'mode': 'live', 'custom_variables': {'a': 1}, 'tool_results': {}})

    def test_send_message(self) -> None:
        self.client.chat.send_message(9, "Hi")
        self.assert_sent("POST", "chat/sessions/9/message", json_data={'message': 'Hi'})
        self.client.chat.send_message(9, "Hi", tool_results={'t': 1})
        self.assert_sent("POST", "chat/sessions/9/message",
                         json_data={'message': 'Hi', 'tool_results': {'t': 1}})

    def test_end_session(self) -> None:
        self.client.chat.end_session(9)
        self.assert_sent("POST", "chat/sessions/9/end")

    def test_get_session(self) -> None:
        self.client.chat.get_session(9)
        self.assert_sent("GET", "chat/sessions/9")
