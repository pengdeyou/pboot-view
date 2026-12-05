## 5.0.0

- Import package renamed to ``pboot_web.view``.

pboot-view
==========

Version 4.1.0
-------------

``markupsafe`` is replaced by ``pboot_web.view.markup``, so this package now has no
runtime dependencies at all.

-   ``pboot-web/view/markup.py`` reimplements ``Markup``, ``escape``,
    ``escape_silent``, ``soft_str`` and ``EscapeFormatter`` on top of the
    standard library, matching markupsafe 3.0.4's semantics including the
    little-documented parts: ``replace`` escapes only ``new``,
    ``ljust``/``rjust``/``center`` escape ``fillchar``, ``translate`` escapes the
    mapping values, ``unescape``/``striptags`` return ``str``, ``striptags``
    scans for tags instead of using a regex, ``__mod__`` wraps tuple, mapping
    and single values differently, and ``__repr__`` round-trips through the
    class name. ``tests/test_markup.py`` compares every case against the real
    markupsafe when it is installed.

-   ``repr()`` matters beyond debugging: the optimizer folds constant
    expressions, so ``"<span>"|safe`` becomes a ``Const`` node at compile time
    and is written into the generated module through ``repr()``. Without the
    ``Markup(...)`` in ``__repr__`` the safety information was silently lost and
    the value got escaped at render time.

Version 4.0.0
-------------

The import package moved from ``view`` to ``pboot_web.view``, so this is a major
release: ``from view import Environment`` is now
``from pboot_web.view import Environment``.

-   One namespace for the whole stack (``pboot_web.core``, ``pboot_web.kernel``,
    ``pboot_web.validator``, ``pboot_web.view``). ``core``, ``kernel`` and ``validator``
    are all taken on PyPI already, and any generic top-level name can be
    shadowed by a local variable of the same name.

-   The compiler writes ``from pboot_web.view.runtime import ...`` into the modules
    it generates, and ``PackageLoader()``'s default package name follows the new
    path; bytecode caches keyed on the old module path are simply rebuilt.

-   The wheel ships ``pboot-web/view/**`` only, so ``pboot-web/__init__.py`` stays owned
    by the ``pboot-web`` distribution. Upstream's suite still passes: 909 tests.

Version 3.1.6.2
---------------

-   Import package renamed ``pboot_view`` → ``view``; the distribution name
    stays ``pboot-view``. Internal absolute imports, the ``PackageLoader``
    default package name, the bytecode cache keys and the test suite's package
    references moved with it.

Version 3.1.6.1
---------------

Forked from Jinja2 3.1.6 (BSD-3-Clause, Pallets) so pboot-web owns its template
engine instead of pinning a third-party one.

-   Package renamed to ``view``. Internal absolute imports, the import the
    compiler writes into generated template modules
    (``from view.runtime import ...``), the default bytecode cache prefix
    (``view/bytecode/``) and the default cache file names
    (``__view_%s.cache``, ``_view-cache-<uid>``) follow the rename;
    the on-disk cache of a Jinja2 install is not picked up, which is what you
    want — they are different engines with different generated code.

-   The public API is unchanged. ``Environment``, ``Template``, every loader,
    filter, test, extension, the sandbox, the native types and the async
    variants keep their names and behaviour; pboot-web's ``Jinja2Templates``
    equivalent works against this package without a single call site changing
    anything but the import.

-   Upstream's test suite is included, renamed, and is the correctness contract
    for the fork: everything that passes against Jinja2 3.1.6 passes here.

-   ``__version__`` is ``3.1.6.1`` — ``3.1.6`` plus the fork's own patch level.

Not done yet, listed so it does not get lost:

-   ``markupsafe`` is still a dependency, exactly as upstream. Removing it (a
    pure-Python ``Markup``/``escape`` with the C path optional) is the next step
    towards pboot-web having no third-party dependencies at all.

-   Upstream's ``docs/`` tree was not carried over; it documents Jinja2's
    syntax, which is this package's syntax, but the paths inside it point at
    ``jinja2``. The API reference that matters for pboot-web lives in pboot-web's own
    docs.