from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import yaml
from jinja2 import Environment, StrictUndefined
from jinja2 import TemplateError as JinjaTemplateError
from jinja2.utils import select_autoescape

from .core import MissingValue
from .model import (
    ScalarKind,
    SemanticArray,
    SemanticObject,
    SemanticScalar,
    SemanticSnapshot,
    to_semantic_value,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .model import FieldPath, SemanticValue

type TemplateVariables = Mapping[str, object]

_DEFAULTS_DIRECTORY = Path("roles/devbox/defaults/main")
_PROFILES_DIRECTORY = Path("profiles")
_LOCAL_VARIABLES_DIRECTORY = Path("roles/devbox/local/vars")

# A probe string wraps the real one rather than replacing it, so it is longer and
# therefore always differs, whatever the real value happens to be. Wrapping on both
# sides also keeps `{{ x[0] }}` and `{{ x[-1] }}` distinguishable. The marker stays
# printable because JSON rejects unescaped control characters inside a string.
_PROBE_PREFIX = "<ai-config-probe>"
_PROBE_SUFFIX = "</ai-config-probe>"


class TemplateError(ValueError):
    pass


# The home directory the engine is reconciled into, exposed to templates so an
# expression can name a deployed artefact (`file_sha256(ai_config_home ~ ...)`).
# It is an ordinary variable, so probing varies it and every leaf it reaches is
# marked templated — which is what keeps a digest of a live file from being
# captured back into the repository source as a literal.
HOME_VARIABLE = "ai_config_home"
_NO_HOME = "<no-home>"

# Jinja is confined to value positions so the unrendered source stays parseable,
# which leaves a profile no block syntax to leave a field out. A member whose key or
# value renders to this marker, and an array item that does, is dropped instead.
OMIT_MARKER = "@omit@"
# An array item that is an object is dropped whole when one of its members renders to
# this marker (the member is conventionally named `_when`). A profile therefore removes
# a hook entry or any other structured item with `"_when": "{{ '@omit-item@' if ... else
# '@omit@' }}"`: the other branch drops only the member, leaving the item intact.
OMIT_ITEM_MARKER = "@omit-item@"
# Nor can a list variable be written out as array items without block syntax. The
# `splice` filter renders it as one string item holding this marker followed by the
# list as JSON, escaped for the body of a JSON or TOML basic string, and that item is
# replaced by the list's items where it stands: `"{{ extra_domains | splice }}"`.
SPLICE_MARKER = "@splice@"


def load_template_variables(
    repo_root: Path, profile: str, *, home: Path | None = None
) -> TemplateVariables:
    """Role defaults, overlaid by the profile selected with --profile, overlaid in
    turn by the optional gitignored ``roles/devbox/local/vars/<profile>.yml`` that
    holds values which must not be published with the repository.

    Values are taken verbatim: a default whose own value is a Jinja expression
    (``devbox_sudo_password``, ``devbox_user.ssh_pass_phrase``) stays inert text
    rather than being evaluated, so no keychain lookup can reach a rendered
    document through this context.
    """
    defaults = repo_root / _DEFAULTS_DIRECTORY
    variables: dict[str, object] = {HOME_VARIABLE: str(home) if home is not None else _NO_HOME}
    if defaults.is_dir():
        for path in sorted(defaults.glob("*.yml")):
            variables.update(_load_variable_file(path))
    overlay = repo_root / _PROFILES_DIRECTORY / f"{profile}.yml"
    if overlay.is_file():
        variables.update(_load_variable_file(overlay))
    elif defaults.is_dir():
        # A tree carrying role defaults must also carry the selected profile: without
        # the overlay every per-profile value would silently render its placeholder
        # default. A tree with neither is an isolated fixture holding literals only.
        message = f"no variables for profile: {overlay}"
        raise TemplateError(message)
    local = repo_root / _LOCAL_VARIABLES_DIRECTORY / f"{profile}.yml"
    if local.is_file():
        variables.update(_load_variable_file(local))
    return variables


def probe_variables(variables: TemplateVariables) -> TemplateVariables:
    """A type-preserving alternative context in which every variable differs.

    Rendering the same source against both contexts reveals which leaf paths an
    expression produced: those are exactly the paths whose value differs.
    """
    return {name: _probe_value(value) for name, value in variables.items()}


def render_source(source: bytes, variables: TemplateVariables) -> bytes:
    try:
        text = source.decode()
    except UnicodeDecodeError as error:
        message = "repository source must be UTF-8"
        raise TemplateError(message) from error
    environment = Environment(
        undefined=StrictUndefined,
        # Escaping is disabled for every source: the output is JSON or TOML, and
        # HTML entities would corrupt values such as `a && b` or `"quoted"`.
        autoescape=select_autoescape(enabled_extensions=(), default_for_string=False),
        keep_trailing_newline=True,
    )
    cast("dict[str, Any]", environment.globals)["file_sha256"] = file_sha256
    environment.filters["splice"] = splice
    try:
        return environment.from_string(text).render(variables).encode()
    except JinjaTemplateError as error:
        message = f"cannot render repository source: {error}"
        raise TemplateError(message) from error


def file_sha256(path: str) -> str:
    """Digest of a file on the reconciling machine, for templates.

    A missing file yields a token derived from the path rather than a constant,
    so two renders that only differ in the path (the real home and its probe)
    still disagree and the leaf is still detected as templated.
    """
    target = Path(path).expanduser()
    try:
        return hashlib.sha256(target.read_bytes()).hexdigest()
    except OSError:
        return "absent-" + hashlib.sha256(str(target).encode()).hexdigest()[:12]


def splice(items: list[str]) -> str:
    """The string item that stands for ``items`` until `drop_omitted` expands it."""
    return json.dumps(SPLICE_MARKER + json.dumps(items))[1:-1]


def divergent_paths(left: SemanticSnapshot, right: SemanticSnapshot) -> frozenset[FieldPath]:
    """Leaf paths the two documents disagree on, counting absence as a value."""
    left_fields = {field.path: field.value for field in left.semantic_fields()}
    right_fields = {field.path: field.value for field in right.semantic_fields()}
    return frozenset(
        path
        for path in left_fields.keys() | right_fields.keys()
        if left_fields.get(path, MissingValue.MISSING)
        != right_fields.get(path, MissingValue.MISSING)
    )


def drop_omitted(snapshot: SemanticSnapshot) -> SemanticSnapshot:
    return SemanticSnapshot(root=_drop_omitted_members(snapshot.root))


def _drop_omitted_members(value: SemanticObject) -> SemanticObject:
    return SemanticObject(
        fields=tuple(
            (key, _drop_omitted_value(item))
            for key, item in value.fields
            if key != OMIT_MARKER and not _is_omit_marker(item)
        )
    )


def _drop_omitted_value(value: SemanticValue) -> SemanticValue:
    if isinstance(value, SemanticObject):
        return _drop_omitted_members(value)
    if isinstance(value, SemanticArray):
        return SemanticArray(
            items=tuple(
                _drop_omitted_value(item)
                for item in _splice_items(value.items)
                if not _is_omit_marker(item) and not _marks_item_omitted(item)
            )
        )
    return value


def _splice_items(items: tuple[SemanticValue, ...]) -> tuple[SemanticValue, ...]:
    spliced: list[SemanticValue] = []
    for item in items:
        if (
            isinstance(item, SemanticScalar)
            and isinstance(item.value, str)
            and item.value.startswith(SPLICE_MARKER)
        ):
            carried = to_semantic_value(json.loads(item.value.removeprefix(SPLICE_MARKER)))
            if not isinstance(carried, SemanticArray):
                message = f"a spliced item must carry a JSON array: {item.value}"
                raise TemplateError(message)
            spliced.extend(carried.items)
        else:
            spliced.append(item)
    return tuple(spliced)


def _marks_item_omitted(value: SemanticValue) -> bool:
    return isinstance(value, SemanticObject) and any(
        isinstance(member, SemanticScalar)
        and member.kind is ScalarKind.STRING
        and member.value == OMIT_ITEM_MARKER
        for _, member in value.fields
    )


def _is_omit_marker(value: SemanticValue) -> bool:
    return (
        isinstance(value, SemanticScalar)
        and value.kind is ScalarKind.STRING
        and value.value == OMIT_MARKER
    )


def _load_variable_file(path: Path) -> TemplateVariables:
    try:
        loaded: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        message = f"cannot read template variables: {path}"
        raise TemplateError(message) from error
    if loaded is None:
        return {}
    if not isinstance(loaded, dict):
        message = f"template variable files must hold a mapping: {path}"
        raise TemplateError(message)
    mapping = cast("dict[object, object]", loaded)
    if not all(isinstance(name, str) for name in mapping):
        message = f"template variable names must be strings: {path}"
        raise TemplateError(message)
    return cast("TemplateVariables", mapping)


def _probe_value(value: object) -> object:
    if isinstance(value, bool):
        return not value
    if isinstance(value, int):
        return value + 1
    if isinstance(value, float):
        return value + 1.0
    if isinstance(value, list):
        items = cast("list[object]", value)
        return [_probe_value(item) for item in items]
    if isinstance(value, dict):
        mapping = cast("dict[object, object]", value)
        return {key: _probe_value(item) for key, item in mapping.items()}
    return f"{_PROBE_PREFIX}{value}{_PROBE_SUFFIX}"
