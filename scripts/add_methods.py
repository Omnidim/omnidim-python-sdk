#!/usr/bin/env python3
from __future__ import annotations

import argparse
import inspect
import keyword
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import check_spec
from check_spec import resolved

from omnidimension import Client

RETRY_KEY = "Idempotency-Key"
VERBS = ("get", "post", "put", "patch", "delete")
PYTHON_TYPES = {"integer": "int", "string": "str", "number": "float", "boolean": "bool",
                "array": "List[Any]", "object": "Dict[str, Any]"}
USED_IN_A_METHOD = {"self", "data", "params", "headers", "quote"}
TYPING_IMPORT = re.compile(r"^from typing import (.+)$", re.M)


@dataclass(frozen=True)
class Input:
    name: str
    place: str
    required: bool
    schema: dict

    @property
    def argument(self) -> str:
        return "idempotency_key" if self.name == RETRY_KEY else self.name

    @property
    def python_type(self) -> str:
        kind = self.schema.get("type")
        return PYTHON_TYPES.get(kind, "Any") if isinstance(kind, str) else "Any"


@dataclass
class Result:
    added: list[str] = field(default_factory=list)
    by_hand: list[str] = field(default_factory=list)


def sent_content(spec: dict, operation: dict) -> dict:
    return resolved(spec, operation.get("requestBody", {})).get("content", {})


def body_schema(spec: dict, operation: dict) -> dict:
    return resolved(spec, sent_content(spec, operation).get("application/json", {}).get("schema", {}))


def inputs_of(spec: dict, item: dict, operation: dict) -> list[Input]:
    found = [Input(p["name"], p["in"], p.get("required", False), resolved(spec, p.get("schema", {})))
             for p in check_spec.parameters(spec, item, operation)]
    body = body_schema(spec, operation)
    required = set(body.get("required", []))
    found += [Input(name, "body", name in required, resolved(spec, schema))
              for name, schema in body.get("properties", {}).items()]
    return found


def method_name(resource: str, operation_id: str) -> str:
    def singular(word: str) -> str:
        return word[:-1] if word.endswith("s") else word

    group = {singular(word) for word in resource.split("_")}
    words = [word.lower() for word in re.split(r"(?<=[a-z0-9])(?=[A-Z])", operation_id)]
    return "_".join([word for word in words if singular(word) not in group] or words)


def why_by_hand(spec: dict, verb: str, path: str, operation: dict, inputs: list[Input]) -> str | None:
    if not re.fullmatch(r"[a-z][A-Za-z0-9]*", operation["operationId"]):
        return "its id is not a plain name"
    if not re.fullmatch(r"[\w/{}.-]+", path, re.ASCII):
        return "its path has unusual characters"
    if sorted(re.findall(r"{([^}]*)}", path)) != sorted(i.name for i in inputs if i.place == "path"):
        return "its path and its path inputs differ"
    content = sent_content(spec, operation)
    if {"allOf", "anyOf", "oneOf"} & set(body_schema(spec, operation)):
        return "its body has more than one shape"
    if content and "application/json" not in content:
        return f"it sends {', '.join(content)}"
    if content and not any(i.place == "body" for i in inputs):
        return "its body has no named fields"
    if content and verb in ("get", "delete"):
        return f"a {verb} here cannot send a body"
    if len({i.argument for i in inputs}) < len(inputs):
        return "two inputs share a name"
    for one in inputs:
        if one.place not in ("path", "query", "body") and (one.place, one.name) != ("header", RETRY_KEY):
            return f"it reads the {one.name} {one.place}"
        if one.place == "path" and one.python_type not in ("int", "str"):
            return f"{one.name} is not a plain id"
        if not one.argument.isidentifier() or keyword.iskeyword(one.argument) or one.argument in USED_IN_A_METHOD:
            return f"{one.name} cannot be an argument name"
        if one.place == "body" and not one.required and takes_null(one.schema):
            return f"{one.name} may be null, and None already means not sent"
    return None


def takes_null(schema: dict) -> bool:
    kinds = schema.get("type")
    choices = schema.get("anyOf", []) + schema.get("oneOf", [])
    return "null" in (kinds if isinstance(kinds, list) else [kinds]) or any(takes_null(c) for c in choices)


def collected(name: str, inputs: list[Input]) -> list[str]:
    required = ", ".join(f"'{i.name}': {i.argument}" for i in inputs if i.required)
    optional = ", ".join(f"'{i.name}': {i.argument}" for i in inputs if not i.required)
    given = f"{{k: v for k, v in {{{optional}}}.items() if v is not None}}"
    if not optional:
        return [f"{name} = {{{required}}}"] if required else []
    return [f"{name} = {{{required}}}", f"{name}.update({given})"] if required else [f"{name} = {given}"]


def method_source(name: str, verb: str, path: str, inputs: list[Input]) -> str:
    required = [f"{i.argument}: {i.python_type}" for i in inputs if i.required]
    optional = [f"{i.argument}: Optional[{i.python_type}] = None" for i in inputs if not i.required]
    arguments = ", ".join(["self", *required, *(["*", *optional] if optional else [])])
    placed = {place: [i for i in inputs if i.place == place] for place in ("path", "body", "query", "header")}
    url = path.strip("/")
    for one in placed["path"]:
        url = url.replace(f"{{{one.name}}}", f"{{{one.argument}}}")
    lines = [f"{one.argument} = quote({one.argument}, safe='')"
             for one in placed["path"] if one.python_type == "str"]
    lines += [*collected("data", placed["body"]), *collected("params", placed["query"])]
    sent = [f'{"f" if placed["path"] else ""}"{url}"']
    sent += [f"{given}={given}" for given, place in (("data", "body"), ("params", "query")) if placed[place]]
    if placed["header"]:
        lines.append(f"headers = {{'{RETRY_KEY}': idempotency_key}} if idempotency_key else None")
        sent.append("headers=headers")
    lines.append(f"return self.client.{verb}({', '.join(sent)})")
    return f"    def {name}({arguments}) -> Dict[str, Any]:\n" + "".join(f"        {line}\n" for line in lines)


def with_imports(source: str, method: str) -> str:
    needed = {name for name in ("Any", "Dict", "List", "Optional") if re.search(rf"\b{name}\b", method)}
    line = TYPING_IMPORT.search(source)
    if line:
        names = sorted(needed | {name.strip() for name in line.group(1).split(",")})
        source = source.replace(line.group(0), f"from typing import {', '.join(names)}", 1)
    else:
        source = f"from typing import {', '.join(sorted(needed))}\n{source}"
    if "quote(" in method and "import quote" not in source:
        source = TYPING_IMPORT.sub(lambda found: f"{found.group(0)}\nfrom urllib.parse import quote", source, count=1)
    return source


def resource_of_each_section(spec: dict, methods: dict) -> dict[str, str]:
    return {section_of(operation): methods[route][0].split(".")[0]
            for route, _, _, _, operation in operations(spec) if route in methods}


def section_of(operation: dict) -> str:
    return next(iter(operation.get("tags", [])), "")


def operations(spec: dict):
    for path, item in spec["paths"].items():
        for verb, operation in item.items():
            if verb in VERBS and "operationId" in operation:
                yield check_spec.normalise(verb, path), verb, path, item, operation


def usual_method(spec: dict, name: str, verb: str, path: str, item: dict, operation: dict) -> tuple[str, str | None]:
    try:
        inputs = inputs_of(spec, item, operation)
        reason = why_by_hand(spec, verb, path, operation, inputs)
        method = "" if reason else method_source(name, verb, path, inputs)
        compile(f"class Resource:\n{method or '    pass'}", name, "exec")
    except (AttributeError, KeyError, SyntaxError, TypeError) as error:
        return "", f"it could not be read ({error})"
    return method, reason


def add_missing(spec: dict) -> Result:
    result = Result()
    methods = check_spec.sdk_methods()
    sections = resource_of_each_section(spec, methods)
    client = Client("x" * 12)
    taken: set[str] = set()
    for route, verb, path, item, operation in operations(spec):
        operation_id = operation["operationId"]
        if route in methods or operation_id in check_spec.DELIBERATE:
            continue
        section = section_of(operation)
        if section not in sections:
            result.by_hand.append(f'{operation_id}: no class holds the "{section}" section yet')
            continue
        resource = getattr(client, sections[section])
        method_called = method_name(sections[section], operation_id)
        name = f"{sections[section]}.{method_called}"
        method, reason = usual_method(spec, method_called, verb, path, item, operation)
        if not reason and (hasattr(resource, method_called) or name in taken):
            reason = f"{name} already exists"
        if reason:
            result.by_hand.append(f"{operation_id}: write it by hand, {reason}")
            continue
        file = Path(inspect.getfile(type(resource)))
        file.write_text(with_imports(file.read_text().rstrip() + "\n\n" + method, method))
        taken.add(name)
        result.added.append(name)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", default=check_spec.SPEC_URL)
    result = add_missing(check_spec.load_spec(parser.parse_args().spec))
    for name in result.added:
        print(f"added {name}")
    for line in result.by_hand:
        print(line, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
