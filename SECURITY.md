# Security

Skills are instructions that an agent follows with your permissions, and some of them bundle scripts. Read a skill before you install it, from here or from anywhere else.

## Report a vulnerability

Use [private vulnerability reporting](https://github.com/hyperb1iss/hyperskills/security/advisories/new). Please do not open a public issue.

These are in scope:

- A bundled script that runs, writes, or sends something its documentation does not say
- Skill text that leads an agent past the user's permissions, or into following instructions found in untrusted content
- A leak from the `demo-reel` recording sandbox, such as a real config file or credential reaching a take
- A flaw in the release workflow that could publish something other than the reviewed commit

Fixes ship in a new release, and only the latest release is supported.
