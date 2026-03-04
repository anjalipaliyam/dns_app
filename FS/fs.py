from flask import Flask, request, jsonify
import socket

app = Flask(__name__)

def fibonacci(n):
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def register_with_as(hostname, ip, as_ip, as_port):
    message = f"TYPE=A\nNAME={hostname} VALUE={ip} TTL=10\n"
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5)
    sock.sendto(message.encode(), (as_ip, int(as_port)))
    response, _ = sock.recvfrom(4096)
    sock.close()
    return response.decode()

@app.route("/register", methods=["PUT"])
def register():
    data = request.get_json()
    if not data:
        return "Bad Request", 400

    hostname = data.get("hostname")
    ip = data.get("ip")
    as_ip = data.get("as_ip")
    as_port = data.get("as_port")

    if not all([hostname, ip, as_ip, as_port]):
        return "Missing fields", 400

    try:
        response = register_with_as(hostname, ip, as_ip, as_port)
        print(f"AS response: {response}")
        return "Registered successfully", 201
    except Exception as e:
        print(f"Error: {e}")
        return "Registration failed", 500

@app.route("/fibonacci", methods=["GET"])
def get_fibonacci():
    number = request.args.get("number")
    if number is None:
        return "Bad Request: missing number", 400
    try:
        n = int(number)
    except ValueError:
        return "Bad Request: number must be an integer", 400

    result = fibonacci(n)
    return str(result), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090)