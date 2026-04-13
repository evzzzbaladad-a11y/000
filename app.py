from flask import Flask, render_template, request, jsonify
import random, string

app = Flask(__name__)
rooms = {}

def generate_room():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create_room", methods=["POST"])
def create_room():
    room = generate_room()
    rooms[room] = {
        "players": 1,
        "secret": random.randint(1,100),
        "lives": 10,
        "turn": 1,
        "started": False
    }
    return jsonify({"room": room})

@app.route("/join_room", methods=["POST"])
def join_room():
    code = request.json["room"]
    if code in rooms and rooms[code]["players"] < 2:
        rooms[code]["players"] += 1
        rooms[code]["started"] = True
        return jsonify({"status": "joined"})
    return jsonify({"status": "failed"})

@app.route("/guess", methods=["POST"])
def guess():
    code = request.json["room"]
    player = request.json["player"]
    guess = int(request.json["guess"])

    room = rooms[code]

    if player != room["turn"]:
        return jsonify({"result": "wait", "lives": room["lives"]})

    room["lives"] -= 1
    secret = room["secret"]

    if guess < secret:
        result = "higher"
    elif guess > secret:
        result = "lower"
    else:
        result = "correct"

    room["turn"] = 2 if room["turn"] == 1 else 1

    response = {"result": result, "lives": room["lives"]}

    if result == "correct":
        response["number"] = secret
    elif room["lives"] <= 0:
        response["result"] = "lost"
        response["number"] = secret

    return jsonify(response)

if __name__ == "__main__":
    app.run()
