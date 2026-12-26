"""Liens de vérification : Google Flights (dates préremplies) et site officiel."""
from __future__ import annotations

import urllib.parse


def google_flights_url(o, airports) -> str:
    dest = (airports or [o.dest])[0]
    cabin = "business class" if o.cabin == "business" else ""
    if o.depart and o.return_date:
        q = f"Flights from {o.origin} to {dest} on {o.depart.isoformat()} through {o.return_date.isoformat()} {cabin}".strip()
    else:
        q = f"Flights from {o.origin} to {dest} {cabin}".strip()
    return "https://www.google.com/travel/flights?hl=fr&curr=EUR&q=" + urllib.parse.quote(q)


def skyscanner_url(o, airports) -> str:
    """Recherche Skyscanner aux dates de l'offre (site de comparaison, pas de revendeur imposé)."""
    dest = (airports or [o.dest])[0].lower()
    cab = "business" if o.cabin == "business" else "economy"
    path = f"{o.origin.lower()}/{dest}"
    if o.depart:
        path += "/" + o.depart.strftime("%y%m%d")
        if o.return_date:
            path += "/" + o.return_date.strftime("%y%m%d")
    return f"https://www.skyscanner.fr/transport/vols/{path}/?adultsv2=1&cabinclass={cab}&preferdirects=false&currency=EUR"
