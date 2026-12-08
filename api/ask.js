// Resume Studio — server function that calls Claude with YOUR API key,
// so visitors need no Claude account. Deploy on Vercel (see README.md).
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic(); // reads ANTHROPIC_API_KEY from the environment
const MODEL = process.env.CLAUDE_MODEL || "claude-opus-5-5";
const EFFORT = { quick: "low", default: "medium", complex: "high" };
const MAX_PROMPT_CHARS = 60000;
const LIMIT_PER_HOUR = Number(process.env.RATE_LIMIT_PER_HOUR || 40);

// Fixed scope so the endpoint can't be used as a free general-purpose chatbot.
const SYSTEM = `You are the engine behind Resume Studio, a resume, job-description and interview-practice tool.
Only perform tasks about resumes, CVs, job postings, LinkedIn profiles, cover letters, careers and interview practice.
If a request is about anything else, return exactly {"error":"off_topic"}.
Never invent facts about the candidate. Always answer with a single valid JSON value and nothing else: no prose, no code fences.`;

// Best-effort per-IP limit (memory is per server instance; use Vercel KV/Upstash for a hard limit).
const hits = new Map();
function limited(ip) {
  const now = Date.now(), hour = 3600_000;
  const list = (hits.get(ip) || []).filter((t) => now - t < hour);
  list.push(now);
  hits.set(ip, list);
  return list.length > LIMIT_PER_HOUR;
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  if (!process.env.ANTHROPIC_API_KEY)
    return res.status(503).json({ error: "AI isn't set up on this site yet (missing API key)." });
  const allowed = process.env.ALLOWED_ORIGIN; // e.g. https://resume-studio.vercel.app
  if (allowed && req.headers.origin && req.headers.origin !== allowed)
    return res.status(403).json({ error: "Forbidden origin" });

  const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "unknown";
  if (limited(ip)) return res.status(429).json({ error: "Too many requests. Try again in an hour." });

  const { prompt, tier } = req.body || {};
  if (typeof prompt !== "string" || !prompt.trim()) return res.status(400).json({ error: "Missing prompt" });
  if (prompt.length > MAX_PROMPT_CHARS) return res.status(413).json({ error: "That's too long. Shorten the resume or job posting." });

  try {
    const stream = client.beta.messages.stream({
      model: MODEL,
      max_tokens: 16000,
      system: SYSTEM,
      output_config: { effort: EFFORT[tier] || "medium" },
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default", // if a request is declined, the API retries it on a fallback model
      messages: [{ role: "user", content: prompt }],
    });
    const msg = await stream.finalMessage();
    if (msg.stop_reason === "refusal")
      return res.status(422).json({ error: "Claude declined this request. Try rephrasing." });
    const text = msg.content.filter((b) => b.type === "text").map((b) => b.text).join("");
    return res.status(200).json({ text, truncated: msg.stop_reason === "max_tokens" });
  } catch (err) {
    console.error("ask failed:", err?.status, err?.name, err?.message);
    if (err instanceof Anthropic.RateLimitError) return res.status(429).json({ error: "Busy right now. Try again in a minute." });
    if (err instanceof Anthropic.AuthenticationError) return res.status(500).json({ error: "Server API key is missing or invalid." });
    if (err instanceof Anthropic.APIError) return res.status(502).json({ error: "Claude API error (" + err.status + "). Try again." });
    return res.status(500).json({ error: "Unexpected server error." });
  }
}
