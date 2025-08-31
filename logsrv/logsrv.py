import socket, threading, datetime, os
HOST, PORT = "0.0.0.0", 9009

os.makedirs("/logs", exist_ok=True)
LOG_FILE = "/logs/logsrv.log"

def write_log(message):
    print(message)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(message + "\n")
            f.flush()
    except Exception as e:
        print(f"Failed to write to log file: {e}")

def handle(connection, addr):
    with connection:
        while True:
            try:
                data = connection.recv(1024)
                if not data:
                    break
                ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
                log_msg = f"[{ts}] {addr[0]}:{addr[1]} -> {data.decode('utf-8','ignore').strip()}"
                write_log(log_msg)
            except Exception as e:
                error_msg = f"Error handling connection from {addr}: {e}"
                write_log(error_msg)
                break
def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"[logsrv] listening on {HOST}:{PORT}")
        while True:
            connection, addr = s.accept()
            threading.Thread(target=handle, args=(connection, addr), daemon=True).start()

if __name__ == "__main__":
    main()
