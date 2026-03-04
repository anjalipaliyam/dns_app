import socket
import os

DNS_FILE = "dns_records.txt"

def save_record(name, value, rec_type, ttl):
    records = []
    if os.path.exists(DNS_FILE):
        with open(DNS_FILE, "r") as f:
            records = [l.strip() for l in f if l.strip()]
    
    with open(DNS_FILE, "w") as f:
        for r in records:
            parts = r.split(",")
            if len(parts) == 4 and parts[0] == name:
                continue 
            f.write(r + "\n")
        f.write(f"{name},{value},{rec_type},{ttl}\n")

def lookup_record(name, rec_type):
    if not os.path.exists(DNS_FILE):
        return None
    with open(DNS_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 4:
                n, v, t, ttl = parts
                if n == name and t == rec_type:
                    return (n, v, t, ttl)
    return None

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 53533))
    print("AS listening on UDP port 53533...")

    while True:
        data, addr = sock.recvfrom(4096)
        message = data.decode().strip()
        print(f"Received raw message: {repr(message)}")

        fields = {}
        for line in message.split("\n"):
            line = line.strip()
            if not line:
                continue
            if "=" in line:
                parts = line.split()
                for part in parts:
                    if "=" in part:
                        k, v = part.split("=", 1)
                        fields[k.strip()] = v.strip()

        print(f"Parsed fields: {fields}")

        if "VALUE" in fields:
            name = fields.get("NAME")
            value = fields.get("VALUE")
            rec_type = fields.get("TYPE", "A")
            ttl = fields.get("TTL", "10")

            save_record(name, value, rec_type, ttl)
            print(f"Registered: {name} -> {value}")

            response = f"TYPE={rec_type}\nNAME={name} VALUE={value} TTL={ttl}\n"
            sock.sendto(response.encode(), addr)
        else:
            name = fields.get("NAME")
            rec_type = fields.get("TYPE", "A")

            print(f"Looking up: {name}, {rec_type}")
            record = lookup_record(name, rec_type)
            if record:
                n, v, t, ttl = record
                response = f"TYPE={t}\nNAME={n} VALUE={v} TTL={ttl}\n"
                print(f"Found: {response}")
            else:
                response = "ERROR: Not found\n"
                print("Not found!")
            sock.sendto(response.encode(), addr)

if __name__ == "__main__":
    main()