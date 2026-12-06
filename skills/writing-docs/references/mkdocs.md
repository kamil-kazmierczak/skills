# MkDocs checklist

Use this reference only when the repository builds docs with MkDocs.

## Before editing

1. Read the actual configuration file, docs directory, and the project's
   build instructions or CI job. Do not assume the docs are under
   `docs/` or that MkDocs is installed globally.
2. Check whether a page already answers the same reader question. Choose a
   destination using the project's existing structure, not an automatic
   tutorial/how-to/reference/explanation directory split.
3. If the site has explicit `nav`, update it for new or moved pages meant to be
   discoverable. Keep intentional exclusions and redirects. A page missing from
   navigation is not necessarily private: do not put internal-only information
   in a published site merely because it is unlisted.

## Before handing back

- Prefer links to the Markdown source files for other docs in the same site
  unless the repository deliberately uses another supported convention. Check
  the target file, anchor, and affected navigation links.
- Run the repo's normal validation. If no command is specified and MkDocs
  is available in the project environment, use `mkdocs build --strict` from
  the configuration directory (or specify the actual configuration with
  `-f`). Do not loosen validation to get a green build. In MkDocs 1.6 and later,
  `validation.links.anchors: warn` makes anchor problems warnings that fail a
  strict build; follow the existing project configuration unless asked to
  change it.
- A successful build validates rendering and configured checks, not product
  behavior or the usability of the instructions. Check safe examples separately
  against the documented version. For steps that require production access,
  credentials, or destructive changes, do not run them just to validate the
  docs; report what was not exercised.

## Editorial example

In a guide about retrying an API request, keep the conditions for retrying,
which identifier to reuse, the result the caller should expect, and any limit
on that behavior if the contract specifies one. Omit the names of the Java
classes or persistence mechanism unless they change what this reader must do
or diagnose. A maintainer can follow a link to the rationale if needed.

## Further reading

- [Diátaxis: types of documentation](https://diataxis.fr/start-here/)
- [Google Technical Writing: audience and scope](https://developers.google.com/tech-writing/one/documents)
- [Google style guide: procedures](https://developers.google.com/style/procedures)
- [GitLab: instructions for documentation agents](https://docs.gitlab.com/development/documentation/ai-instruction-files-documentation/)
- [MkDocs: writing pages and navigation](https://www.mkdocs.org/user-guide/writing-your-docs/)
- [MkDocs: configuration and validation](https://www.mkdocs.org/user-guide/configuration/#validation)
