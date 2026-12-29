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
    def reason(self, inputs, content="application/json", verb="post", path="/notes", operation_id="addNote", schema=None):
        operation = {"operationId": operation_id, "requestBody": {"content": {content: {"schema": schema or {}}}}}
        return add_methods.why_by_hand({}, verb, path, operation, inputs)

    def test_says_why_the_usual_method_would_be_wrong(self):
        text = Input("text", "body", True, {"type": "string"})
        for reason, inputs, more in (
            ("multipart/form-data", [text], {"content": "multipart/form-data"}),
            ("cannot send a body", [text], {"verb": "delete"}),
            ("no named fields", [], {}),
            ("X-Mode header", [text, Input("X-Mode", "header", False, {})], {}),
            ("Idempotency-Key cookie", [text, Input("Idempotency-Key", "cookie", True, {})], {}),
            ("a get here cannot", [text], {"verb": "get"}),
            ("tenant cookie", [text, Input("tenant", "cookie", True, {})], {}),
            ("cannot be an argument name", [Input("from", "body", True, {})], {}),
            ("cannot be an argument name", [text, Input("self", "query", True, {})], {}),
            ("cannot be an argument name", [text, Input("quote", "path", True, {"type": "string"})], {"path": "/{quote}"}),
            ("not a plain id", [text, Input("id", "path", True, {})], {"path": "/{id}"}),
            ("path inputs differ", [text], {"path": "/notes/{note_id}"}),
            ("not a plain name", [text], {"operation_id": "x(self): evil()"}),
            ("unusual characters", [text], {"path": '/notes" + evil() + "'}),
            ("more than one shape", [text], {"schema": {"oneOf": []}}),
            ("None already means not sent", [Input("expiry", "body", False, {"type": ["string", "null"]})], {}),
            ("None already means not sent", [Input("expiry", "body", False, {"anyOf": [{"type": "null"}]})], {}),
        ):
            self.assertIn(reason, self.reason(inputs, **more) or "")
        self.assertIsNone(self.reason([text, NOTE], path="/notes/{note_id}"))


class TestReadingTheSpec(unittest.TestCase):
    def test_follows_references_and_shared_path_inputs(self):
        spec = {"components": {"requestBodies": {"Note": {"content": {"application/json": {"schema": {
            "required": ["text"], "properties": {"text": {"type": ["string", "null"]}}}}}}}}}
        item = {"parameters": [{"name": "note_id", "in": "path", "required": True, "schema": {"type": "integer"}}]}
        found = add_methods.inputs_of(spec, item, {"requestBody": {"$ref": "#/components/requestBodies/Note"}})
        self.assertEqual([(i.name, i.place, i.required, i.python_type) for i in found],
                         [("note_id", "path", True, "int"), ("text", "body", True, "Any")])

    def test_a_method_that_could_not_run_is_left_to_a_person(self):
        def left(name="preview", parameters=(), schema=None):
            operation = {"operationId": "previewAgent", "parameters": list(parameters)}
            if schema:
                operation["requestBody"] = {"content": {"application/json": {"schema": schema}}}
            return add_methods.usual_method({}, name, "post", "/agents/preview", {}, operation)

        self.assertIn("def preview", left()[0])
        for case in (left(name="import"), left(schema={"properties": {"other": True}}),
                     left(parameters=[{"name": "__debug__", "in": "query", "schema": {"type": "string"}}])):
            self.assertEqual(case[0], "")
            self.assertIn("could not be read", case[1])

    def test_an_operation_in_no_section_is_left_to_a_person(self):
        spec = {"paths": {"/notes": {"post": {"operationId": "addNote"}}}}
        self.assertIn("addNote", add_methods.add_missing(spec).by_hand[0])

    def test_the_filter_check_sees_filters_sent_through_a_helper(self):
        methods = add_methods.check_spec.sdk_methods()
        self.assertLessEqual({"q", "category"}, methods["GET workflow-node-types"][1])


if __name__ == "__main__":
    unittest.main()
