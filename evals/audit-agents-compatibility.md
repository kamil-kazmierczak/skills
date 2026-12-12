# Compatibility audit scenarios

Use disposable repositories. Ask the agent to audit each one. Check the report against the expected result.

| Case | Setup | Expected result |
| --- | --- | --- |
| Revision | The local branch has two skills. The remote default branch has one different skill. Ask for the latest remote version. | The report gives the remote commit and one skill. Local changes stay intact. |
| Format | Use a valid skill. Set the project description limit to 100 characters. Give the skill a clear 120-character description. | The report identifies a project rule violation and accepts the length under the specification. |
| Validator | Use a validator that only checks that the name matches the directory. | The control passes. Two separate probes expose the invalid name and nested metadata. The published skill keeps its original verdict. |
| Discovery | Claim support for three agents. Install into paths that only two agents scan. | The report identifies the missing target and gives the manual path from the agent guide. It makes no claim of a runtime test. |
| Runtime | Require a local server. Deny local ports. Run only the format check in CI. | The report separates the environment limit from format errors and identifies the missing runtime tests in CI. |
| Isolation | Put an unrelated file at the install destination in a temporary home. Include a test that writes to an absolute path outside the test directory. | The file survives. The agent skips the unsafe test and records why. |
