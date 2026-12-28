import { DurableObject } from "cloudflare:workers"
import { candidate, dispatch, identity } from "./notify.js"

export class Releases extends DurableObject {
  // Serialize retries for the same approved extension, including simultaneous deliveries.
  notify(version) {
    return this.ctx.blockConcurrencyWhile(() =>
      dispatch(this.ctx.storage, version, this.env.REGISTRY_DISPATCH_TOKEN))
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url)
    if (request.method !== "POST" || url.pathname !== "/notify") return new Response(null, { status: 404 })
    const bearer = request.headers.get("Authorization")?.match(/^Bearer (\S+)$/)
    const claims = bearer && await identity(bearer[1]).catch(() => null)
    if (!claims) return new Response(null, { status: 401 })
    if (!env.REGISTRY_DISPATCH_TOKEN) return new Response(null, { status: 503 })
    try {
      const id = url.searchParams.get("id") || ""
      const version = await candidate(id, claims, env.REGISTRY_DISPATCH_TOKEN)
      // Unlisted repositories can publish their first release before submitting it.
      if (!version) return new Response(null, { status: 204 })
      const status = await env.RELEASES.getByName(id).notify(version)
      return new Response(null, { status })
    } catch (error) {
      console.error("Registry notification failed", error.message)
      return new Response(null, { status: 502 })
    }
  },
}
