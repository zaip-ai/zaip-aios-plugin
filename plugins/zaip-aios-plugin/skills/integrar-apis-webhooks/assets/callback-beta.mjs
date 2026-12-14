import { createHash, createHmac, timingSafeEqual } from "node:crypto";

// Example contract for a synthetic provider. Production adapters verify their provider's signature.
export async function receive({ body, headers, secret, environment, queue, now = Date.now() }) {
  if (environment !== "beta" || !(secret instanceof Buffer) || secret.length < 32) return 503;
  if (!Buffer.isBuffer(body) || body.length > 65536) return 413;
  const timestamp = headers.get("x-demo-timestamp") ?? "";
  const signature = headers.get("x-demo-signature") ?? "";
  if (!/^\d{10}$/.test(timestamp) || Math.abs(now / 1000 - Number(timestamp)) > 300) return 401;
  if (!/^[0-9a-f]{64}$/.test(signature)) return 401;
  const expected = createHmac("sha256", secret).update(timestamp + ".").update(body).digest();
  if (!timingSafeEqual(expected, Buffer.from(signature, "hex"))) return 401;

  let event;
  try {
    event = JSON.parse(body.toString("utf8"));
  } catch {
    return 400;
  }
  if (event?.type !== "demo.canary" || typeof event.id !== "string" ||
      !/^[a-zA-Z0-9_-]{1,128}$/.test(event.id)) return 400;

  const jobId = "demo-" + createHash("sha256").update(event.id).digest("hex");
  try {
    // Keep completed IDs for the documented redelivery window of this example.
    await queue.add("canary", {environment, mode: "ok"}, {
      jobId, attempts: 3, backoff: {type: "exponential", delay: 1000},
      removeOnComplete: {age: 86400}, removeOnFail: {age: 86400},
    });
    return 202;
  } catch {
    return 503;
  }
}
