# Server operations

Use in normal mode for authorized remote investigation, commands and service changes. Select an available SSH/CLI/API/connector or browser according to the task and existing environment; do not assume credentials or open a new paid service.

Before operations, identify the destination host/service, environment (local/staging/production), working directory, account/role, authorized scope and expected outcome. Check available evidence rather than relying on a hostname's apparent meaning. Preserve existing authorization; ask only for a material missing decision or permission.

Independent log analysis and status reads may run concurrently with bounded load. Mutations to the same service, deployment, shared DB, port or output directory need a single owner. Test isolation can require separate accounts, DB/schema, ports and outputs in addition to separate source checkouts. Keep performance measurements and load tests free of conflicting work; their target and scope must be authorized.

For changes, identify the applicable recovery path in proportion to the operation. Verify the actual target state after the command; exit success alone may not show that a deployment is healthy. Record destination, command/operation, relevant version, outcome and concise evidence without copying credentials or unnecessary sensitive logs.

On connection loss or timeout, inspect remote state before repeating writes. For example, query the deployment/job or schema state rather than launching it again. A failed credential or permission check requires resolving that cause, not a larger model. Continue unrelated read-only work when appropriate.

This skill supplies orchestration instructions, not a persistent SSH session manager or transactional server rollback system. Strict runner is Git-only; its filesystem sandbox is not an authorization boundary for connected remote services.
