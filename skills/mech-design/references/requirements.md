# Phase 0: Requirements and owner rules

**Entry:** a request from the owner (in the ledger with his words) or a change that touches a requirement.

## Work
1. Write every requirement as a number or "don't care", with its source: owner rule (dated quote), calculation, standard, maker's datasheet. Examples: envelope, mass, current per conductor, voltages and clearance classes (pack + to −, pack to chassis, mains to LV), shock/vibration load (say which: handling, a team or competition reg with its clause, drop), thermal (heat sources and the maker's derating), protective earth (which parts are accessible metal and how they bond), IP/dust, service actions, assembly time, fab and cost cap, finish and colour.
2. List the owner's standing rules that bind this assembly (`docs/owner-requirements.md`, `docs/chris-taste.md`, CLAUDE.md working rules, LESSONS.md). A rule you didn't list is a rule you'll break.
3. Put each owner request in `docs/requests.md` word for word, with a measurable done-test, owner and status. Restate it when scope changes.
4. Name the dominant constraint (for the pack: the cells' top-face footprint) and derive from it. Re-derive from the goal; don't inherit an earlier version's geometry ("not overfitting to what the previous Claude did").
5. Name the load cases and say why they bound the scope (a scenario is not a bound). Take each from the **governing regulation, cited by clause**, before adding structure for it (LESSONS 46).
6. **Schedule:** the owner's need-by date, and the lead time of every bought and made part against it (fab turnaround, shipping and import to the delivery country, distributor stock). A part with no definitive date is a risk to name now (owner, MB-6: "If not definitive date, we don't buy from there").

## Exit checks
- [ ] Every row has a number or "don't care", a source, and ⚠️ where unconfirmed.
- [ ] Owner rules that apply are listed by name.
- [ ] Ledger rows exist with done-tests.
- [ ] Need-by date recorded; every long-lead part named with its lead time.
- [ ] Nothing in the list is a ghost of an old version (each traced to the goal).
