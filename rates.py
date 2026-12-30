import csv


def load_csv(path: str) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def find_rate(origin: str, destination: str, size: str) -> float | None:
    for row in load_csv("rates.csv"):
        same_lane = row["origin"] == origin and row["destination"] == destination
        if same_lane and row["container_size"] == size:
            return float(row["price_usd"])
    return None


def lane_exists(origin: str, destination: str) -> bool:
    for row in load_csv("rates.csv"):
        if row["origin"] == origin and row["destination"] == destination:
            return True
    return False


def find_surcharge(cargo_type: str) -> float | None:
    for row in load_csv("surcharges.csv"):
        if row["cargo_type"] == cargo_type:
            return float(row["extra_usd_per_container"])
    return None


def total_price(origin: str, destination: str, size: str, cargo_type: str, quantity: int) -> float | None:
    rate = find_rate(origin, destination, size)
    extra = find_surcharge(cargo_type)
    if rate is None or extra is None:
        return None
    return (rate + extra) * quantity


def ports_texts() -> str:
    rows = load_csv("rates.csv")
    ports = sorted({r["origin"] for r in rows} | {r["destination"] for r in rows})
    return "\n".join(ports)


def destinations_from(origin: str) -> list[str]:
    rows = load_csv("rates.csv")
    return sorted({r["destination"] for r in rows if r["origin"] == origin})

def sizes_on_lane(origin: str, destination: str) -> list[str]:
    rows = load_csv("rates.csv")
    return [r["container_size"] for r in rows if r["origin"] == origin and r["destination"] == destination]