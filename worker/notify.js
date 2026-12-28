import { createRemoteJWKSet, jwtVerify } from "jose"

const issuer = "https://token.actions.githubusercontent.com"
const keys = createRemoteJWKSet(new URL(issuer + "/.well-known/jwks"))
const registry = "https://api.github.com/repos/QuackEditor/extensions"
const headers = { "User-Agent": "quack-registry-notify" }

export async function identity(token, key = keys) {
  const { payload } = await jwtVerify(token, key, {
    algorithms: ["RS256"], issuer, audience: "quack-registry-notify",
    requiredClaims: ["exp", "iat", "repository", "repository_id", "event_name"],
    maxTokenAge: "5m", clockTolerance: 5,
  })
  if (!/^[\w.-]+\/[\w.-]+$/.test(payload.repository) ||
      !/^\d+$/.test(payload.repository_id) ||
      !["workflow_run", "workflow_dispatch", "release"].includes(payload.event_name)) {
    throw new Error("Unexpected GitHub identity")
  }
  return payload
}

// Treat the notification as a hint. Read the approval and release independently.
export async function candidate(id, claims, token, request = fetch) {
  if (!/^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+$/.test(id) || id.length > 200) return
  async function get(url, accept = "application/vnd.github+json") {
    const options = { headers: { ...headers, Accept: accept }, redirect: "manual" }
    let response = await request(url, options)
    // Workers share public egress addresses. Retry throttled reads against
    // GitHub's authenticated quota, never forwarding credentials to redirects.
    if ([403, 429].includes(response.status) && new URL(url).origin === "https://api.github.com") {
      response = await request(url, {
        ...options, headers: { ...options.headers, Authorization: "Bearer " + token },
      })
    }
    if (response.status === 404) return
    if (!response.ok) throw new Error("GitHub returned " + response.status)
    return response.json()
  }
  const raw = "application/vnd.github.raw+json"
  const entry = await get(registry + "/contents/entries/" + id + ".json?ref=main", raw)
  if (!entry?.repository || entry.delisted) return
  const repo = claims.repository
  if (entry.repository.replace(/\.git$/, "").toLowerCase() !== "https://github.com/" + repo.toLowerCase()) return
  const url = "https://api.github.com/repos/" + repo
  const info = await get(url)
  if (!info || info.private || info.archived || info.disabled || String(info.id) !== claims.repository_id) return
  const release = await get(url + "/releases/latest")
  if (!release || release.draft || release.prerelease) return
  const match = /^v?([0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9})$/.exec(release.tag_name)
  if (!match) return
  const manifest = await get(url + "/contents/quack.json?ref=refs/tags/" + match[0], raw)
  if (manifest?.id === id && manifest.version === match[1]) return match[1]
}

export async function dispatch(storage, version, token, request = fetch) {
  const last = await storage.get("version")
  if (last && last.localeCompare(version, "en", { numeric: true }) >= 0) return 204
  const response = await request(registry + "/actions/workflows/registry.yml/dispatches", {
    method: "POST", redirect: "manual",
    headers: { ...headers, Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ ref: "main" }),
  })
  if (!response.ok) throw new Error("Dispatch returned " + response.status)
  await storage.put("version", version)
  return 202
}
