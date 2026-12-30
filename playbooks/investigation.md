# Investigation

Diagnose behavior, query data, explain a failure or produce a candidate
report. Investigation is read-only.

1. Gather concrete identifiers (team, order, return, MR, Work) and compare the
   expected behavior with the observed records. Use current source, existing
   read-only tools and bounded queries. In Redo, the `investigate` skill has
   the method, and `incident` and `rmr-incident` cover Datadog alerts.
2. Answer with existing read-only tools when they can. An investigation needs
   no architecture approval, walkthrough, coding VM or test suite. When a
   diagnostic needs application code or tests, run them in Cloud at the depth
   in [validation and data](references/validation-and-data.md). Make an
   artifact only when it explains or preserves evidence.
3. Report the source, the affected records, the likely cause and the next
   action. Keep facts, inferences and missing evidence apart.

A stated expectation or a corrected fact is not an instruction to change
settings or repair data. When repair is also requested, or the cause passes the
rulebook's [found-bug test](../instructions/AGENTS.md#autonomy), route that part
to data maintenance or product development.

Done when the cause is shown with evidence, or narrowed to named hypotheses,
each with the check that would settle it.
