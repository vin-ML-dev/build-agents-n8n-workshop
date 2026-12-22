from flask import Flask, render_template, request
import requests

app = Flask(__name__)


# Page 1: show the chat page
@app.route("/")
def home():
    return render_template("index.html")


# Page 2: take the student's message, send it to n8n, return the answer
@app.route("/chat", methods=["POST"])
def chat():
    # 1. Get the data sent by the web page
    data = request.json

    # 2. Prepare the message in the format n8n needs
    message = {
        "action": "sendMessage",
        "sessionId": data["sessionId"],
        "chatInput": data["message"],
    }

    # 3. Send it to n8n and return the agent's answer
    try:
        response = requests.post(data["url"], json=message, timeout=120)
        answer = response.json()["output"]
        return {"reply": answer}
    except Exception as error:
        print("Error:", error)
        return {"reply": "No answer from n8n. Check the URL and that the workflow is published."}


if __name__ == "__main__":
    app.run(debug=True)
