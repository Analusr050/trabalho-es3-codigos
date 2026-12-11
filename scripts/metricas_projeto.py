"""Calcula métricas de projeto (LCOM, CBO e complexidade ciclomática) do pacote arrow.

Uso:
    python metricas_projeto.py [--src arrow] [--csv metricas_classes.csv] [--metodos metricas_metodos.csv]

Definições (documentadas no relatório METRICAS_PROJETO.md):
- LCOM (Chidamber & Kemerer): P - Q, onde P é o número de pares de métodos que não
  compartilham nenhum atributo e Q o número de pares que compartilham ao menos um.
  Quanto maior, menor a coesão.
- LCOM4 (Hitz & Montazeri): número de componentes conexos do grafo em que métodos
  são ligados quando compartilham atributo ou quando um chama o outro. 1 = coeso.
- CBO (Chidamber & Kemerer): número de unidades distintas (classes de projeto,
  classes importadas ou módulos) referenciadas pela classe, incluindo bases.
  Não contamos tipos embutidos, helpers de tipagem nem funções isoladas.
- CC: complexidade ciclomática de McCabe por método, calculada pelo radon
  (1 + pontos de decisão: if/elif, for, while, except, with, assert, and/or,
  compreensões e expressões condicionais).
"""

from __future__ import annotations

import argparse
import ast
import csv
import importlib
import inspect
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from radon.complexity import cc_visit

BUILTIN_NAMES = {
    "bool",
    "bytes",
    "dict",
    "Exception",
    "float",
    "int",
    "list",
    "LookupError",
    "object",
    "RuntimeError",
    "str",
    "tuple",
    "type",
    "ValueError",
}
IGNORED_MODULES = {"typing", "typing_extensions", "__future__", "builtins"}


@dataclass
class MethodInfo:
    name: str
    lineno: int
    attrs: set[str] = field(default_factory=set)
    calls: set[str] = field(default_factory=set)
    complexity: int = 1


@dataclass
class ClassInfo:
    module: str
    name: str
    lineno: int
    bases: list[str]
    methods: list[MethodInfo] = field(default_factory=list)
    class_attrs: set[str] = field(default_factory=set)
    coupled: set[str] = field(default_factory=set)

    @property
    def lcom1(self) -> int | None:
        if len(self.methods) < 2:
            return None
        p = q = 0
        for i, first in enumerate(self.methods):
            for second in self.methods[i + 1 :]:
                if first.attrs & second.attrs:
                    q += 1
                else:
                    p += 1
        return max(p - q, 0)

    @property
    def lcom2(self) -> float | None:
        """Variante normalizada de Henderson-Sellers (0 = coeso, 1 = sem coesão)."""
        if len(self.methods) < 2:
            return None
        union = set().union(*(m.attrs for m in self.methods)) if self.methods else set()
        if not union:
            return None
        used = sum(len(m.attrs) for m in self.methods)
        return max(0.0, 1.0 - used / (len(self.methods) * len(union)))

    @property
    def lcom4(self) -> int | None:
        if not self.methods:
            return None
        parent = list(range(len(self.methods)))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        for i, first in enumerate(self.methods):
            for j in range(i + 1, len(self.methods)):
                second = self.methods[j]
                if first.attrs & second.attrs:
                    union(i, j)
                elif second.name in first.calls or first.name in second.calls:
                    union(i, j)
        return len({find(i) for i in range(len(self.methods))})

    @property
    def cbo(self) -> int:
        return len(self.coupled)

    @property
    def total_cc(self) -> int:
        return sum(m.complexity for m in self.methods)

    @property
    def max_cc(self) -> int:
        return max((m.complexity for m in self.methods), default=0)

    @property
    def max_cc_method(self) -> str:
        if not self.methods:
            return ""
        return max(self.methods, key=lambda m: m.complexity).name

    @property
    def avg_cc(self) -> float:
        return self.total_cc / len(self.methods) if self.methods else 0.0


def is_overload(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    for decorator in node.decorator_list:
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        if isinstance(target, ast.Name) and target.id == "overload":
            return True
    return all(
        isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
        for stmt in node.body
    )


def import_map(tree: ast.Module) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    mapping[alias.asname] = alias.name
                else:
                    mapping[alias.name.split(".")[0]] = alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                mapping[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return mapping


def root_name(node: ast.AST) -> str | None:
    while isinstance(node, ast.Attribute):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def resolve_kind(qualified: str) -> str | None:
    """Diz se um nome importado aponta para uma classe, um módulo ou outra coisa."""
    parts = qualified.split(".")
    for split in range(len(parts), 0, -1):
        module_name = ".".join(parts[:split])
        try:
            obj = importlib.import_module(module_name)
        except Exception:
            continue
        try:
            for attr in parts[split:]:
                obj = getattr(obj, attr)
        except AttributeError:
            continue
        if inspect.ismodule(obj):
            return "module"
        if inspect.isclass(obj):
            return "class"
        return None
    return None


def analyze_module(path: Path, project_classes: set[str]) -> list[ClassInfo]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = import_map(tree)
    classes: list[ClassInfo] = []

    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        class_attrs: set[str] = set()
        for stmt in node.body:
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        class_attrs.add(target.id)
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                class_attrs.add(stmt.target.id)

        methods: list[MethodInfo] = []
        for stmt in node.body:
            if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if is_overload(stmt):
                continue
            info = MethodInfo(name=stmt.name, lineno=stmt.lineno)
            for child in ast.walk(stmt):
                if isinstance(child, ast.Attribute) and isinstance(child.value, ast.Name):
                    owner = child.value.id
                    if owner in {"self", "cls"}:
                        if child.attr in class_attrs:
                            info.attrs.add(child.attr)
                        if isinstance(child.ctx, ast.Load):
                            info.attrs.add(child.attr)
                elif isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                    if child.id in class_attrs:
                        info.attrs.add(child.id)
                if (
                    isinstance(child, ast.Call)
                    and isinstance(child.func, ast.Attribute)
                    and isinstance(child.func.value, ast.Name)
                    and child.func.value.id in {"self", "cls"}
                ):
                    info.calls.add(child.func.attr)
            methods.append(info)

        # Remove apenas atributos que são métodos da própria classe (self.foo()).
        # Chamadas a atributos callable (self.type(...)) continuam sendo atributos.
        method_names = {method.name for method in methods}
        for info in methods:
            info.attrs -= info.calls & method_names

        info_cls = ClassInfo(
            module=f"{path.parent.name}/{path.name}",
            name=node.name,
            lineno=node.lineno,
            bases=[ast.unparse(base) for base in node.bases],
        )
        info_cls.methods = methods
        info_cls.class_attrs = class_attrs

        coupled: set[str] = set()
        for base in node.bases:
            name = root_name(base)
            if name and name in imports:
                target = imports[name]
                if target.split(".")[0] not in IGNORED_MODULES:
                    coupled.add(target)
            elif name and name in project_classes and name != node.name:
                coupled.add(name)

        for child in ast.walk(node):
            if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                name = child.id
                if name in {"self", "cls"} or name == node.name:
                    continue
                if name in imports:
                    target = imports[name]
                    if target.split(".")[0] in IGNORED_MODULES:
                        continue
                    coupled.add(target)
                elif name in project_classes:
                    coupled.add(name)
                elif name in imports and imports[name].split(".")[0] in IGNORED_MODULES:
                    continue
            elif isinstance(child, ast.Attribute):
                name = root_name(child)
                if not name or name in {"self", "cls"}:
                    continue
                if name in imports:
                    target = imports[name]
                    if target.split(".")[0] not in IGNORED_MODULES:
                        coupled.add(target)
                elif name in project_classes:
                    coupled.add(name)

        filtered: set[str] = set()
        for item in coupled:
            if item.split(".")[-1] in BUILTIN_NAMES:
                continue
            if item in project_classes:
                filtered.add(item)
            elif resolve_kind(item) in {"class", "module"}:
                filtered.add(item)
        info_cls.coupled = filtered
        classes.append(info_cls)
    return classes


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default="arrow")
    parser.add_argument("--csv", default="metricas_classes.csv")
    parser.add_argument("--metodos", default="metricas_metodos.csv")
    args = parser.parse_args()

    src = Path(args.src).resolve()
    sys.path.insert(0, str(src.parent))
    files = sorted(src.glob("*.py"))
    project_classes: set[str] = set()
    for path in files:
        project_classes.update(
            node.name for node in ast.parse(path.read_text()).body if isinstance(node, ast.ClassDef)
        )

    all_classes: list[ClassInfo] = []
    for path in files:
        all_classes.extend(analyze_module(path, project_classes))

    # Complexidade ciclomática (radon), associada por (classe, linha do def).
    for path in files:
        complexity: dict[tuple[str, int], int] = {}
        blocks = cc_visit(path.read_text(encoding="utf-8"))
        for block in blocks:
            for method in getattr(block, "methods", []):
                complexity[(block.name, method.lineno)] = method.complexity
        for cls in (c for c in all_classes if Path(c.module).name == path.name):
            for method in cls.methods:
                method.complexity = complexity.get((cls.name, method.lineno), 1)

    with open(args.csv, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "modulo",
                "classe",
                "linha",
                "bases",
                "metodos",
                "LCOM1",
                "LCOM2",
                "LCOM4",
                "CBO",
                "CC_total",
                "CC_media",
                "CC_max",
                "metodo_mais_complexo",
                "acoplamentos",
            ]
        )
        for cls in all_classes:
            writer.writerow(
                [
                    cls.module,
                    cls.name,
                    cls.lineno,
                    ";".join(cls.bases),
                    len(cls.methods),
                    "" if cls.lcom1 is None else cls.lcom1,
                    "" if cls.lcom2 is None else f"{cls.lcom2:.4f}",
                    "" if cls.lcom4 is None else cls.lcom4,
                    cls.cbo,
                    cls.total_cc,
                    f"{cls.avg_cc:.2f}",
                    cls.max_cc,
                    cls.max_cc_method,
                    ";".join(sorted(cls.coupled)),
                ]
            )

    with open(args.metodos, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["classe", "metodo", "linha", "CC"])
        for cls in all_classes:
            for method in cls.methods:
                writer.writerow([cls.name, method.name, method.lineno, method.complexity])

    summary = [
        {
            "classe": cls.name,
            "modulo": cls.module,
            "metodos": len(cls.methods),
            "LCOM1": cls.lcom1,
            "LCOM2": None if cls.lcom2 is None else round(cls.lcom2, 4),
            "LCOM4": cls.lcom4,
            "CBO": cls.cbo,
            "CC_media": round(cls.avg_cc, 2),
            "CC_max": cls.max_cc,
            "metodo_mais_complexo": cls.max_cc_method,
        }
        for cls in all_classes
    ]
    Path("metricas_resumo.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"{len(all_classes)} classes, {sum(len(c.methods) for c in all_classes)} métodos")
    for row in summary:
        print(
            f"{row['classe']:30} m={row['metodos']:2} LCOM1={str(row['LCOM1']):>5} "
            f"LCOM4={str(row['LCOM4']):>3} CBO={row['CBO']:2} CCmax={row['CC_max']:2} "
            f"({row['metodo_mais_complexo']})"
        )


if __name__ == "__main__":
    main()
