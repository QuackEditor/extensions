# Registry notification Worker

The Worker accepts a GitHub Actions OIDC identity and an extension ID. It looks up the approved repository in `entries/` on the registry's main branch. It checks GitHub's repository ID, latest published stable release and tagged manifest before requesting a build. It never accepts a workflow path, repository URL or Git ref from the request body.

## Deploy

Use the Cloudflare account that hosts the Worker. Set up a workers.dev subdomain if the account does not have one yet. From this folder, run the following commands.

```sh
npm ci
npm test
npx wrangler login
npx wrangler whoami
npx wrangler deploy
npx wrangler secret put REGISTRY_DISPATCH_TOKEN
```

At the hidden prompt, enter a fine-grained GitHub token for QuackEditor/extensions with Actions read and write and the default Metadata read permission. Keep the separate site dispatch token in the registry's GitHub Actions secrets. Rotate the Worker token with the same secret command. Never put either token in an extension or a workflow file.

## Delivery

Send a POST to `/notify?id=publisher.name` with a GitHub Actions OIDC bearer token for audience `quack-registry-notify`. The notification job needs `id-token: write`. Only workflow_run, workflow_dispatch and release identities qualify. The registry independently validates the release when it builds.

The Worker replies with 202 for a dispatch or 204 for a duplicate or ineligible listing. An invalid identity gets 401. Retry transient server errors. Each extension has a Durable Object that serializes notifications and stores the highest successfully dispatched version. Scheduled tag checks remain the fallback for a failed downstream build.

Before removing existing notification secrets, replay a real release, verify both published catalogs, then replay it again and check that no second build started.
