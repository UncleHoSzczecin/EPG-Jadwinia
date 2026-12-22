#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przycinacz EPG — EPG-Jadwinia.

Pobiera pełny polski przewodnik XMLTV z epg.ovh (5 dni, ok. 75 MB po
rozpakowaniu) i zostawia tylko programy z najbliższych WINDOW_HOURS
godzin (domyślnie 36 h: pełna doba do przodu plus zapas, razem
z programami, które już trwają). Kanały przechodzą w całości —
są potrzebne do nazw i logo.

Użycie:
    python3 trim_epg.py [źródło] [plik wynikowy]
    źródło        adres URL albo lokalny plik .gz (domyślnie epg.ovh/pl.gz)
    plik wynikowy domyślnie epg-24h.xml.gz

Tylko biblioteka standardowa Pythona — działa na GitHub Actions
bez instalacji czegokolwiek.
"""

import gzip
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from xml.etree import ElementTree as ET

SOURCE = "https://epg.ovh/pl.gz"
WINDOW_HOURS = 36


def parse_time(text):
    """Czas XMLTV, np. '20261222190000 +0100' -> datetime ze strefą."""
    text = (text or "").strip()
    dt = datetime.strptime(text[:14], "%Y%m%d%H%M%S")
    rest = text[14:].strip()
    if rest:
        sign = 1 if rest[0] == "+" else -1
        offset = timedelta(hours=int(rest[1:3]), minutes=int(rest[3:5]))
        dt = dt.replace(tzinfo=timezone(sign * offset))
    else:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SOURCE
    out = sys.argv[2] if len(sys.argv) > 2 else "epg-24h.xml.gz"

    if src.startswith("http"):
        req = urllib.request.Request(
            src, headers={"User-Agent": "EPG-Jadwinia/trim_epg"})
        raw = urllib.request.urlopen(req, timeout=600)
    else:
        raw = open(src, "rb")

    now = datetime.now(timezone.utc)
    horizon = now + timedelta(hours=WINDOW_HOURS)
    channels = kept = dropped = 0

    with raw, gzip.open(out, "wb", compresslevel=9) as gz:
        def write(text):
            gz.write(text.encode("utf-8"))

        write('<?xml version="1.0" encoding="UTF-8"?>\n')
        write('<tv generator-info-name="EPG-Jadwinia '
              '(przyciete z epg.ovh)">\n')
        stream = gzip.GzipFile(fileobj=raw)
        context = ET.iterparse(stream, events=("start", "end"))
        root = None
        for event, elem in context:
            if event == "start":
                if root is None:
                    root = elem
                continue
            if elem.tag == "channel":
                channels += 1
                write(ET.tostring(elem, encoding="unicode") + "\n")
                elem.clear()
                root.clear()
            elif elem.tag == "programme":
                try:
                    start = parse_time(elem.get("start"))
                    stop = parse_time(elem.get("stop")) \
                        if elem.get("stop") else None
                except Exception:
                    start = stop = None
                keep = False
                if start is not None:
                    if stop is not None:
                        keep = stop > now and start < horizon
                    else:
                        keep = start < horizon and \
                            start > now - timedelta(hours=6)
                if keep:
                    kept += 1
                    write(ET.tostring(elem, encoding="unicode") + "\n")
                else:
                    dropped += 1
                elem.clear()
                root.clear()
        write("</tv>\n")

    print("Kanały: %d, zostawione programy: %d, odrzucone: %d"
          % (channels, kept, dropped))
    print("Okno: %s .. %s (UTC)" % (now.isoformat(), horizon.isoformat()))


if __name__ == "__main__":
    main()
