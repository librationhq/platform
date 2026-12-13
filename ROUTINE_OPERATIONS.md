# Routine operations

These procedures carry out the choices in [OPERATIONS.md](OPERATIONS.md).

- When handing over a candidate, put its current head, the commands that ran, their results and any remaining
  verification limits together in the pull request. Keep earlier results attached to the head they measured.
- When taking over an open pull request, read its current head, required check results and verdict together.
  Use the issue and pull request to recover the next action.
- When planning capacity, group open pull requests by what each is waiting for. Use their existing review,
  check and merge status to identify work that can move with the capacity already assigned.
