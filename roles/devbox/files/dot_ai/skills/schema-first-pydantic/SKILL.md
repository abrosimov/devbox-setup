---
name: schema-first-pydantic
description: >
  Schema-first data with pydantic: every piece of data that leaves or enters a process (files,
  IPC, HTTP bodies, queue messages, config files) is described by a pydantic model first, and that
  model is the single parse point (model_validate_json, TypeAdapter). Foreign OpenAPI and JSON
  Schema are turned into models with datamodel-code-generator; foreign data without a schema gets
  models we write. Use when adding or changing an API payload, file format, config file, queue
  message or IPC call, when parsing JSON or YAML from outside the process, or when touching
  generated models or their generator configuration. Also use for a one-field change or a quick
  script that reads a file, as this skill fixes where the type comes from and where parsing happens.
alwaysApply: false
problem: "Data crossing a process boundary is read with json.loads and dict lookups or parsed in several places, so the two sides drift apart and type checkers see Any where the data enters."
related: [contract-boundary, code-writing-protocols, project-preferences]
triggers:
  - pydantic
  - model_validate_json
  - TypeAdapter
  - datamodel-code-generator
  - datamodel-codegen
  - OpenAPI
  - JSON Schema
  - file format
  - queue message
  - schema first
---

# Schema-First Data with Pydantic

Data that crosses a process boundary is described by a schema first, and the code that reads and
writes it comes from that schema. Here the schema is a pydantic model. A dict shaped by hand is a
second, unwritten copy of the schema; it drifts, and nothing fails when it does.

## What needs a schema

| Data | Schema | Code |
|------|--------|------|
| Our own data that leaves or enters the process: files we write or read, IPC, HTTP bodies, queue messages, config files | Pydantic models we own | The models themselves |
| Foreign data that ships a schema | Its schema, as published | OpenAPI or JSON Schema: `datamodel-code-generator` (Python), `oapi-codegen` (Go), `openapi-typescript` (TypeScript); proto: `protoc --python_out --pyi_out` from a pinned `protoc` |
| Foreign data without a schema | Pydantic models we write for it | The models themselves |

Data that stays inside one process needs no schema: use the language's ordinary types.

## One parse point

The model is where untyped data becomes typed, and the only place:

```python
order = Order.model_validate_json(raw_bytes)
orders = TypeAdapter(list[Order]).validate_json(raw_bytes)
payload = order.model_dump_json()
```

- Parse raw bytes or text straight into the model (`model_validate_json`, `TypeAdapter.validate_json`),
  not `json.loads` followed by dict access, so validation and typing happen in one step.
- YAML is loaded and passed straight to `model_validate` (or `TypeAdapter.validate_python`) in the
  same function.
- An untyped format alias (`JsonValue`, `YamlValue`, `dict[str, Any]`) appears only at the input of
  the generated or boundary parser, never in a signature further in, because past that point the
  type checker can no longer catch a wrong field.

## Generating models from foreign schemas

`datamodel-code-generator` turns a published OpenAPI or JSON Schema document into pydantic v2 models.
Pin its version in the project's dev dependencies and keep its options in `pyproject.toml`
(`[tool.datamodel-codegen]`), so every run produces the same code:

```bash
datamodel-codegen --input openapi.yaml --input-file-type openapi \
  --output-model-type pydantic_v2.BaseModel --output src/<package>/generated/<api>.py
```

The same rule holds for the other languages: `oapi-codegen` for Go and `openapi-typescript` for
TypeScript, each pinned.

## Generated code

- **Never committed.** The output files are git-ignored; the foreign schema, the generator
  configuration and the pin are committed.
- **Never edited by hand.** A change goes into the schema or the generator configuration, then the
  generator runs again. A model that needs behaviour wraps or subclasses the generated one in a
  hand-written module.
- **Generation runs before lint, type check and tests**, locally, for agents and in CI alike, from
  one entry point (a `make` target or task), so every check sees the same generated code.

## Checklist

- [ ] Every new or changed boundary payload has a pydantic model, or a model generated from the
  foreign schema it ships
- [ ] Each payload is parsed once, by `model_validate_json` or a `TypeAdapter`, and untyped aliases
  stop at that parser
- [ ] Every generator is pinned and configured in the repository
- [ ] No generated file is committed or edited by hand
- [ ] Generation runs before lint, type check and tests in every entry point, CI included
