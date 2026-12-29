import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

import add_methods
from add_methods import Input

NOTE = Input("note_id", "path", True, {"type": "integer"})


def written(inputs, verb="put", path="/caller_memory/notes/{note_id}"):
    return add_methods.method_source("update_note", verb, path, inputs)


class TestMethodSource(unittest.TestCase):
    def test_sends_optional_inputs_only_when_given(self):
        self.assertEqual(written([
            NOTE, Input("text", "body", True, {"type": "string"}), Input("pinned", "body", False, {"type": "boolean"}),
            Input("user_id", "query", False, {"type": "integer"}),
        ]), '''    def update_note(self, note_id: int, text: str, *, pinned: Optional[bool] = None, user_id: Optional[int] = None) -> Dict[str, Any]:
        data = {'text': text}
        data.update({k: v for k, v in {'pinned': pinned}.items() if v is not None})
        params = {k: v for k, v in {'user_id': user_id}.items() if v is not None}
        return self.client.put(f"caller_memory/notes/{note_id}", data=data, params=params)
''')

    def test_escapes_a_text_id_and_takes_a_safe_retry_key(self):
        source = written([Input("note_id", "path", True, {"type": "string"}),
                          Input("Idempotency-Key", "header", False, {"type": "string"})], verb="post")
        self.assertIn("note_id = quote(note_id, safe='')", source)
        self.assertIn("idempotency_key: Optional[str] = None", source)
        self.assertIn("headers=headers", source)

    def test_brings_the_imports_a_method_needs(self):
        method = written([Input("note_id", "path", True, {"type": "string"})], verb="get")
        for source in ("from typing import Any\n\n", "class Notes:\n"):
            result = add_methods.with_imports(source, method)
            self.assertIn("from typing import Any, Dict\nfrom urllib.parse import quote\n", result)


class TestNames(unittest.TestCase):
    def test_drops_only_the_words_the_class_already_says(self):
        for resource, operation, name in (
            ("reseller", "setResellerMarkup", "set_markup"), ("chat", "createChatSession", "create_session"),
            ("bulk_call", "listBulkCallNumbers", "list_numbers"), ("agent", "listAgents", "list"),
        ):
            self.assertEqual(add_methods.method_name(resource, operation), name)


class TestByHand(unittest.TestCase):
    def reason(self, inputs, content="application/json", verb="post"):
        return add_methods.why_by_hand({}, verb, {"requestBody": {"content": {content: {}}}}, inputs)

    def test_says_why_the_usual_method_would_be_wrong(self):
        text = Input("text", "body", True, {"type": "string"})
        for reason, inputs, more in (
            ("multipart/form-data", [text], {"content": "multipart/form-data"}),
            ("cannot send a body", [text], {"verb": "delete"}),
            ("no named fields", [NOTE], {}),
            ("X-Mode", [text, Input("X-Mode", "header", False, {})], {}),
            ("cannot be an argument name", [Input("from", "body", True, {})], {}),
            ("None already means not sent", [Input("expiry", "body", False, {"type": ["string", "null"]})], {}),
            ("None already means not sent", [Input("expiry", "body", False, {"anyOf": [{"type": "null"}]})], {}),
        ):
            self.assertIn(reason, self.reason(inputs, **more))
        self.assertIsNone(self.reason([text, NOTE]))


if __name__ == "__main__":
    unittest.main()
