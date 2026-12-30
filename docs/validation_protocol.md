# AI-Assisted Work: Validation Protocol

AI tools make analysis faster, but they can be confidently wrong. This is the protocol I follow whenever AI touches billing or financial data.

## 1. Define the rule before asking the AI

Write the business rule in plain words first. Example: *"An invoice is reconciled when paid + contractual adjustment equals the billed amount."* The AI then helps implement the rule. It does not decide what the rule is.

## 2. Plant known problems

Before trusting any check, test it on data where the answer is already known. This project's generator plants 22 specific problems. If a check misses one, the check is wrong, even if it runs without errors.

## 3. Treat "zero exceptions" as a claim to verify

A check that finds nothing is either a clean result or a broken check. Both look the same in the output. During this project, a check returned zero results because its query had been cut off. It was caught only because a planted problem was missing from the report.

## 4. Never force a reconciliation

When numbers do not match, the difference becomes an exception for a person to review. The automation never adjusts, rounds away or hides a difference to make totals balance.

## 5. Leave a trail

Every run writes an audit log: which checks ran, when, and what each one found. Anyone can see what was checked, not only what was flagged.

## 6. Keep confidential data out of AI tools

Real patient, client or payer data never goes into an AI tool that is not approved for it. This project uses fictional data for exactly that reason.
