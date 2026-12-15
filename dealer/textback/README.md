# Dealer text-back

If a customer calls the dealership and nobody answers, this texts them back within seconds. An AI keeps the text chat going, tries to book a visit, and texts the sales manager when a person needs to step in. It also texts web leads as soon as they come in.

## How it works
1. Customer calls the Twilio number. `/voice` rings the real sales line for 20 seconds.
2. If nobody picks up, `/voice/done` texts the caller (at most once every 12 hours) and pings the manager.
3. Customer texts back. `/sms` sends the thread to Claude, which replies in short SMS. When the customer asks about price, payments, a trade, or a person, wants to buy, or books a time, the manager gets a text.
4. Website form posts to `/lead`. The lead gets a text right away. Between 9pm and 8am it waits in a queue and goes out in the morning.
5. STOP / START opt-outs are honored. The bot never states prices, inventory, or credit decisions.

## Setup
```bash
cd dealer/textback && npm install
cp config.example.json config.json   # fill in dealership info + phone numbers
export ANTHROPIC_API_KEY=...          # without it the bot sends a safe canned reply
export TWILIO_ACCOUNT_SID=... TWILIO_AUTH_TOKEN=...   # without them, texts only print (dry run)
export PUBLIC_URL=https://your-host   # turns on Twilio signature checks
export LEAD_KEY=some-secret           # optional: web form must send header x-lead-key
npm start
```
In the Twilio console, set the number's **A call comes in** webhook to `PUBLIC_URL/voice` and **A message comes in** to `PUBLIC_URL/sms`. Texting from a business number in the US needs A2P 10DLC registration in Twilio first.

## Test
`npm test` runs 15 offline tests. No keys needed.

Model: `claude-opus-5-5` at low effort, with server-side refusal fallback on. Change it with `TEXTBACK_MODEL`.
