pboot-view
==========

Version 3.1.6.2
---------------

-   Import package renamed ``pboot_view`` → ``view``; the distribution name
    stays ``pboot-view``. Internal absolute imports, the ``PackageLoader``
    default package name, the bytecode cache keys and the test suite's package
    references moved with it.

Version 3.1.6.1
---------------

Forked from Jinja2 3.1.6 (BSD-3-Clause, Pallets) so pboot owns its template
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
    variants keep their names and behaviour; pboot's ``Jinja2Templates``
    equivalent works against this package without a single call site changing
    anything but the import.

-   Upstream's test suite is included, renamed, and is the correctness contract
    for the fork: everything that passes against Jinja2 3.1.6 passes here.

-   ``__version__`` is ``3.1.6.1`` — ``3.1.6`` plus the fork's own patch level.

Not done yet, listed so it does not get lost:

-   ``markupsafe`` is still a dependency, exactly as upstream. Removing it (a
    pure-Python ``Markup``/``escape`` with the C path optional) is the next step
    towards pboot having no third-party dependencies at all.

-   Upstream's ``docs/`` tree was not carried over; it documents Jinja2's
    syntax, which is this package's syntax, but the paths inside it point at
    ``jinja2``. The API reference that matters for pboot lives in pboot's own
    docs.