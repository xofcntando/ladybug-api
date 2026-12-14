// Cloudflare Pages Function: proxies every non-static path (the whole API) to the Render service.
// Static files (console, pricing page, brand assets) are excluded in cloudflare/_routes.json and are
// served straight from Pages. Set API_ORIGIN in the Pages project settings to override the default.
const DEFAULT_ORIGIN = "https://ladybug-api-3omo.onrender.com";

export async function onRequest({ request, env }) {
  const origin = (env.API_ORIGIN || DEFAULT_ORIGIN).replace(/\/+$/, "");
  const incoming = new URL(request.url);
  const target = new URL(origin + incoming.pathname + incoming.search);

  const headers = new Headers(request.headers);
  headers.delete("host");
  const ip = request.headers.get("cf-connecting-ip");
  if (ip) headers.set("x-forwarded-for", ip);
  headers.set("x-forwarded-host", incoming.host);
  headers.set("x-forwarded-proto", incoming.protocol.replace(":", ""));

  const upstream = await fetch(target.toString(), {
    method: request.method,
    headers,
    body: ["GET", "HEAD"].includes(request.method) ? undefined : request.body,
    redirect: "manual",
  });

  // Stream the response through untouched (downloads can be large).
  return new Response(upstream.body, {
    status: upstream.status,
    statusText: upstream.statusText,
    headers: upstream.headers,
  });
}
