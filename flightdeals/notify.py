"""Notifications natives (Web Push) : aucune appli externe sur le téléphone."""
from __future__ import annotations

import json
import os

SITE = "https://gwendix44-dev.github.io/flight-deals/"


def clean_key(raw: str) -> str:
    """Retire espaces, retours à la ligne et guillemets collés par erreur autour de la clé."""
    k = (raw or "").strip().strip("\"'").strip()
    return k if k.startswith("-----BEGIN") else "".join(k.split())


def diagnose_key(key: str) -> str:
    """Décrit la FORME de la clé (jamais sa valeur) pour aider à corriger le secret."""
    if not key:
        return "VAPID_PRIVATE_KEY est vide."
    if len(key) == 87 and key.startswith("B"):
        return "Tu as collé la clé PUBLIQUE (87 caractères). Il faut la clé PRIVÉE : 43 caractères."
    if key.startswith("-----BEGIN"):
        return "Clé au format PEM."
    return f"La clé fait {len(key)} caractères ; une clé privée valide en fait 43."


def send_push(title: str, body: str, tag: str = "flight-deals", url: str = "./?fresh=1", sender=None) -> bool:
    """Envoie une notification. Renvoie False (sans planter) si la configuration manque ou si l'envoi échoue."""
    key, sub = clean_key(os.environ.get("VAPID_PRIVATE_KEY", "")), os.environ.get("PUSH_SUBSCRIPTION", "").strip()
    if not key or not sub:
        print("[push] non configuré (VAPID_PRIVATE_KEY / PUSH_SUBSCRIPTION absents)")
        return False
    try:
        subscription = json.loads(sub)
        payload = json.dumps({"title": title, "body": body, "tag": tag, "url": url}, ensure_ascii=False)
        send = sender
        if send is None:
            from pywebpush import webpush
            send = lambda **kw: webpush(**kw)
        send(subscription_info=subscription, data=payload, vapid_private_key=key,
             vapid_claims={"sub": "mailto:flight-deals@users.noreply.github.com"}, ttl=3600)
        return True
    except Exception as e:
        print(f"[push] échec : {type(e).__name__}: {str(e)[:200]}")
        print("[push] diagnostic : " + diagnose_key(key))
        return False


def slot_message(label: str, standard: list, business: list):
    """(titre, corps) d'une notification groupée de créneau."""
    n = len(standard) + len(business)
    if n == 0:
        return f"{label} : rien d'exceptionnel", "Aucune offre n'atteint 8/10. Détails dans l'appli."
    parts = [f"{d['origin_city']}→{d['dest_city']} {d['price']} €" + ("" if d["kind"] == "business" else f" (voyage ≈ {d['total']} €)") for d in (standard + business)[:3]]
    return f"{label} : {n} offre{'s' if n > 1 else ''}", " · ".join(parts)
