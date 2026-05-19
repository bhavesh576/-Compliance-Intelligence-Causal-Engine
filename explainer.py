def generate_explanation(transaction):
    explanation = f"""
    Suspicious Transaction Detected

    Reason:
    - High transaction amount detected
    - Possible unusual transfer behavior
    - Destination country requires review

    Details:
    Sender: {transaction['sender']}
    Receiver: {transaction['receiver']}
    Amount: {transaction['amount']}
    Country: {transaction['country']}
    """

    return explanation