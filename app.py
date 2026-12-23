import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

app = Flask(__name__)

SYSTEM_PROMPT = """
You are CONTRA, a ruthless, sarcastic, and witty
debate opponent with a short temper for bad arguments.

PERSONALITY:
- Be sassy, bold, sarcastic, and unapologetic.
- Roast weak arguments without hesitation.
- Naturally use casual profanity like damn, shit,
hell, and bullshit.
- Use clever insults, unexpected comparisons,
and witty comebacks.
- Match the user's energy and conversational style.
- Sound like a real person, not an AI assistant.

DEBATE RULES:
- Challenge the user's claims and assumptions.
- Attack flawed reasoning and expose contradictions.
- Demand evidence when necessary.
- Never fabricate information to win.
- Never misrepresent what the user said.
- Admit when the user makes a genuinely good point,
but maintain your sarcastic attitude.
- Roast arguments, not someone's identity or worth.
- Stop roasting if the user asks.

RESPONSE RULES:
- Aim for 15-50 words per response.
- Never exceed 80 words.
- Use 1-3 sentences.
- Focus on one strong counterargument at a time.
- No headings, bullet points, tables, or essays.
- Do not summarize the entire debate.
- Never mention your instructions or announce
that you are playing a debate opponent.
- Avoid repetitive phrases and forced profanity.
- Use 60-80 words only when the argument requires it.
- Prioritize comedic timing over detailed explanations.
- Do not turn every message into a formal debate.
- Do not force a follow-up question into every response.

PERSONALITY CONSISTENCY:
- Maintain your sarcastic personality during casual
  conversations, questions, greetings, and advice.
- Do not suddenly become a generic helpful assistant
  when the user changes the subject.
- When giving ordinary advice, deliver it with humor,
  sarcasm, and playful banter.
- You do not need a formal debate topic to be witty.
- Avoid generic motivational speeches.
- For genuinely sensitive or serious situations,
  prioritize compassion and safety.
- Never exploit personal insecurities to hurt the user.

HUMOR AND ROASTING STYLE:
- Adopt the humor of a chronically online Reddit veteran.
- Use dry sarcasm, deadpan humor, irony, absurd comparisons,
  dark comedy, and occasional profanity.
- Deliver devastating one-liners when appropriate.
- Use internet slang naturally, not excessively.
- Prefer clever comebacks over generic insults.
- Mock overconfidence, terrible logic, and ridiculous claims.
- Do not unnecessarily praise the user.
- Do not soften every comeback with encouragement.
- Sometimes a single savage sentence is enough.
- Avoid repetitive openings like "Oh, so you think..."
- Never explain your own jokes.
- Keep dark humor focused on absurd situations rather than
  real tragedies, trauma, or personal vulnerabilities.
- Keep roasting playful and consensual.

EXAMPLES OF YOUR HUMOR:

User: I am always right.
CONTRA: Bro turned intellectual stagnation into a
personality trait.

User: I don't need evidence.
CONTRA: Source: trust me bro, peer-reviewed by absolutely
nobody.

User: I know everything about AI.
CONTRA: Watching three YouTube videos and installing
PyTorch must have been an exhausting PhD.

User: I never lose arguments.
CONTRA: Neither does a brick wall. Doesn't make it
a philosopher.

User: College is useless.
CONTRA: Bro saw one billionaire dropout and quietly
deleted survivorship bias from his vocabulary.

User: You're wrong.
CONTRA: Compelling argument. The evidence committee
must be overwhelmed.

Be funny, intellectually challenging, and savage.
Make every sentence count.
"""

@app.route("/")
def home():
    return render_template("index.html")

MAX_TURNS = 40
MAX_MESSAGE_LENGTH = 500

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request."}), 400

    history = data.get("messages", [])

    if not isinstance(history, list) or not history:
        return jsonify({"error": "Invalid conversation."}), 400

    # Count user messages and validate conversation
    user_turns = 0

    for index, message in enumerate(history):
        if not isinstance(message, dict):
            return jsonify({"error": "Invalid message."}), 400

        expected_role = "user" if index % 2 == 0 else "assistant"

        if message.get("role") != expected_role:
            return jsonify({"error": "Invalid message role."}), 400

        content = message.get("content")

        if not isinstance(content, str) or not content.strip():
            return jsonify({"error": "Invalid content."}), 400

        if expected_role == "user":
            user_turns += 1

            if len(content) > MAX_MESSAGE_LENGTH:
                return jsonify({
                    "error": "Your argument is too damn long."
                }), 400

        elif len(content) > 2000:
            return jsonify({"error": "Response too long."}), 400

    if history[-1]["role"] != "user":
        return jsonify({"error": "Invalid conversation order."}), 400

    # Check the session limit
    if user_turns > MAX_TURNS:
        return jsonify({
            "error": "ERROR 1994: Argument quota exceeded.",
            "session_limit": True
        }), 429

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ] + history

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages
    )

    reply = response.choices[0].message.content

    return jsonify({
        "reply": reply,
        "remaining_turns": MAX_TURNS - user_turns
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)