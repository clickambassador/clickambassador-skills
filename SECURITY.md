# Security

Report a vulnerability in these skills, the plugin, or the Click Ambassador API to **security@clickambassador.com**.
Please do not open a public issue for it. Include what you found, how to reproduce it and what it affects; we
acknowledge reports within three working days.

## What matters most here

Skills are instructions that an agent follows with a person's API token. We treat as security issues, among others:

- text in a skill that would lead an agent to move money, change payout details, publish, message or delete without
  the person's explicit approval;
- anything that would make an agent reveal, log or commit a token, a conversion secret, tax details or payout
  details;
- a script in this repository that sends data anywhere other than `clickambassador.com`, or that executes input it
  downloaded;
- a release artifact whose build provenance does not verify.

## Verifying a release

Every release artifact carries a build-provenance attestation:

```sh
gh attestation verify clickambassador-skills-0.1.1.zip --repo clickambassador/clickambassador-skills
```

## Tokens

Use a token with the narrowest scopes that do the job, leave `money:write` off unless the agent must move money, and
set a daily spend cap when it must. Revoke a token you no longer need on the Developers page of your workspace or
with `tokens.revoke`.
