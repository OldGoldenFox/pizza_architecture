"""FastAPI по умолчанию выдаёт OpenAPI 3.1. Здесь схема приводится к версии 3.0."""


def _fix(node):
    if isinstance(node, dict):
        # anyOf: [{type: X}, {type: null}]  ->  {type: X, nullable: true}
        any_of = node.get("anyOf")
        if isinstance(any_of, list) and any(s == {"type": "null"} for s in any_of):
            rest = [s for s in any_of if s != {"type": "null"}]
            node.pop("anyOf")
            if len(rest) == 1:
                node.update(rest[0])
            else:
                node["anyOf"] = rest
            node["nullable"] = True
        # const -> enum (в 3.0 нет const)
        if "const" in node:
            node["enum"] = [node.pop("const")]
        # examples (список) в схемах 3.0 не поддерживается
        if isinstance(node.get("examples"), list):
            node.pop("examples")
        for value in node.values():
            _fix(value)
    elif isinstance(node, list):
        for value in node:
            _fix(value)
    return node


def to_openapi30(schema: dict) -> dict:
    schema = _fix(schema)
    schema["openapi"] = "3.0.3"
    return schema
