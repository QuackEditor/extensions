# Accounts

Let Quack handle logins. Your extension sees the chosen account's name and server. Quack keeps the token and attaches it to approved requests.

## Describe the service

This example uses a fictional issue tracker. Replace the server, paths and field names with your service's API. Add the account under `permissions` in `quack.json`.

```json
{
  "accounts": {
    "tracker": {
      "title": "Issue tracker",
      "server": "api.example.com",
      "whoami": { "path": "/user", "name": "login" },
      "write": true
    }
  }
}
```

Quack fetches `/user` to identify the login and reads the `login` field. Leave out `server` to let users supply their own instance. In that case construct URLs from the returned `login.server`. Omit `write` for a read-only extension.

## Read as the user

Import `accounts`, `http` and `ui` from `"quack"`. Inside a user command, find the current login or offer to sign in. The user can dismiss the prompt.

```ts
const login = await accounts.current("tracker") ?? await ctx.signIn("tracker")
if (!login) return
const url = "https://" + login.server + "/issues"
const res = await http.fetch(url, { account: "tracker", signal: ctx.signal })
if (!res.ok) return ui.notify("Request failed " + res.status, "warning")
const issues = await res.json<unknown>()
if (Array.isArray(issues)) await ui.notify(issues.length + " issues")
```

The account allows GET and HEAD on its server without a separate `hosts` entry. Authenticated requests never follow redirects. See [FetchOptions](api/types.md#fetchoptions) for allowed headers.

## Confirm changes

For a separate **Create issue** command, use the same login and URL setup. Show a short description of the proposed action. Quack displays the account, URL, summary and body for the user to confirm.

```ts
const title = await ctx.prompt({ title: "Issue title" })
if (!title) return
const reply = await ctx.send(url, {
  account: "tracker",
  summary: "Create issue " + title,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ title })
})
if (reply) await ui.notify(reply.ok ? "Issue created" : "Request failed " + reply.status)
```

A declined request returns `undefined`. Every write needs consent, including a POST used to read GraphQL data.

## Manage logins

The chosen login is scoped to the project. A cached login may fail its first request with `SignedOut`. Offer sign-in again on a user action. `await accounts.signOut("tracker")` forgets the project choice.

The [schema](api/manifest.md#permissionsaccounts) covers `auth`, optional token commands and `gitServer` for offering a matching Git login. See [Issues & Pull Requests](https://github.com/QuackEditor/quack-ext-issues) for a working integration.
