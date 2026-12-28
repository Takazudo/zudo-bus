"""Where the working tree keeps the documents that an order package stores at a fixed path.

Released packages and ORDER-NOTES.md name the package paths, so those never change.
"""
PACKAGE_DOCS = 'doc/src/content/docs/overview/'
LIVE_DOCS = 'doc/src/content/docs/verification/'
MOVED = {PACKAGE_DOCS + name: LIVE_DOCS + name
         for name in ['integration.md', 'power-budget.md', 'bench-acceptance.md', 'case-fit.md']}


def live_path(package_path):
    """The working-tree path of a file in the package's source/ folder."""
    return MOVED.get(str(package_path), str(package_path))
