from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from MULTIAGENT import run_agents

app = Flask(__name__)


@app.route("/", methods=["GET"])
def test():
    return "Tested"


@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.values.get("Body", "").strip()
    resp = MessagingResponse()
    msg = resp.message()

    if not incoming_msg:
        msg.body("Please send a text question.")
        return str(resp)

    try:
        output = run_agents(incoming_msg)
    except Exception as e:
        print("Agent error:", repr(e))
        output = "Something went wrong while processing your question."

    msg.body(output)
    return str(resp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=4000, debug=False)