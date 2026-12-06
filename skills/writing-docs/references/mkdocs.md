# MkDocs checklist

## Page placement and navigation

1. Locate the active MkDocs configuration and use its docs directory and build instructions.
2. If the site has explicit `nav`, update it for new or moved pages meant to be discoverable. Preserve intentional exclusions and redirects. Keep internal-only material outside the published site, including pages omitted from navigation.

Before drafting a new or moved page, identify its destination and whether it needs a navigation change.

## Links and build

1. Use relative links to Markdown source files for pages in the same site, following the project's convention. Check each affected target, anchor, and navigation entry.
2. Use the project's existing build command and validation settings. If the project specifies no command and MkDocs is available, run `mkdocs build --strict` from the configuration directory or pass the configuration with `-f`. Strict mode fails on warnings. For supported link and anchor settings, consult the [MkDocs validation reference](https://www.mkdocs.org/user-guide/configuration/#validation) for the project's version.

Record the build result and any affected links or anchors the configuration leaves to manual review. A passing build confirms rendering and configured checks.
