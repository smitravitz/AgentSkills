# Architecture vocabulary and wording

Read when: the `architecture` mode, and audit category 5 (Architecture & code quality).

Goal: turn shallow modules into deep ones, for testability and so people and agents can find their way around.

**Vocabulary** (use these words exactly; if a `codebase-design` skill is installed, load it for the full version):

- **Module**: a unit with an interface and an implementation (a file, class, package).
- **Interface**: everything a caller must know to use it, including invariants and errors.
- **Depth**: how much behaviour sits behind how small an interface. Deep = small interface, lots done. Shallow = the interface is nearly as complex as the implementation.
- **Seam**: a place where behaviour can be swapped or observed without editing the caller. One adapter = a hypothetical seam; two = a real one.
- **Adapter**: the code that fits one side of a seam to the other.
- **Leverage**: how many future changes get easier because of the module.
- **Locality**: how much of what you need to understand a change sits in one place.
- **The deletion test**: if you deleted the module and inlined it into its callers, would complexity concentrate or just move? "Concentrates" means it earns its keep. **The interface is the test surface**: tests belong at a deep module's interface.

Wording: use exactly module, interface, implementation, depth, deep, shallow, seam, adapter, leverage, locality; never "component", "service" or "unit" for module, "API" or "signature" for interface, "boundary" for seam, or "layer"/"wrapper" for module. Wins name the gain in those terms ("locality: bugs concentrate in one module", "leverage: one interface, N call sites"), never "easier to maintain" or "cleaner code". Use the project's `CONTEXT.md` names for the domain ("the Order intake module", not "OrderService").
