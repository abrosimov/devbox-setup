---
name: schema-first-protobuf
description: >
  Schema-first data with Protocol Buffers: every piece of data that leaves or enters a process
  (files, IPC, HTTP bodies, queue messages) is defined in a .proto file first, checked with buf
  lint and buf breaking, and turned into Go and typed Python code by buf generate with pinned
  plugins. Foreign data is generated from the schema it ships (OpenAPI, JSON Schema, proto) or
  given one we write. Use when adding or changing a message, file format, config file, API payload,
  queue message or IPC call, when parsing JSON or YAML from outside the process, or when touching
  buf.yaml, buf.gen.yaml or generated code. Also use for a one-field change or a quick script that
  reads a file, as this skill fixes where the type comes from and where parsing happens.
alwaysApply: false
problem: "Data crossing a process boundary is shaped by hand-written dicts, structs and ad-hoc parsing, so the two sides drift apart and type checkers see Any where the data enters."
related: [contract-boundary, code-writing-protocols, project-preferences]
triggers:
  - protobuf
  - .proto
  - buf generate
  - buf lint
  - buf breaking
  - protojson
  - json_format
  - file format
  - queue message
  - schema first
---

# Schema-First Data with Protocol Buffers

Data that crosses a process boundary is described by a schema first, and the code that reads and
writes it comes from that schema. A hand-written type is a second copy of the schema; it drifts,
and nothing fails when it does.

## What needs a schema

| Data | Schema | Code |
|------|--------|------|
| Our own data that leaves or enters the process: files we write or read, IPC, HTTP bodies, queue messages, config files | A `.proto` file we own | `buf generate` |
| Foreign data that ships a schema | Its schema, as published | OpenAPI or JSON Schema: `datamodel-code-generator` (Python), `oapi-codegen` (Go), `openapi-typescript` (TypeScript); proto: `buf generate` |
| Foreign data without a schema | A `.proto` file we write for it | `buf generate` |

Data that stays inside one process needs no schema: use the language's ordinary types.

## Toolchain

- **`buf lint`** checks every `.proto` change against the module's `buf.yaml` rules.
- **`buf breaking --against '.git#branch=<base>'`** rejects a change that breaks existing readers or
  writers (a renumbered field, a changed type, a removed field without `reserved`). A deliberate
  break is a new message or package version, not a suppressed rule.
- **`buf generate`** produces all code from `buf.gen.yaml`, with every plugin pinned, because an
  unpinned plugin changes the generated code without any change in the repository:

```yaml
version: v2
clean: true
plugins:
  - remote: buf.build/protocolbuffers/go:<pinned version>
    out: gen/go
    opt: paths=source_relative
  - remote: buf.build/protocolbuffers/python:<pinned version>
    out: gen/python
  - remote: buf.build/protocolbuffers/pyi:<pinned version>
    out: gen/python
```

- **Python** gets `--python_out` plus `--pyi_out` (the `python` and `pyi` plugins above, or
  `protoc_builtin: python` / `protoc_builtin: pyi` with a pinned `protoc_path`). Without the `.pyi`
  stubs, type checkers see every message as untyped.
- **Go** gets `protoc-gen-go` (the `go` plugin above). A local plugin is pinned in the project's tool
  manifest (`go.mod` `tool` directive) rather than taken from `$PATH`.

## JSON and YAML on the wire

JSON on the wire still has the `.proto` as its schema. Parse and print it only through the protobuf
JSON mapping: `google.protobuf.json_format.Parse` / `MessageToJson` in Python,
`google.golang.org/protobuf/encoding/protojson` in Go. YAML is converted to that JSON form and parsed
the same way. The message is then the only type the rest of the code sees.

An untyped format alias (`JsonValue`, `YamlValue`, `map[string]any`) appears only at the input of the
generated or boundary parser, never in a signature further in, because past that point the type
checker can no longer catch a wrong field.

## Generated code

- **Never committed.** The output directories are git-ignored; the `.proto` files, `buf.yaml`,
  `buf.gen.yaml` and the plugin pins are committed.
- **Never edited by hand.** A change goes into the `.proto` or the generator configuration, then
  `buf generate` runs again.
- **Generation runs before lint, type check and tests**, locally, for agents and in CI alike, from
  one entry point (a `make` target or task), so every check sees the same generated code.

## Checklist

- [ ] Every new or changed boundary payload is a message in a `.proto` file, or comes from the
  foreign schema it ships
- [ ] `buf lint` and `buf breaking` pass
- [ ] Every plugin in `buf.gen.yaml` is pinned; Python output includes `.pyi` stubs
- [ ] No generated file is committed or edited by hand
- [ ] JSON and YAML are parsed only through `json_format` / `protojson`, and untyped aliases stop
  at that parser
- [ ] Generation runs before lint, type check and tests in every entry point, CI included
