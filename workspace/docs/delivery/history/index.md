# History

> **Status:** stub — hand-authored. Add an entry to a phase's page as the
> phase runs.

> **These records hold discarded work, assumptions and what was learned.
> They aren't part of the deliverable.** The architecture, requirements
> and decision logs are. Nothing in them relies on a history record, and a
> reader assessing the system can skip this section.

Each phase has a page that records how the project went through it: what
was tried, what was learned, and what changed as a result. The pages keep
the reasoning that the deliverable leaves out, such as a screen layout that
stakeholders rejected, or an assumption that proved wrong, so the same
dead end isn't explored twice.

## Pages

- [Design](design.md)
- [Prototype](prototype.md)
- [Development](development.md)
- [Staging](staging.md)
- [Production](production.md)

## Entry template

Each page lists its entries, newest first, in the form below.

```markdown
### YYYY-MM-DD: <What was tried>

**Tried:** what was done, and why.
**Learned:** what the attempt showed, including what failed.
**Changed:** what the project did as a result, with links to the ADR,
requirements document, spec or commit that holds the change.
```
