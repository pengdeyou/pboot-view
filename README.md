# pboot-view

The template engine that ships with [pboot-web](https://gitee.com/pboot-org/pboot).

It is a fork of **Jinja2 3.1.6** (BSD-3-Clause, Pallets) with exactly one
structural change: the import package is `pboot_web.view` instead of `jinja2`, so
pboot-web can depend on a template engine it owns rather than on a third-party
package that may change under it. Everything else is upstream behaviour,
byte for byte — `Environment`, `Template`, the loaders, the filters, the
tests-as-documentation, the sandbox, the extensions, the async support.

```python
from pboot_web.view import Environment, FileSystemLoader, select_autoescape

env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),
)
print(env.get_template("index.html").render(title="hello"))
```

## Why a fork instead of a dependency

pboot-web's whole point is to own its stack. `jinja2` is 14k lines that pboot-web calls
through five entry points, and pinning a third-party major version means either
following upstream's schedule or freezing at an old release. Owning the fork
means the template engine moves when pboot-web moves: we can drop the `MarkupSafe`
requirement, pre-import nothing at start-up, and ship a version that matches the
framework, on the framework's release cadence.

## What changed relative to Jinja2 3.1.6

- The import package is `pboot_web.view`. Internal absolute imports, the code the
  compiler emits (`from pboot_web.view.runtime import ...`), and the bytecode cache
  paths (`view/bytecode/`, `__view_%s.cache`) follow.
- `__version__` is `3.1.6.1`, the fork's own version.
- Upstream's own test suite is included and renamed; it is the correctness
  contract for the fork.

Nothing else was rewritten. Divergence from upstream will be recorded in
[CHANGES.md](CHANGES.md).

## Tests

```bash
pytest tests -q          # upstream's suite, ~1000 tests
```

`trio` is needed for the async tests.

## Licence

BSD-3-Clause, same as upstream. See [LICENSE.txt](LICENSE.txt). The fork keeps
Pallets' copyright notice; the rename and any later changes are pboot-org's.