import pandas as pd

def detect_suspicious_transactions(df):
    suspicious = []

    for index, row in df.iterrows():
        if row["amount"] > 50000:
            suspicious.append({
                "sender": row["sender"],
                "receiver": row["receiver"],
                "amount": row["amount"],
                "country": row["country"]
            })

    return suspicious