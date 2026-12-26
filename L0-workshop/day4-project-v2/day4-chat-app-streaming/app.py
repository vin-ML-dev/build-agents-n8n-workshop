from flask import Flask, render_template, request
import json
import requests

app = Flask(__name__)


# Page 1: show the chat page
@app.route("/")
def home():
    return render_template("index.html")


# Read the answer from n8n piece by piece, and pass on each piece
def get_pieces(url, message):
    got_answer = False    # becomes True when the first piece arrives

    try:
        # stream=True: don't wait for the full answer, read it as it comes
        response = requests.post(url, json=message, stream=True, timeout=120)

        # n8n sends one small JSON per line, so read line by line
        for line in response.iter_lines(chunk_size=None):
            if not line:                    # skip empty lines
                continue

            piece = json.loads(line)        # JSON text -> Python dictionary

            # n8n sends 3 main types: "begin", "item", "end"
            # only "item" has a piece of the answer
            if piece.get("type") == "item":
                got_answer = True
                # return = send once and stop
                # yield  = send this piece now and continue the loop
                yield piece["content"]

    except Exception as error:
        print("Error:", error)              # show the real error in the terminal

    # No piece came from n8n, so show a help message
    if not got_answer:
        yield "No answer from n8n. Check the URL, and that streaming is on and the workflow is published."


# Page 2: take the student's message, send it to n8n, stream the answer back
@app.route("/chat", methods=["POST"])
def chat():
    # Data sent by the web page
    data = request.json

    # Message in the format n8n needs
    message = {
        "action": "sendMessage",
        "sessionId": data["sessionId"],     # which conversation (for memory)
        "chatInput": data["message"],       # the student's question
    }

    # app.response_class = Flask's Response object
    # We give it get_pieces(), and Flask sends each yielded piece to the browser
    # mimetype="text/plain" = we are sending simple text, not JSON or HTML
    return app.response_class(get_pieces(data["url"], message), mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=True)
