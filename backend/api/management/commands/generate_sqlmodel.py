"""
Generate SQLModel table classes that mirror the schema Django creates.

Django stays the single source of truth; the output is a standalone Python
module that only depends on ``sqlmodel`` / ``sqlalchemy`` and can be shipped
to services that never import Django.

    # write / refresh the module (all apps)
    python manage.py generate_sqlmodel -o shared/db_models.py

    # just one app, e.g. one module per microservice
    python manage.py generate_sqlmodel billing -o services/billing/db_models.py

    # also diff it against the real, migrated database (needs alembic)
    python manage.py generate_sqlmodel -o shared/db_models.py --verify

    # CI: fail when the committed module is stale
    python manage.py generate_sqlmodel -o shared/db_models.py --check

The SQL that Django itself would emit (index names, FK constraint names,
CHECK clauses, db_default / GeneratedField expressions, ...) is taken from
Django's schema editor for the configured database (``--database``), so
generate against the same backend you run in production. No live database
connection is needed.
"""

from dataclasses import dataclass, field as dc_field
from pathlib import Path
from typing import Any
import decimal
import difflib
import enum
import keyword
import re
import uuid

import django
from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections, models
from django.db.models.sql.query import Query
from django.db.backends.utils import split_identifier
from django.utils import timezone

try:
    from django.db.models.deletion import DatabaseOnDelete
except ImportError:
    DatabaseOnDelete = None


LINE_LENGTH = 88

# Attribute names that collide with SQLModel / SQLAlchemy / pydantic internals.
RESERVED_ATTRS = {"metadata", "registry", "query", "model_config", "model_fields"}

AUTO_FIELDS = {"AutoField", "BigAutoField", "SmallAutoField"}

# internal type -> (python annotation, sqlalchemy type expression)
SIMPLE_TYPES = {
    "AutoField": ("int", "sa.Integer()"),
    "BigAutoField": ("int", "sa.BigInteger()"),
    "SmallAutoField": ("int", "sa.SmallInteger()"),
    "IntegerField": ("int", "sa.Integer()"),
    "PositiveIntegerField": ("int", "sa.Integer()"),
    "BigIntegerField": ("int", "sa.BigInteger()"),
    "PositiveBigIntegerField": ("int", "sa.BigInteger()"),
    "SmallIntegerField": ("int", "sa.SmallInteger()"),
    "PositiveSmallIntegerField": ("int", "sa.SmallInteger()"),
    "BooleanField": ("bool", "sa.Boolean()"),
    "DateField": ("_dt.date", "sa.Date()"),
    "DateTimeField": ("_dt.datetime", "sa.DateTime(timezone=True)"),
    "TimeField": ("_dt.time", "sa.Time()"),
    "DurationField": ("_dt.timedelta", "sa.Interval()"),
    "FloatField": ("float", "sa.Double()"),
    "UUIDField": ("_uuid.UUID", "sa.Uuid()"),
    "BinaryField": ("bytes", "sa.LargeBinary()"),
    "JSONField": ("Any", 'sa.JSON().with_variant(postgresql.JSONB(), "postgresql")'),
    "GenericIPAddressField": (
        "str",
        'sa.String(39).with_variant(postgresql.INET(), "postgresql")',
    ),
    "HStoreField": ("dict[str, str | None]", "postgresql.HSTORE()"),
    "IntegerRangeField": ("Any", "postgresql.INT4RANGE()"),
    "BigIntegerRangeField": ("Any", "postgresql.INT8RANGE()"),
    "DecimalRangeField": ("Any", "postgresql.NUMRANGE()"),
    "DateRangeField": ("Any", "postgresql.DATERANGE()"),
    "DateTimeRangeField": ("Any", "postgresql.TSTZRANGE()"),
}
STRING_TYPES = {
    "CharField", "SlugField", "EmailField", "URLField", "FileField",
    "ImageField", "FilePathField", "CommaSeparatedIntegerField",
}  # fmt: skip

MODULE_ALIASES = {"_dt": "datetime", "_decimal": "decimal", "_uuid": "uuid"}
TYPING_CLASSES = {"Any", "Optional"}

ON_DELETE_SQL = {"CASCADE", "SET NULL", "SET DEFAULT", "RESTRICT", "NO ACTION"}


# --------------------------------------------------------------------------- #
# Tiny code-rendering helpers
# --------------------------------------------------------------------------- #
class Call:
    """A function call that renders on one line, or one argument per line."""

    def __init__(self, func, *args, **kwargs):
        self.func = func
        self.args = [a for a in args if a is not None]
        self.kwargs = {k: v for k, v in kwargs.items() if v is not None}

    def _items(self):
        return [("", a) for a in self.args] + [(f"{k}=", v) for k, v in self.kwargs.items()]

    def render(self, indent=0, lead=None):
        """``indent``: continuation indentation; ``lead``: column the call starts at."""
        lead = indent if lead is None else lead
        flat = ", ".join(p + _render(v, 0, 10 ** 6) for p, v in self._items())
        one_line = f"{self.func}({flat})"
        if lead + len(one_line) + 1 <= LINE_LENGTH and "\n" not in one_line:
            return one_line
        inner = indent + 4
        body = "".join(
            f"{' ' * inner}{p}{_render(v, inner, inner + len(p))},\n" for p, v in self._items()
        )
        return f"{self.func}(\n{body}{' ' * indent})"


class Raw(str):
    """Soure code that is emitted verbatim (not repr'd)."""


def _camel(name: str) -> str:
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[_\W]+", name) if p)


def _py(value: Any) -> str:
    if isinstance(value, str):
        if '"' in value and "'" not in value:
            return repr(value)  # single-quoted, like black/ruff would
        return '"' + repr(value)[1:-1].replace('"', '\\"').replace("\\'", "'") + '"'
    if isinstance(value, dict):
        return "{" + ", ".join(f"{_py(k)}: {_py(v)}" for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(_py(v) for v in value) + "]"
    return repr(value)


def _py_literal(value: Any) -> str | None:
    if isinstance(value, enum.Enum):
        value = value.value
    if value is None or isinstance(value, (bool, int, float, str, bytes)):
        return Raw(_py(value))
    if isinstance(value, decimal.Decimal):
        return Raw(f'_decimal.Decimal("{value}")')
    return None


def _render(value, indent=0, lead=None):
    if isinstance(value, Call):
        return value.render(indent, lead)
    if isinstance(value, dict) and lead is not None:
        flat = _py(value)
        if lead + len(flat) + 1 > LINE_LENGTH:
            inner = " " * (indent + 4)
            body = "".join(f"{inner}{_py(k)}: {_py(v)},\n" for k, v in value.items())
            return "{\n" + body + " " * indent + "}"
        return flat
    if isinstance(value, Raw):
        return str(value)
    return _py(value)


def _sql_literal(value) -> str:
    """Inline a query parameter into SQL without needing a DB connection."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float, decimal.Decimal)):
        return str(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    raise ValueError(f"Unsupported value type: {type(value)}")


# --------------------------------------------------------------------------- #
# Generator
# --------------------------------------------------------------------------- #
@dataclass
class ModelInfo:
    model: type
    class_name: str
    attr_names: dict = dc_field(default_factory=dict)  # django field name -> attr


class Generator:
    def __init__(self, connection, models_, relationships=True):
        self.connection = connection
        self.vendor = connection.vendor
        self.schema_editor = connection.schema_editor()
        self.relationships = relationships
        self.uses = set()  # module aliases, "postgresql", "_now", "relationship"
        self.warnings = []
        self.infos = {}
        self.command = "python manage.py generate_sqlmodel"
        self._name_classes(models_)

    # ---- naming ----------------------------------------------------------- #
    def _name_classes(self, models_):
        counts = {}
        for m in models_:
            counts[_camel(m._meta.object_name)] = counts.get(_camel(m._meta.object_name), 0) + 1
        taken = set()
        for m in models_:
            name = _camel(m._meta.object_name)
            if counts[name] > 1:
                name = _camel(m._meta.app_name) + name
            while name in taken:
                name += "_"
            taken.add(name)
            info = ModelInfo(m, name)
            for f in self._columns(m):
                info.attr_names[f.name] = self._attr_name(f.attname)
            self.infos[m] = info

    @staticmethod
    def _attr_name(name):
        if keyword.iskeyword(name) or name in RESERVED_ATTRS or name.startswith("model_"):
            return name + "_"
        if name.startswith("_"):
            return "f" + name
        return name

    @staticmethod
    def _columns(model):
        return [f for f in model._meta.local_concrete_fields if f.column]

    def warn(self, model, msg):
        self.warnings.append(f"{model._meta.label}: {msg}")

    # ---- types ------------------------------------------------------------ #
    def _sa_type(self, field):
        """Return (python annotation, sqlalchemy type source) for a field."""
        if isinstance(field, models.GeneratedField):
            return self._sa_type(field.output_field)
        if field.is_relation:  # FK / O2O: column typed like the target
            return self._sa_type(field.target_field)

        itype = field.get_internal_type()
        collation = getattr(field, "db_collation", None)
        coll = f", collation={_py(collation)}" if collation else ""

        if itype in STRING_TYPES:
            length = field.max_length
            if length is None and not coll:
                return "str", "sa.String()"
            args = (str(length) if length is not None else "") + coll
            return "str", f"sa.String({args.lstrip(', ')})"
        if itype == "TextField":
            return "str", f"sa.Text({coll.lstrip(', ')})"
        if itype == "DecimalField":
            return "_decimal.Decimal", f"sa.Numeric({field.max_digits}, {field.decimal_places})"
        if itype == "ArrayField":
            inner_py, inner_sa = self._sa_type(field.base_field)
            self.uses.add("postgresql")
            return f"list[{inner_py}]", f"postgresql.ARRAY({inner_sa})"
        if itype in SIMPLE_TYPES:
            py, sa_t = SIMPLE_TYPES[itype]
            if "postgreql." in sa_t:
                self.uses.add("postgresql")
            return py, sa_t

        db_type = field.db_type(self.connection)
        self.warn(field.model, f"{field.name}: unmapped type {itype} ({db_type}): using Text")
        return "Any", "sa.Text()"

    def _note_py_type(self, py):
        for alias in re.findall(r"\b(_dt|_decimal|_uuid)\.", py):
            self.uses.add(alias)

    # ---- defaults --------------------------------------------------------- #
    def _python_default(self, field):
        """Return ("default"|"default_factory", source) or None."""
        itype = field.get_internal_type()
        if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False):
            if itype == "DateField":
                self.uses.add("_dt")
                return "default_factory", Raw("_dt.date.today")
            self.uses.add("_now")
            return "default_factory", Raw("_now")
        if not field.has_default():
            # Django fills "" / b"" for NOT NULL string & binary columns without a default
            if not field.null and not field.primary_key and not field.is_relation:
                empty = field.get_default()
                if empty in ("", b""):
                    return "default", Raw(_py(empty))
            return None
        default = field.has_default()
        if callable(default):
            known = {
                uuid.uuid4: "_uuid.uuid4",
                uuid.uuid1: "_uuid.uuid1",
                timezone.now: "_now",
                dict: "dict",
                list: "list",
            }
            src = known.get(default)
            if src is None:
                self.warn(field.model, f"{field.name}: callable default {default!r} not reproduced")
                return None
            if src.startswith("_uuid."):
                self.uses.add("_uuid")
            if src == "_now":
                self.uses.add("_now")
            return "default_factory", Raw(src)
        literal = _py_literal(default)
        if literal is None:
            self.warn(field.model, f"{field.name}: default {default!r} not reproduced")
            return None
        self._note_py_type(literal)
        return "default", literal

    def _server_default(self, field):
        if not getattr(field, "has_db_default", lambda: False)():
            return None
        try:
            sql, params = self.schema_editor.db_default_sql(field)
            sql = sql % tuple(_sql_literal(p) for p in params)
        except Exception as exc:
            self.warn(field.mode, f"{field.name}: db_default not reproduced ({exc}")
            return None
        return Call("sa.text", sql)

    # ---- SQL compiled by Django ------------------------------------------- #
    def _compile_q(self, model, q):
        query = Query(model=model, alias_cols=False)
        where = query.build_where(q)
        compiler = query.get_compiler(connection=self.connection)
        sql, params = where.as_sql(compiler, self.connection)
        return sql % tuple(_sql_literal(p) for p in params)

    def _index_name(self, model, columns, suffix):
        return self.schema_editor._create_index_name(model._meta.db_table, columns, suffix=suffix)

    # ---- columns ---------------------------------------------------------- #
    def _column(self, model, field, pk_fields, targets):
        py, sa_type = self._sa_type(field)
        is_pk = field in pk_fields
        args = [field.column, Raw(sa_type)]
        kwargs = {}
        comment = None

        if field.is_relation:
            target = field.target_field
            if target.model in targets and field.db_constraint:
                kwargs_fk = {}
                ns, table = split_identifier(target.model._meta.db_table)
                ref = ".".join(p for p in (ns, table, target.column) if p)
                try:
                    kwargs_fk["name"] = str(
                        self.schema_editor._fk_constraint_name(
                            model, field, "_fk_%(to_table)s_%(to_column)s"
                        )
                    ).strip('"`"')
                except Exception:  # noqa: BLE001
                    pass
                on_delete = field.remote_field.on_delete
                if DatabaseOnDelete and isinstance(on_delete, DatabaseOnDelete):
                    if on_delete.operation is ON_DELETE_SQL:
                        kwargs_fk["ondelete"] = on_delete.operation
                if self.connection.ops.deferrable_sql().strip():
                    kwargs_fk["deferrable"] = Raw("True")
                    kwargs_fk["initially"] = "DEFERRED"
                args.append(Call("sa.ForeignKey", ref, **kwargs_fk))
            elif target.model not in targets:
                comment = f"references {target.model._meta.label}, which is not generated"

        if isinstance(field, models.GeneratedField):
            sql, params = field.generated_sql(self.connection)
            sql = sql % tuple(_sql_literal(p) for p in params)
            args.append(Call("sa.Computed", sql, peristed=Raw(str(bool(field.db_persist)))))

        suffix = (field.db_type_suffix(self.connection) or "").upper()
        if "IDENTITY" in suffix:
             args.append(Call("sa.Identity", always=Raw("True") if "ALWAYS" in suffix else None))

        if is_pk:
            kwargs["primary_key"] = Raw("True")
            is_auto = field.get_internal_type() in AUTO_FIELDS
            if is_auto or len(pk_fields) == 1:
                kwargs["autoincrement"] = Raw(str(is_auto))
        else:
            # Django never puts NOT NULL on generated columns
            nullable = field.null or isinstance(field, models.GeneratedField)
            kwargs["nullable"] = Raw(str(bool(nullable)))
            if field.unique:
                kwargs["unique"] = Raw("True")

        kwargs["server_default"] = self._server_default(field)
        if getattr(field, "auto_now", False):
            kwargs["onupdate"] = Raw(
                "_dt.date.today" if field.get_internal_type() == "DateField" else "_now"
            )
        if getattr(field, "db_comment", None):
            kwargs["comment"] = field.db_comment

        # python-side annotations & default
        self._note_py_type(py)
        default = None if isinstance(field, models.GeneratedField) else self._python_default(field)
        optional = (
            field.null
            or isinstance(field, models.GeneratedField)
            or (is_pk and field.get_internal_type() in AUTO_FIELDS)
        )
        field_kwargs = {}
        if default:
            field_kwargs[default[0]] = default[1]
        elif optional:
            field_kwargs["default"] = Raw("None")
        field_kwargs["sa_column"] = Call("sa.Column", *args, **kwargs)
        annotation = f"{py} | None" if optional else py
        return annotation, Call("Field", **field_kwargs), comment

    def _relationship(self, model, field, targets):
        if not (self.relationships and (field.many_to_one or field.one_to_one)):
            return None
        if field.related_model not in targets:
            return None
        info, target_info = self.infos[model], self.infos[field.related_model]
        rel_name = self._attr_name(field.name)
        if rel_name in info.attr_names.values():
            return None
        fk_attr = info.attr_names[field.name]
        remote = target_info.attr_names[field.target_field.name]
        rkw = {
            "primaryjoin": f"{info.class_name}.{fk_attr} == {target_info.class_name}.{remote}",
            "foreign_keys": f"[{info.class_name}.{fk_attr}]",
        }
        if field.related_model is model:  # self-referential many-to-one
            rkw["remote_side"] = f"[{info.class_name}.{remote}]"
        self.uses.update({"Optional", "relationship"})
        return (
            rel_name,
            f'Optional["{target_info.class_name}"]',
            Call("Relationship", sa_relationship_kwargs=rkw)
        )

    # ---- table args ------------------------------------------------------- #
    def _table_args(self, model, fields):
        meta = model._meta
        items, notes = [], []

        for f in fields:
            # Field.db_index -> plain index; on PostgreSQL also the *_like index
            if self.schema_editor._field_should_be_indexed(model, f):
                items.append(Call("sa.Index", self._index_name(model, [f.column], ""), f.column))
            if self.vendor == "postgresql" and (f.db_index or f.unique):
                db_type = f.db_type(self.connection) or ""
                ops = None
                if "[" not in db_type:
                    if db_type.startswith("varchar"):
                        ops = "varchar_pattern_ops"
                    elif db_type.startswith("text"):
                        ops = "text_pattern_ops"
                if ops:
                    items.append(
                        Call(
                            "sa.Index",
                            self._index_name(model, [f.column], "_like"),
                            f.column,
                            postgresql_ops={f.column: ops}
                        )
                    )
            check = f.db_check(self.connection)
            if check:
                items.append(Call("sa.CheckConstraint", check))

        col = lambda name: meta.get_field(name).column  # noqa: E731

        for fields_ in meta.unique_together:
            cols = [col(n) for n in fields_]
            items.append(
                Call("sa.UniqueConstraint", *cols, name=self._index_name(model, cols, "_uniq"))
            )

        for index in meta.indexes:
            exprs = []
            if index.contains_expressions:
                try:
                    sql = str(index.create_sql(model, self.schema_editor).parts["columns"])
                except Exception as exc:  # noqa: BLE001
                    notes.append(f"index {index.name!r} not reproduced ({exc})")
                    continue
                exprs.append(Call("sa.text", sql[1:-1] if sql.startswith("(") else sql))
            for name, order in index.fields_orders:
                c = col(name)
                exprs.append(Call("sa.text", f'"{c} DESC') if order == "DESC" else c)
            kw = {}
            if index.opclasses:
                kw["postgresql_ops"] = dict(
                    zip([col(n) for n, _ in index.fields_orders], index.opclasses, strict=False)
                )
            if index.include:
                kw["postgresql_include"] = [col(n) for n in index.include]
            if index.condition is not None:
                where = Call("sa.text", self._compile_q(model, index.condition))
                kw["postgresql_where"] = where
                kw["sqlite_where"] = where
            if type(index) is not models.Index:
                kw["postgresql_using"] = index.suffix
            items.append(Call("sa.Index", index.name, *exprs, **kw))

        for c in meta.constraints:
            if isinstance(c, models.CheckConstraint):
                items.append(
                    Call("sa.CheckConstraint", self._compile_q(model, c.condition), name=c.name)
                )
            elif isinstance(c, models.UniqueConstraint):
                if c.contains_expressions or c.opclasses or c.include:
                    notes.append(f"constraint {c.name!r} not reproduced")
                    continue
                cols = [col(n) for n in c.fields]
                kw = {}
                if getattr(c, "nulls_distinct", None) is False:
                    kw["postgreql_nulls_not_distinct"] = Raw("True")
                if c.condition is not None:  # Django creates a partial unique INDEX
                    where = Call("sa.text", self._compile_q(model, c.condition))
                    items.append(
                        Call("sa.Index", c.name, *cols, unique=Raw("True"),
                             postgresql_where=where, sqlite_where=where, **kw)
                    )  # fmt: skip
                else:
                    if c.deferrable:
                        kw["deferrable"] = Raw("True")
                        kw["initially"] = c.deferrable.name
                    items.append(Call("sa.UniqueConstraint", *cols, name=c.name, **kw))
            else:
                notes.append(f"constraint {c.name!r} ({type(c).__name__}) not reproduced")

        table_kw = {}
        ns, _ = split_identifier(meta.db_table)
        if ns:
            table_kw["schema"] = ns
        if getattr(meta, "db_table_comment", None):
            table_kw["comment"] = meta.db_table_comment
        for n in notes:
            self.warn(model, n)
        return items, table_kw, notes

    # ---- class ------------------------------------------------------------ #
    def render_model(self, model, targets):
        meta = model._meta
        info = self.infos[model]
        fields = self._columns(model)
        if isinstance(meta.pk, getattr(models, "CompositePrimaryKey", ())):
            pk_fields = set(meta.pk.fields)
        else:
            pk_fields = {meta.pk}

        lines = [f"class {info.class_name}(SQLModel, table=True):"]
        if meta.auto_created:
            doc = f"Auto-created many-to-many table of ``{meta.auto_created._meta.label}``,"
        else:
            doc = f"Django model ``{meta.label}``,"
        if not meta.managed:
            doc += "\n\n   Unmanaged: the table is not created by Django migrations.\n   "
        lines.append(f'    """{doc}"""')
        lines.append("")
        _, table = split_identifier(meta.db_table)
        lines.append(f"    __tablename__ = {_py(table)}")

        items, table_kw, notes = self._table_args(model, fields)
        if items or table_kw:
            lines.append("    __table_args__ = (")
            for item in items:
                lines.append(f"        {item.render(8)},")
            if table_kw:
                lines.append(f"        {_py(table_kw)},")
            lines.append("    )")
        for n in notes:
            lines.append(f"    # NOTE: {n}")
        lines.append("")

        rels = []
        for f in fields:
            annotation, call, comment = self._column(model, f, pk_fields, targets)
            if comment:
                lines.append(f"    # {comment}")
            attr = info.attr_names[f.name]
            head = f"    {attr}: {annotation} = "
            lines.append(head + call.render(4, len(head)))
            rel = self._relationship(model, f, targets)
            if rel:
                rels.append(rel)

        if rels:
            lines.append("")
            for name, annotation, call in rels:
                head = f"    {name}: {annotation} = "
                lines.append(head + call.render(4, len(head)))
        return "\n".join(lines)

    def render(self, models_):
        targets = set(models_)
        body = "\n\n\n".join(self.render_model(m, targets) for m in models_)

        out = [
            '""""SQLModel mirror of Django schema.',
            "",
            "GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel",
            "",
            f"    {self.command}",
            "",
            f"Source: Django {django.get_version()}, database vendor {self.vendor!r}.",
            "Django migrations own the schema; don't call SQLModel.metadata.create_all().",
            "against the shared database.",
            '"""',
            "",
        ]
        if "_now" in self.uses:
            self.uses.add("_dt")
        for alias, module in sorted(MODULE_ALIASES.items(), key=lambda kv: kv[1]):
            if alias in self.uses:
                out.append(f"import {module} as {alias}")
        typing_classes = [cls for cls in TYPING_CLASSES if cls in self.uses]
        if typing_classes:
            out.append(f"from typing import {', '.join(typing_classes)}")
        out.append("")
        out.append("import sqlalchemy as sa")
        if "postgresql" in self.uses:
            out.append("from sqlalchemy.dialects import postgresql")
        names = (
            "Field, Relationship, SQLModel" if "relationship" in self.uses else "Field, SQLModel"
        )
        out.append(f"from sqlmodel import {names}")
        out.append("")
        if "_now" in self.uses:
            out.append("")
            out.append("def _now() -> _dt.datetime:")
            out.append("    return _dt.datetime.now(_dt.timezone.utc)" if settings.USE_TZ
                    else "    return _dt.datetime.now()")  # fmt: skip
            out.append("")
            out.append("")
        out.append("")
        return "\n".join(out) + body + "\n"


# --------------------------------------------------------------------------- #
# Management command
# --------------------------------------------------------------------------- #
class Command(BaseCommand):
    help = "Generate SQLModel classes mirroring the database schema of Django models."
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument(
            "app_labels",
            nargs="*",
            metavar="app_label",
            help="Only generate models of thei app (line `migrate <app_label>`). "
            "Several may be given; default: all apps.",
        )
        parser.add_argument("-o", "--output", help="File to write (default: stdout).")
        parser.add_argument(
            "--check",
            action="store_true",
            help="Don't write; exit non-zero if --output is out of date.",
        )
        parser.add_argument(
            "--skip-unmanaged",
            action="store_true",
            help="Leave out models with Meta.managed = False.",
        )
        parser.add_argument(
            "--no-relationships",
            action="store_true",
            help="Only emit columns, no Relationship() attributes.",
        )
        parser.add_argument(
            "--database",
            default="default",
            help="Database alias whose backend decides the SQL dialect."
        )
        parser.add_argument(
            "--strict",
            action="store_true",
            help="Fail if anything could not be reproduced.",
        )

    def handle(self, *args, **opts):
        if opts["check"] and not opts["output"]:
            raise CommandError("--check needs --output")
        for label in opts["app_labels"]:
            try:
                apps.get_app_config(label)
            except LookupError as exc:
                raise CommandError(f"No installed app with label '{label}'.") from exc

        selected = []
        for m in apps.get_models(include_auto_created=True):
            meta = m._meta
            if meta.proxy or meta.swapped:
                continue
            if opts["app_labels"] and meta.app_label not in opts["app_labels"]:
                continue
            if opts["skip_unmanaged"] and not meta.managed:
                continue
            selected.append(m)
        selected.sort(key=lambda m: (m._meta.app_label, m._meta.db_table))

        if not selected:
            raise CommandError("No models with database tables in the selected app(s).")

        gen = Generator(
            connections[opts["database"]], selected, relationships=not opts["no_relationships"]
        )
        gen.command = " ".join(["python manage.py generate_sqlmodel", *opts["app_labels"]])
        code = gen.render(selected)
        if gen.connection.connection is not None:  # guarantee: offline only
            raise CommandError("Unexpected database connection while generating SQLModel.")

        for w in gen.warnings:
            self.stderr.write(self.style.WARNING(f"Warning: {w}"))
        if opts["strict"] and gen.warnings:
            raise CommandError(f"{len(gen.warnings)} item(s) could not be reproduced")

        if not opts["output"]:
            self.stdout.write(code, ending="")
            return

        path = Path(opts["output"])
        if opts["check"]:
            current = path.read_text() if path.exists() else ""
            if current != code:
                diff = difflib.unified_diff(
                    current.splitlines(True), code.splitlines(True),
                    f"{path} (committed)", f"{path} (generated)",
                )  # fmt: skip
                self.stdout.write("".join(diff))
                raise CommandError(f"{path} is out of date; run generate_sqlmodel")
            self.stdout.write(self.style.SUCCESS(f"{path} is up to date"))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(code)
            self.stdout.write(self.style.SUCCESS(f"Wrote {len(selected)} models to {path}"))
