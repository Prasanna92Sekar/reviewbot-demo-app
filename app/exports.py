import csv

HEADER = ["id", "user_id", "item", "quantity"]


def export_orders_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow([row["id"], row["user_id"], row["item"], row["quantity"]])
