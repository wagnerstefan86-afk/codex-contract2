import time


def main() -> None:
    print("Worker gestartet (PoC-Stub).")
    while True:
        print("Worker heartbeat: wartet auf Aufgaben...")
        time.sleep(30)


if __name__ == "__main__":
    main()
