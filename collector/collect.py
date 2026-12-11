"""Aaj Ka Rate price collector.

Runs once a day (GitHub Actions) and writes data/prices.json, the single
file the app downloads. Sources:

  1. PBS weekly SPI annex (official city-wise prices, 17 cities)
  2. Daily fuel rates (petrol, diesel) with a manual override file
  3. Online grocery stores running Shopify (public products.json feed)

Every source is optional: if one fails, the last good data for it is kept,
so the app never goes blank.

Usage:  python collector/collect.py            (normal daily run)
        python collector/collect.py --offline  (rebuild from cached files only)
"""

import io
import json
import re
import sys
import time
import html as htmllib
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests
import openpyxl

from catalog import ITEMS, STORE_FOOD_TYPES, STORE_FOOD_TAGS, STORE_CATS, STORE_CITIES

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = DATA / "cache"
OUT = DATA / "prices.json"
HISTORY = DATA / "history.json"
FUEL_MANUAL = DATA / "fuel_manual.json"
STORES_CFG = ROOT / "collector" / "stores.json"

PKT = timezone(timedelta(hours=5))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 AajKaRateBot/1.0")
OFFLINE = "--offline" in sys.argv

session = requests.Session()
session.headers["User-Agent"] = UA


def log(*a):
    print(datetime.now(PKT).strftime("%H:%M:%S"), *a, flush=True)


def get(url, tries=3, timeout=120, **kw):
    last = None
    for i in range(tries):
        try:
            r = session.get(url, timeout=timeout, **kw)
            r.raise_for_status()
            return r
        except Exception as e:  # network is flaky, retry
            last = e
            time.sleep(5 * (i + 1))
    raise last


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def num(v):
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    try:
        return round(float(str(v).replace(",", "")), 2)
    except Exception:
        return None


# ---------------------------------------------------------------- 1. SPI

SPI_API = ("https://www.pbs.gov.pk/wp-json/wp/v2/posts?search=Sensitive%20Price%20Indicator"
           "&per_page={n}&_fields=date,slug,content")


def spi_week_list(n):
    """Latest n SPI posts: [(week_end 'YYYY-MM-DD', annex_xlsx_url)] newest first."""
    posts = get(SPI_API.format(n=n)).json()
    out = []
    for p in posts:
        links = re.findall(r'href="([^"]+)"', p["content"]["rendered"])
        xl = [u for u in links if re.search(r"annex[^/]*\.xlsx$", u, re.I)]
        m = re.search(r"(\d{1,2})[.\-](\d{1,2})[.\-](\d{4})", (xl[0] if xl else p["slug"]))
        if not xl or not m:
            continue
        d, mo, y = m.groups()
        out.append((f"{y}-{int(mo):02d}-{int(d):02d}", xl[0]))
    return out


def parse_annex(xlsx_bytes):
    """Parse the Appendix-A sheet into {item_no: {...}}."""
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), data_only=True, read_only=True)
    ws = wb.worksheets[0]
    items, cols, natcol = {}, {}, None
    for row in ws.iter_rows(values_only=True):
        row = list(row)
        heads = [(i, c.strip()) for i, c in enumerate(row) if isinstance(c, str)]
        city_heads = [(i, re.sub(r"\s*\(\d+\)\s*$", "", c)) for i, c in heads
                      if re.search(r"\(\d{2}\)\s*$", c)]
        if city_heads or any(c == "National Average" for _, c in heads):
            cols = dict(city_heads)
            natcol = next((i for i, c in heads if c == "National Average"), None)
            continue
        if not (row and isinstance(row[0], (int, float)) and len(row) > 2
                and isinstance(row[1], str)):
            continue
        no = int(row[0])
        it = items.setdefault(no, {"desc": row[1].strip(), "unit": str(row[2] or "").strip(),
                                   "cities": {}})
        for i, city in cols.items():
            mn, av, mx = (num(row[i + k]) if i + k < len(row) else None for k in range(3))
            if av:  # 0 means not collected in that city
                it["cities"][city] = {"min": mn, "avg": av, "max": mx}
        if natcol is not None:
            g = lambda k: num(row[natcol + k]) if natcol + k < len(row) else None
            it["national"] = g(1)
            it["prev_week"] = g(3)
            it["last_year"] = g(4)
            it["chg_week_pct"] = g(5)
            it["chg_year_pct"] = g(6)
    return items


def collect_spi(prev):
    """Returns (week_date, parsed_items, history_points). Falls back to prev."""
    hist = load_json(HISTORY, {})
    try:
        if OFFLINE:
            raise RuntimeError("offline")
        weeks = spi_week_list(8 if not hist else 2)
        latest = None
        for week, url in reversed(weeks):  # oldest first so history is ordered
            cache_file = CACHE / f"spi_{week}.json"
            parsed = load_json(cache_file, None)
            if parsed is None:
                log("SPI download", week)
                parsed = parse_annex(get(url, timeout=180).content)
                if len(parsed) < 40:
                    raise RuntimeError(f"SPI parse looks wrong ({len(parsed)} rows)")
                save_json(cache_file, {str(k): v for k, v in parsed.items()})
                parsed = {str(k): v for k, v in parsed.items()}
            add_history(hist, week, parsed)
            latest = (week, parsed)
        save_json(HISTORY, hist)
        for old in sorted(CACHE.glob("spi_*.json"))[:-4]:  # history.json keeps the trend
            old.unlink()
        if latest:
            log("SPI ok", latest[0], len(latest[1]), "rows")
            return latest[0], latest[1], hist
    except Exception as e:
        log("SPI failed, keeping last data:", e)
    # fallback: newest cached week
    cached = sorted(CACHE.glob("spi_*.json"))
    if cached:
        week = cached[-1].stem[4:]
        return week, load_json(cached[-1], {}), hist
    return None, {}, hist


def add_history(hist, week, parsed):
    for no, it in parsed.items():
        key = it["desc"]
        h = hist.setdefault(key, {})
        point = {"n": it.get("national")}
        for city, v in it["cities"].items():
            point[city] = v["avg"]
        h[week] = point
        for old in sorted(h)[:-26]:  # keep about six months
            del h[old]


# ---------------------------------------------------------------- 2. Fuel

def collect_fuel(prev_fuel):
    manual = load_json(FUEL_MANUAL, {})
    fuel = dict(prev_fuel or {})
    if not OFFLINE:
        try:
            t = get("https://www.gari.pk/petrol-prices-in-pakistan/", timeout=60).text
            t = htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)))
            i = t.find("Fuel Type New Price")
            block = t[i:i + 2500] if i >= 0 else t
            found = {}
            for key, label in (("petrol", "Petrol Super Price"),
                               ("diesel", "High Speed Diesel Price")):
                m = re.search(re.escape(label) + r"[^0-9]{0,80}?([\d.]+)\s*Rs\./Ltr", block)
                if m and 150 <= float(m.group(1)) <= 700:
                    found[key] = float(m.group(1))
            today = datetime.now(PKT).strftime("%Y-%m-%d")
            for k, v in found.items():
                old = fuel.get(k, {})
                changed = old.get("price") != v
                fuel[k] = {"price": v, "unit": "litre", "source": "OGRA rate via gari.pk",
                           "checked": today,
                           "since": today if changed else old.get("since", today)}
            log("Fuel ok", found)
        except Exception as e:
            log("Fuel failed, keeping last data:", e)
    # manual file wins when it is newer (edit it on GitHub in 30 seconds)
    for k, v in manual.items():
        if k.startswith("_") or not isinstance(v, dict) or "price" not in v:
            continue
        if v.get("date", "") >= fuel.get(k, {}).get("checked", ""):
            fuel[k] = {"price": float(v["price"]), "unit": "litre",
                       "source": v.get("source", "OGRA notification"),
                       "checked": v["date"], "since": v["date"]}
    return fuel


# ---------------------------------------------------------------- 3. Stores

def is_food(p):
    ptype = (p.get("product_type") or "").strip().lower()
    tags = {t.strip().lower() for t in p.get("tags", [])}
    if ptype in STORE_FOOD_TYPES:
        return True
    if ptype:  # typed as something else, e.g. makeup
        return False
    return bool(tags & STORE_FOOD_TAGS)


def store_category(p):
    ptype = (p.get("product_type") or "").lower()
    tags = {t.strip().lower() for t in p.get("tags", [])}
    alltext = ptype + " " + " ".join(tags)
    if "vegetables" in tags or "vegetable" in tags:
        return "Vegetables"
    if "fruits" in tags or "fruit" in tags:
        return "Fruits"
    if "vegetable" in alltext or "fruit" in alltext:
        return "Vegetables"
    if any(w in alltext for w in ("mutton", "beef", "chicken", "meat")):
        return "Meat"
    if any(w in alltext for w in ("dairy", "eggs", "milk")):
        return "Dairy"
    return "Grocery"


def collect_stores(prev_products):
    cfg = load_json(STORES_CFG, [])
    out = []
    for st in cfg:
        if not st.get("enabled", True):
            continue
        name = st["name"]
        try:
            if OFFLINE:
                raise RuntimeError("offline")
            prods = []
            for page in range(1, st.get("max_pages", 40) + 1):
                r = get(f"{st['url'].rstrip('/')}/products.json?limit=250&page={page}", timeout=90)
                batch = r.json().get("products", [])
                if not batch:
                    break
                prods += batch
                time.sleep(1.5)  # be polite
            today = datetime.now(PKT).strftime("%Y-%m-%d")
            n, seen = 0, set()
            for p in prods:
                if not is_food(p):
                    continue
                variants = [v for v in p.get("variants", []) if num(v.get("price"))]
                if not variants:
                    continue
                v = variants[0]
                title = re.sub(r"\s+", " ", p["title"]).strip()
                where = " ".join([title] + p.get("tags", [])).lower()
                city = next((c for c in STORE_CITIES if c.lower() in where), st.get("city", ""))
                key = (title.lower(), num(v["price"]), city)
                if key in seen:
                    continue
                seen.add(key)
                out.append({
                    "store": name, "city": city,
                    "title": title,
                    "variant": "" if v.get("title") == "Default Title" else v.get("title", ""),
                    "price": num(v["price"]),
                    "available": bool(v.get("available", True)),
                    "category": store_category(p),
                    "url": f"{st['url'].rstrip('/')}/products/{p['handle']}",
                    "date": today,
                })
                n += 1
            log("Store ok", name, n, "food products of", len(prods))
        except Exception as e:
            log("Store failed, keeping last data:", name, e)
            out += [x for x in prev_products if x["store"] == name]
    return out


# ---------------------------------------------------------------- build

def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower())


def matches(title, words, skip):
    t = " " + norm(title) + " "
    if not words or any(" " + norm(w).strip() in t for w in skip):
        return False
    return any(re.search(r"\b" + re.escape(norm(w).strip()), t) for w in words)


def build():
    prev = load_json(OUT, {})
    prev_products = load_json(CACHE / "stores.json", [])
    week, spi, hist = collect_spi(prev)
    fuel = collect_fuel(prev.get("fuel", {}))
    products = collect_stores(prev_products)
    save_json(CACHE / "stores.json", products)

    spi_by_desc = {v["desc"]: v for v in spi.values()}
    items, used = [], set()
    for (iid, name, urdu, cat, aliases, spi_rx, words, skip) in ITEMS:
        row = next((v for d, v in spi_by_desc.items() if re.search(spi_rx, d, re.I)), None)
        item = {"id": iid, "name": name, "urdu": urdu, "category": cat, "aliases": aliases}
        if row:
            item["official"] = {
                "source": "Pakistan Bureau of Statistics (weekly SPI)",
                "date": week, "unit": row["unit"], "national": row.get("national"),
                "prev_week": row.get("prev_week"), "last_year": row.get("last_year"),
                "chg_week_pct": row.get("chg_week_pct"), "chg_year_pct": row.get("chg_year_pct"),
                "cities": row["cities"],
            }
            h = hist.get(row["desc"], {})
            item["trend"] = [{"date": d, **h[d]} for d in sorted(h)][-12:]
        if iid in fuel:
            item["daily"] = fuel[iid]
        store_hits = []
        cats = STORE_CATS.get(iid)
        for i, p in enumerate(products):
            if cats and p["category"] not in cats:
                continue
            if matches(p["title"], words, skip):
                store_hits.append(p)
                used.add(i)
        if store_hits:
            item["stores"] = sorted(store_hits, key=lambda p: p["price"])[:15]
        if row or store_hits or iid in fuel:
            items.append(item)

    # store products that no catalog item covers become their own search results
    extra = [p for i, p in enumerate(products) if i not in used]

    result = {
        "app": "Aaj Ka Rate",
        "version": 1,
        "generated_at": datetime.now(PKT).isoformat(timespec="minutes"),
        "spi_week": week,
        "cities": sorted({c for it in spi.values() for c in it["cities"]}),
        "items": items,
        "fuel": fuel,
        "store_products": extra,
    }
    save_json(OUT, result)
    log("Wrote", OUT, len(items), "items,", len(extra), "extra store products")


if __name__ == "__main__":
    build()
