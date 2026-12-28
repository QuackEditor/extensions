import test from "node:test"
import assert from "node:assert/strict"
import { generateKeyPair, SignJWT } from "jose"
import { candidate, dispatch, identity } from "./notify.js"

const claims = { repository: "pond/words", repository_id: "123", event_name: "workflow_run" }
const entry = { repository: "https://github.com/pond/words" }
const release = { tag_name: "v1.10.0" }
const manifest = { id: "pond.words", version: "1.10.0" }

test("only accept recent GitHub identities for this audience and event", async () => {
  const { privateKey, publicKey } = await generateKeyPair("RS256")
  const sign = (event, aud, expiry) => new SignJWT({ ...claims, event_name: event })
    .setProtectedHeader({ alg: "RS256" }).setIssuedAt().setExpirationTime(expiry)
    .setIssuer("https://token.actions.githubusercontent.com").setAudience(aud).sign(privateKey)
  const aud = "quack-registry-notify"
  const token = await sign("workflow_run", aud, "5m")
  assert.equal((await identity(token, publicKey)).repository, claims.repository)
  await assert.rejects(identity(token, (await generateKeyPair("RS256")).publicKey))
  await assert.rejects(identity(await sign("pull_request", aud, "5m"), publicKey))
  await assert.rejects(identity(await sign("release", "another-service", "5m"), publicKey))
  await assert.rejects(identity(await sign("release", aud, 1), publicKey))
})

test("require an approved repository and a matching stable release", async () => {
  function check(...objects) {
    return candidate(manifest.id, claims, "test", async (url, opts) => {
      assert.equal(opts.redirect, "manual")
      assert.equal(opts.headers.Authorization, undefined)
      return Response.json(objects.shift())
    })
  }
  const repo = { id: 123 }
  assert.equal(await check(entry, repo, release, manifest), manifest.version)
  assert.equal(await check({ delisted: true }), undefined)
  assert.equal(await check({ repository: entry.repository + "-fork" }), undefined)
  assert.equal(await check(entry, { id: 124 }), undefined)
  assert.equal(await check(entry, repo, { ...release, prerelease: true }), undefined)
  assert.equal(await check(entry, repo, release, { ...manifest, id: "fake.name" }), undefined)
  assert.equal(await check(entry, repo, release, { ...manifest, version: "1.0.0" }), undefined)
})

test("dispatch only monotonically increasing versions and retry failed requests", async () => {
  const map = new Map()
  const storage = { get: key => map.get(key), put: (key, value) => map.set(key, value) }
  let calls = 0
  const send = version => dispatch(storage, version, "test", async (url, options) => {
    assert.equal(url, "https://api.github.com/repos/QuackEditor/extensions/actions/workflows/registry.yml/dispatches")
    assert.equal(options.redirect, "manual")
    assert.deepEqual(JSON.parse(options.body), { ref: "main" })
    return new Response(null, { status: ++calls === 1 ? 503 : 204 })
  })
  await assert.rejects(send("1.9.0"))
  assert.equal(await send("1.9.0"), 202)
  assert.equal(await send("1.10.0"), 202)
  assert.equal(await send("1.10.0"), 204)
  assert.equal(await send("1.9.1"), 204)
  assert.equal(calls, 3)
})

test("retry throttled public reads with GitHub credentials and refuse redirects", async () => {
  const calls = []
  const read = async (url, opts) => {
    assert.equal(new URL(url).origin, "https://api.github.com")
    assert.equal(opts.redirect, "manual")
    calls.push(opts.headers.Authorization)
    return new Response(null, { status: calls.length === 1 ? 403 : 302 })
  }
  await assert.rejects(candidate(manifest.id, claims, "test", read), /302/)
  assert.deepEqual(calls, [undefined, "Bearer test"])
})
