// The AI part: reads the text thread, writes the next SMS, flags when a human must step in.
import Anthropic from "@anthropic-ai/sdk";

export const MODEL = process.env.TEXTBACK_MODEL || "claude-opus-5-5";

const SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["reply", "handoff", "reason", "appointment"],
  properties: {
    reply: { type: "string", description: "The SMS to send. Under 320 characters." },
    handoff: { type: "boolean", description: "True when a salesperson must take over now." },
    reason: { type: "string", description: "One short line for the sales manager. Empty if nothing to flag." },
    appointment: { type: "string", description: "Day/time the customer agreed to come in, as they said it. Empty if none." },
  },
};

export function systemPrompt(cfg) {
  return [
    `You text customers for ${cfg.dealership}, a car dealership in ${cfg.city}.`,
    `Address: ${cfg.address}. Hours: ${cfg.hours}.`,
    `Facts you may use: ${(cfg.facts || []).join(" ")}`,
    "",
    "Goal: answer quickly and get the customer to book a visit or test drive with a real person.",
    "Write like a friendly salesperson texting: short, plain, one question at a time, no emojis unless they use them.",
    "Keep every reply under 320 characters.",
    "You do not know live inventory, prices, payments, trade-in values or credit decisions. Never state or guess them;",
    "say a team member will confirm and set handoff to true.",
    "Set handoff to true when the customer asks for a person, is upset, wants a price/payment/trade number, or is ready to buy.",
    "When they agree to a day/time, confirm it back and put it in appointment.",
    "Never pretend to be human if asked; say you are the dealership's text assistant and a person will follow up.",
  ].join("\n");
}

export function fallbackReply(cfg) {
  return {
    reply: `Thanks for reaching out to ${cfg.dealership}! A team member will text you shortly. When works best for you to stop by?`,
    handoff: true,
    reason: "AI unavailable, sent canned reply",
    appointment: "",
  };
}

export function makeBrain(cfg, client = process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN ? new Anthropic() : null) {
  return async function think(messages) {
    if (!client) return fallbackReply(cfg);
    // Claude needs the thread to start with the customer; drop leading bot lines.
    const turns = [];
    for (const m of messages) {
      let role = m.role === "customer" ? "user" : "assistant";
      let content = m.text;
      if (!turns.length && role === "assistant") {
        role = "user";
        content = `[We texted first: "${m.text}"]`;
      }
      const last = turns[turns.length - 1];
      if (last && last.role === role) last.content += "\n" + content;
      else turns.push({ role, content });
    }
    if (!turns.length || turns[turns.length - 1].role !== "user") return null; // nothing new to answer

    try {
      const res = await client.beta.messages.create({
        model: MODEL,
        max_tokens: 2000,
        betas: ["server-side-fallback-2026-07-01"],
        fallbacks: "default",
        output_config: { effort: "low", format: { type: "json_schema", schema: SCHEMA } },
        system: [{ type: "text", text: systemPrompt(cfg), cache_control: { type: "ephemeral" } }],
        messages: turns,
      });
      if (res.stop_reason === "refusal") return { ...fallbackReply(cfg), reason: "AI declined this thread" };
      const text = res.content.filter((b) => b.type === "text").map((b) => b.text).join("");
      const out = JSON.parse(text);
      out.reply = String(out.reply).slice(0, 480);
      return out;
    } catch (err) {
      if (err instanceof Anthropic.RateLimitError) console.error("Claude rate limited");
      else if (err instanceof Anthropic.APIError) console.error(`Claude error ${err.status}: ${err.message}`);
      else console.error("Claude call failed:", err.message);
      return fallbackReply(cfg);
    }
  };
}
