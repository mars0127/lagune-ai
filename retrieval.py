"""Find relevant documents by topic. No question IDs or stored answers."""
import re

TOPICS = {
    8: r"warrant|garanti",
    4: r"refund|rembours",
    3: r"return|retour|renvo|rendre",
    2: r"free delivery|delivery free|fee|livraison.*gratuit|frais|livraison.*fcfa|shipping cost",
    5: r"cash|pay|paie|visa|mobile money|espèces",
    6: r"cancel|annul",
    7: r"track|suivi|suivre|courier|livreur",
    9: r"service|hours|horaires|whatsapp|contact",
    10: r"privacy|confidential",
    1: r"deliver|livr|shipping",
}


def select_docs(q, docs):
    months = []
    if re.search(r"\b(may|mai)\b", q):
        months.append(11)
    if re.search(r"\b(june|juin)\b", q):
        months.append(12)
    if months:
        return months
    if re.search("revenue|chiffre d.affaires|return rate|taux de retour|on.time|à temps|rating", q):
        return [11, 12]
    for number, pattern in TOPICS.items():
        if re.search(pattern, q):
            if number == 1:
                # A city missing from the delivery list cannot be assumed covered.
                city = re.search(r"(?:deliver(?:y)? to|ship to|livr[\w-]* à|livraison pour)\s+([\w-]+)", q)
                if city and city[1] not in docs[1][1].lower():
                    return []
            return [number]
    return []


def focused_text(number, body, q):
    # For a single metric, avoid confusing total revenue with a category share.
    if number in (11, 12):
        metrics = [
            ("category|catégorie", "category|catégorie"),
            ("on.time|à temps", "on time|à temps"),
            ("mobile money|payment|paiement", "mobile money"),
            ("late|retard|courier|livreur", "courier|livreur"),
            ("return rate|taux de retour", "return rate|taux de retour"),
        ]
        for pattern, label in metrics:
            if re.search(pattern, q):
                lines = [line for line in body.splitlines() if re.search(label, line, re.I)]
                if lines:
                    return body.splitlines()[0] + "\n" + lines[0]
    return body

def compare_delivery(evidence, lang):
    values = re.findall(r"(\d+[.,]\d+)\s*%", evidence)
    may, june = [float(v.replace(",", ".")) for v in values]
    change = abs(june - may)
    if lang == "fr":
        direction = "baisse" if june < may else "hausse"
        return f"Livraisons à temps : {may} % en mai et {june} % en juin, soit une {direction} de {change:.1f} points de pourcentage.".replace(".", ",").rstrip(",") + "."
    direction = "down" if june < may else "up"
    return f"On-time deliveries went {direction} by {change:.1f} percentage points, from {may}% in May to {june}% in June."


def delivery_fee(evidence, q, lang):
    # Calculate eligibility without assuming where a neighbourhood is.
    amount = re.search(r"([0-9][0-9 ,.\u202f]*)\s*fcfa", q)
    if not amount or not re.search("free|gratuit", q):
        return None
    total = int(re.sub(r"\D", "", amount[1]))
    threshold = int("".join(re.findall(r"\d+", evidence.split(".")[0])))
    if total == threshold:
        return None
    if lang == "fr":
        return ("Oui. " if total > threshold else "Non. ") + evidence.splitlines()[-1].split(".")[0] + "."
    return ("Yes. " if total > threshold else "No. ") + evidence.splitlines()[-1].split(".")[0] + "."
