from flask import Flask, request
import socket
import requests

app = Flask(__name__)

def query_dns(hostname, as_ip, as_port):
    message = f"TYPE=A\nNAME={hostname}\n"
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5)
    sock.sendto(message.encode(), (as_ip, int(as_port)))
    response, _ = sock.recvfrom(4096)
    sock.close()
    return response.decode()

def parse_ip_from_dns(response):
    for line in response.split("\n"):
        if "VALUE=" in line:
            parts = line.split()
            for part in parts:
                if part.startswith("VALUE="):
                    return part.split("=")[1]
    return None

@app.route("/fibonacci", methods=["GET"])
def fibonacci():
    hostname = request.args.get("hostname")
    fs_port = request.args.get("fs_port")
    number = request.args.get("number")
    as_ip = request.args.get("as_ip")
    as_port = request.args.get("as_port")

    if not all([hostname, fs_port, number, as_ip, as_port]):
        return "Bad Request: missing parameters", 400

    try:
        dns_response = query_dns(hostname, as_ip, as_port)
        print(f"DNS Response: {dns_response}")

        fs_ip = parse_ip_from_dns(dns_response)
        if not fs_ip:
            return "DNS lookup failed", 500

        url = f"http://{fs_ip}:{fs_port}/fibonacci?number={number}"
        print(f"Calling FS at: {url}")
        resp = requests.get(url, timeout=5)
        return resp.text, resp.status_code

    except Exception as e:
        print(f"Error: {e}")
        return "Internal Server Error", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)