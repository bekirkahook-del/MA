// The "free website, paid AI receptionist" offer used in every pitch.
// Edit prices and wording here; the email drafts and preview pages read from it.
export const AGENCY = {
  name: process.env.AGENCY_NAME || "Web Associates",
  sender: process.env.AGENCY_SENDER_NAME || "",
  website: process.env.AGENCY_WEBSITE || "",
  phone: process.env.AGENCY_PHONE || "",
  // Postal address for the email footer (US CAN-SPAM requires one in commercial email).
  address: process.env.AGENCY_ADDRESS || "",
};

export const OFFER = {
  hook: "We rebuilt your website for free. It's yours to keep, no strings attached.",
  free: {
    name: "Free website refresh",
    price: "$0",
    includes: [
      "A modern, mobile-first redesign of your current site",
      "Your real services, contact details and copy, rewritten to convert",
      "We put it live on your domain for you",
    ],
  },
  tiers: [
    {
      name: "AI Receptionist",
      price: "$149/mo",
      includes: [
        "24/7 AI chat trained on your website, answering in seconds",
        "Captures name, phone and email from every serious visitor",
        "Instant lead alerts to your phone or inbox",
        "Flat monthly price: no per-chat or per-resolution fees",
      ],
    },
    {
      name: "Growth",
      price: "$299/mo",
      includes: [
        "Everything in AI Receptionist",
        "Monthly site updates and new pages on request",
        "Local SEO tune-up and Google Business Profile help",
        "Monthly report: top questions, leads, missed opportunities",
      ],
    },
  ],
};

// Adds the footer every cold email needs to stay deliverable and legal:
// who it's from, a postal address and a one-line way to opt out.
// Only adds the pieces the body doesn't already have.
export function withEmailFooter(body) {
  let text = String(body || "").replace(/\s+$/, "");
  const lower = text.toLowerCase();
  const lines = [];
  if (AGENCY.website && !lower.includes(AGENCY.website.replace(/^https?:\/\//, "").toLowerCase())) lines.push(AGENCY.website);
  if (AGENCY.address && !text.includes(AGENCY.address)) lines.push(AGENCY.address);
  if (!/(not interested|unsubscribe|opt out|won't email again)/i.test(text)) lines.push(`Not interested? Reply "no" and I won't email again.`);
  return lines.length ? `${text}\n${lines.join("\n")}` : text;
}
