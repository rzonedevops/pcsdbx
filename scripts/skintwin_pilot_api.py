#!/usr/bin/env python3
"""Read-only SkinTwin pilot reference API. No database, optimizer, or remote I/O.

Run locally with PCARE_PILOT_TOKEN set; this is not a production gateway.
The dispatcher can be tested directly without opening a listening socket.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import hmac
import json
import os
import re
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import MappingProxyType
from typing import Callable, Mapping
from urllib.parse import parse_qs, unquote, urlsplit

SCHEMA_VERSION = "1.0.0"
MAX_BODY_BYTES = 64 * 1024
COLLECTIONS = ("suppliers", "categories", "listings", "claims", "evidence",
               "ingredients", "products", "offers", "certificates")
READ_COLLECTIONS = ("categories", "suppliers", "listings", "ingredients", "products",
                    "offers", "certificates", "evidence")
COUNTRIES = frozenset("AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW".split())
# Explicit static ISO 4217 allowlist, not a live registry or exchange-rate service.
CURRENCIES = frozenset("AED AFN ALL AMD AOA ARS AUD AWG AZN BAM BBD BDT BGN BHD BIF BMD BND BOB BOV BRL BSD BTN BWP BYN BZD CAD CDF CHE CHF CHW CLF CLP CNY COP COU CRC CUP CVE CZK DJF DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GNF GTQ GYD HKD HNL HTG HUF IDR ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KPW KRW KWD KYD KZT LAK LBP LKR LRD LSL LYD MAD MDL MGA MKD MMK MNT MOP MRU MUR MVR MWK MXN MXV MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF SAR SBD SCR SDG SEK SGD SHP SLE SOS SRD SSP STN SVC SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH UGX USD USN UYI UYU UYW UZS VED VES VND VUV WST XAF XAG XAU XBA XBB XBC XBD XCD XCG XDR XOF XPD XPF XPT XSU XTS XUA XXX YER ZAR ZMW ZWG".split())
# Non-tender/test/metal/fund codes are intentionally unsuitable procurement currencies.
CURRENCIES = CURRENCIES - frozenset("XAG XAU XBA XBB XBC XBD XDR XPD XPT XSU XTS XUA XXX".split())
ID_RE = re.compile(r"^[^\s/\x00-\x1f\x7f]{1,128}$")
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
DECIMAL_RE = re.compile(r"^(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")


def freeze(value):
    """Recursively detach and freeze JSON objects and arrays."""
    if isinstance(value, dict):
        return MappingProxyType({key: freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(freeze(item) for item in value)
    return value


def thaw(value):
    """Return fresh JSON containers; callers never receive snapshot references."""
    if isinstance(value, Mapping):
        return {key: thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [thaw(item) for item in value]
    return value


def reject_constant(value):
    raise ValueError("Non-finite JSON number")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property")
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw, parse_constant=reject_constant, object_pairs_hook=unique_object)


@dataclass(frozen=True)
class CatalogSnapshot:
    catalog: Mapping
    etag: str

    @classmethod
    def from_mapping(cls, catalog):
        if not isinstance(catalog, dict) or catalog.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("Catalog schema_version must be 1.0.0")
        if not isinstance(catalog.get("dataset_version"), str) or not catalog["dataset_version"]:
            raise ValueError("Catalog dataset_version is required")
        if not isinstance(catalog.get("source_revision"), str) or not catalog["source_revision"]:
            raise ValueError("Catalog source_revision is required")
        if not isinstance(catalog.get("quality_summary"), dict) or not isinstance(catalog.get("documents"), list):
            raise ValueError("Catalog quality_summary and documents are required")
        for collection in COLLECTIONS:
            records = catalog.get(collection)
            if not isinstance(records, list):
                raise ValueError("Catalog collection must be an array: " + collection)
            ids = set()
            for record in records:
                if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not ID_RE.fullmatch(record["id"]):
                    raise ValueError("Catalog records require bounded nonempty string IDs")
                if record["id"] in ids:
                    raise ValueError("Duplicate catalog ID in " + collection)
                ids.add(record["id"])
        digest = hashlib.sha256(catalog["dataset_version"].encode("utf-8")).hexdigest()
        return cls(freeze(catalog), '"' + digest + '"')

    @classmethod
    def from_path(cls, path):
        # The only filesystem access by the API: one startup read, no hot reload.
        return cls.from_mapping(load_json(Path(path).read_bytes()))


@dataclass(frozen=True)
class Response:
    status: int
    headers: Mapping
    body: bytes

    def json(self):
        return json.loads(self.body) if self.body else None


class APIError(Exception):
    def __init__(self, status, code, message, details=None):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message
        self.details = details if details is not None else {}


class PilotAPI:
    """Pure request dispatcher over a single immutable, versioned snapshot."""

    def __init__(self, snapshot: CatalogSnapshot, token=None,
                 today: Callable[[], date] | None = None):
        token = os.environ.get("PCARE_PILOT_TOKEN") if token is None else token
        if not isinstance(token, str) or not token or token.strip() != token or any(ch.isspace() for ch in token):
            raise ValueError("A nonempty PCARE_PILOT_TOKEN is required at startup")
        self.snapshot = snapshot
        self._token = token.encode("utf-8")
        self._today = today or (lambda: datetime.now(timezone.utc).date())

    def authorized(self, headers):
        auth = self._headers(headers).get("authorization", "")
        candidate = auth[7:] if auth.startswith("Bearer ") else ""
        matches = hmac.compare_digest(candidate.encode("utf-8"), self._token)
        return auth.startswith("Bearer ") and matches

    @staticmethod
    def _headers(headers):
        return {str(key).lower(): str(value) for key, value in (headers or {}).items()}

    def _response(self, status, request_id, *, data=None, page=None, error=None, cache=False, extra=None):
        envelope = {"schema_version": SCHEMA_VERSION,
                    "dataset_version": self.snapshot.catalog["dataset_version"],
                    "request_id": request_id}
        if error is not None:
            envelope["errors"] = [{"code": error.code, "message": error.message,
                                   "details": error.details}]
        else:
            envelope.update(data=data, page=page or {"limit": None, "next_cursor": None})
        headers = {"Content-Type": "application/json; charset=utf-8",
                   "Cache-Control": "private, max-age=60" if cache else "no-store",
                   "X-Request-ID": request_id, "X-Content-Type-Options": "nosniff"}
        if cache:
            headers["ETag"] = self.snapshot.etag
        headers.update(extra or {})
        body = b"" if status == 304 else json.dumps(envelope, ensure_ascii=False, allow_nan=False,
                                                     separators=(",", ":")).encode("utf-8")
        return Response(status, MappingProxyType(headers), body)

    def dispatch(self, method, target, headers=None, body=b""):
        request_id = str(uuid.uuid4())
        try:
            return self._dispatch(method.upper(), target, self._headers(headers), body, request_id)
        except APIError as error:
            extra = {"WWW-Authenticate": "Bearer"} if error.status == 401 else None
            if error.status == 405:
                extra = {"Allow": error.details.get("allowed", "GET")}
            return self._response(error.status, request_id, error=error, extra=extra)
        except Exception:
            # Never reflect exception text, paths, supplied bodies, or credentials.
            return self._response(500, request_id, error=APIError(
                500, "INTERNAL_ERROR", "The reference API could not complete this request."))

    def _dispatch(self, method, target, headers, body, request_id):
        if not isinstance(target, str) or len(target) > 8192:
            raise APIError(400, "BAD_REQUEST", "Invalid request target.")
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or parts.fragment:
            raise APIError(400, "BAD_REQUEST", "Only origin-form request targets are accepted.")
        path = parts.path
        if path.startswith("/pilot") and not self.authorized(headers):
            raise APIError(401, "UNAUTHORIZED", "A valid bearer token is required.")
        if path == "/healthz":
            if method != "GET":
                raise APIError(405, "METHOD_NOT_ALLOWED", "This route supports GET only.", {"allowed": "GET"})
            return Response(200, MappingProxyType({"Content-Type": "application/json; charset=utf-8",
                                                   "Cache-Control": "no-store"}), b'{"status":"ok"}')
        prefix = "/pilot/v1/"
        if not path.startswith(prefix):
            raise APIError(404, "NOT_FOUND", "Route not found.")
        suffix = path[len(prefix):]
        collection, separator, entity_id = suffix.partition("/")
        detail = separator and collection in ("suppliers", "listings", "evidence") and entity_id and "/" not in entity_id
        read_route = suffix in ("dataset", "quality", "search") + READ_COLLECTIONS
        recommendation = suffix == "recommendations/query"
        if not (read_route or detail or recommendation):
            if method != "GET":
                raise APIError(405, "METHOD_NOT_ALLOWED", "Mutation routes are not supported.", {"allowed": "GET"})
            raise APIError(404, "NOT_FOUND", "Route not found.")
        allowed = "POST" if recommendation else "GET"
        if method != allowed:
            raise APIError(405, "METHOD_NOT_ALLOWED", "Unsupported method for this route.", {"allowed": allowed})
        query = self._query(parts.query)
        if recommendation:
            self._allow_query(query, set())
            payload = self._recommendation_input(headers, body)
            if "request_id" in payload:
                request_id = payload["request_id"]
            details = self._missing_evidence(payload)
            if details["missing"]:
                error = APIError(422, "INSUFFICIENT_EVIDENCE", "No recommendation can be produced by this read-only pilot.", details)
            else:
                error = APIError(501, "RECOMMENDATION_ENGINE_NOT_IMPLEMENTED",
                                 "Evidence checks passed, but this reference runtime has no recommendation engine.", details)
            return self._response(error.status, request_id, error=error)
        if body:
            raise APIError(400, "BAD_REQUEST", "GET requests must not contain a body.")
        if suffix in ("dataset", "quality"):
            self._allow_query(query, set())
            if suffix == "dataset":
                data = {"source_revision": self.snapshot.catalog["source_revision"],
                        "collections": {name: len(self.snapshot.catalog[name]) for name in COLLECTIONS},
                        "document_count": len(self.snapshot.catalog["documents"])}
            else:
                data = thaw(self.snapshot.catalog["quality_summary"])
            page = None
        elif detail:
            self._allow_query(query, set())
            entity_id = unquote(entity_id)
            match = next((record for record in self.snapshot.catalog[collection] if record["id"] == entity_id), None)
            if match is None:
                raise APIError(404, "NOT_FOUND", "Entity not found.")
            data, page = thaw(match), None
        else:
            common = {"limit", "cursor", "q"}
            filters = {"category_id", "supplier_id", "evidence_status"}
            if suffix == "categories":
                filters = {"category_id"}
            if suffix in ("offers", "search"):
                filters = filters | {"as_of"}
            self._allow_query(query, common | filters)
            as_of = self._date(query.get("as_of", self._today().isoformat()), "as_of")
            if suffix == "search":
                records = []
                for name in COLLECTIONS:
                    for record in self.snapshot.catalog[name]:
                        if name == "offers" and not self._eligible_offer(record, as_of):
                            continue
                        records.append({"id": record["id"], "collection": name,
                                        "record": self._discovery_record(record) if name == "ingredients" else thaw(record)})
                records = self._filter(records, query, search=True)
                records.sort(key=lambda record: (record["id"], record["collection"]))
            else:
                records = list(self.snapshot.catalog[suffix])
                if suffix == "offers":
                    records = [record for record in records if self._eligible_offer(record, as_of)]
                records = self._filter(records, query, collection=suffix)
                records.sort(key=lambda record: record["id"])
                records = [self._discovery_record(record) if suffix == "ingredients" else thaw(record)
                           for record in records]
            data, page = self._paginate(records, query)
        cacheable = not (suffix in ("offers", "search") and "as_of" not in query)
        response = self._response(200, request_id, data=data, page=page, cache=cacheable)
        # Conditional requests are evaluated only after auth, routing, filters and cursors.
        tags = [tag.strip() for tag in headers.get("if-none-match", "").split(",")]
        if cacheable and any(tag == "*" or tag.removeprefix("W/") == self.snapshot.etag for tag in tags):
            return Response(304, response.headers, b"")
        return response

    @staticmethod
    def _query(raw):
        if len(raw) > 4096:
            raise APIError(422, "VALIDATION_ERROR", "Query exceeds the supported length.")
        try:
            parsed = parse_qs(raw, keep_blank_values=True, strict_parsing=True, max_num_fields=16)
        except ValueError:
            raise APIError(422, "VALIDATION_ERROR", "Malformed query parameters.")
        if any(len(values) != 1 for values in parsed.values()):
            raise APIError(422, "VALIDATION_ERROR", "Repeated query parameters are not supported.")
        return {key: values[0] for key, values in parsed.items()}

    @staticmethod
    def _allow_query(query, allowed):
        if set(query) - allowed:
            raise APIError(422, "VALIDATION_ERROR", "Unsupported query parameter.")
        for name in ("category_id", "supplier_id", "evidence_status"):
            if name in query and not ID_RE.fullmatch(query[name]):
                raise APIError(422, "VALIDATION_ERROR", "Invalid filter.", {"field": name})
        if "q" in query and (len(query["q"]) > 256 or any(ord(ch) < 32 for ch in query["q"])):
            raise APIError(422, "VALIDATION_ERROR", "Search text must be bounded printable text.", {"field": "q"})

    def _filter(self, records, query, collection=None, search=False):
        results = []
        for wrapper in records:
            record = wrapper["record"] if search else wrapper
            if "supplier_id" in query:
                supplier = record["id"] if collection == "suppliers" or (search and wrapper["collection"] == "suppliers") else record.get("supplier_id")
                if supplier != query["supplier_id"]:
                    continue
            if "category_id" in query:
                if collection == "categories" or (search and wrapper["collection"] == "categories"):
                    category_matches = record["id"] == query["category_id"]
                elif collection == "suppliers" or (search and wrapper["collection"] == "suppliers"):
                    category_matches = any(item.get("supplier_id") == record["id"] and item.get("category_id") == query["category_id"]
                                           for item in self.snapshot.catalog["listings"])
                else:
                    category_matches = record.get("category_id") == query["category_id"]
                if not category_matches:
                    continue
            if "evidence_status" in query and record.get("evidence_status", "unverified") != query["evidence_status"]:
                continue
            if query.get("q") and query["q"].casefold() not in json.dumps(thaw(record), ensure_ascii=False).casefold():
                continue
            results.append(wrapper)
        return results

    @staticmethod
    def _discovery_record(record):
        result = thaw(record)
        result.setdefault("evidence_status", "unverified")
        result.setdefault("evidence", [])
        result["discovery_only"] = True
        result["suitability_assessed"] = False
        return result

    def _paginate(self, records, query):
        text = query.get("limit", "25")
        if not re.fullmatch(r"[0-9]{1,3}", text) or not 1 <= int(text) <= 100:
            raise APIError(422, "VALIDATION_ERROR", "limit must be an integer from 1 through 100.", {"field": "limit"})
        limit, offset = int(text), 0
        if "cursor" in query:
            cursor = query["cursor"]
            try:
                if not cursor or len(cursor) > 2048 or not re.fullmatch(r"[A-Za-z0-9_-]+", cursor):
                    raise ValueError()
                raw = base64.b64decode(cursor + "=" * (-len(cursor) % 4), altchars=b"-_", validate=True)
                value = load_json(raw)
                if not isinstance(value, dict) or set(value) != {"dataset_version", "offset"}:
                    raise ValueError()
                if type(value["offset"]) is not int or value["offset"] < 0 or not isinstance(value["dataset_version"], str):
                    raise ValueError()
                offset = value["offset"]
            except (ValueError, UnicodeError, binascii.Error):
                raise APIError(422, "INVALID_CURSOR", "Cursor is malformed.")
            if value["dataset_version"] != self.snapshot.catalog["dataset_version"]:
                raise APIError(409, "SNAPSHOT_MISMATCH", "Cursor belongs to a different dataset snapshot.")
        next_offset = offset + limit
        cursor = None
        if next_offset < len(records):
            cursor = self.encode_cursor(self.snapshot.catalog["dataset_version"], next_offset)
        return records[offset:next_offset], {"limit": limit, "next_cursor": cursor}

    @staticmethod
    def encode_cursor(dataset_version, offset):
        raw = json.dumps({"dataset_version": dataset_version, "offset": offset}, separators=(",", ":")).encode()
        return base64.urlsafe_b64encode(raw).decode().rstrip("=")

    @staticmethod
    def _date(value, field):
        try:
            if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError()
            return date.fromisoformat(value)
        except ValueError:
            raise APIError(422, "VALIDATION_ERROR", "Expected a valid YYYY-MM-DD date.", {"field": field})

    def _eligible_offer(self, record, as_of):
        if record.get("evidence_status") != "verified":
            return False
        try:
            expiry = self._date(record.get("valid_until"), "valid_until")
            start = self._date(record["valid_from"], "valid_from") if "valid_from" in record else date.min
        except APIError:
            return False
        return start <= as_of <= expiry

    def _recommendation_input(self, headers, body):
        if len(body) > MAX_BODY_BYTES:
            raise APIError(413, "PAYLOAD_TOO_LARGE", "JSON body exceeds 64 KiB.")
        content_type = headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise APIError(415, "UNSUPPORTED_MEDIA_TYPE", "Content-Type must be application/json.")
        try:
            payload = load_json(body.decode("utf-8"))
        except (ValueError, UnicodeError, RecursionError):
            raise APIError(400, "MALFORMED_JSON", "Body must be a valid UTF-8 JSON object.")
        if not isinstance(payload, dict):
            raise APIError(422, "VALIDATION_ERROR", "Body must be a JSON object.")
        required = {"ingredient_ids", "quantity", "destination_country", "currency", "as_of", "required_certifications"}
        if not required <= set(payload) or set(payload) - required - {"request_id", "max_lead_time_days"}:
            raise APIError(422, "VALIDATION_ERROR", "Required fields are missing or unknown fields are present.")
        if "request_id" in payload and (not isinstance(payload["request_id"], str) or not REQUEST_ID_RE.fullmatch(payload["request_id"])):
            raise APIError(422, "VALIDATION_ERROR", "Invalid request_id.", {"field": "request_id"})
        ids = payload["ingredient_ids"]
        if not isinstance(ids, list) or not 1 <= len(ids) <= 100 or any(not isinstance(item, str) or not ID_RE.fullmatch(item) for item in ids) or len(set(ids)) != len(ids):
            raise APIError(422, "VALIDATION_ERROR", "ingredient_ids must contain 1 through 100 unique IDs.", {"field": "ingredient_ids"})
        quantity = payload["quantity"]
        if not isinstance(quantity, dict) or set(quantity) != {"value", "unit"} or quantity["unit"] != "kg":
            raise APIError(422, "VALIDATION_ERROR", "quantity must have value and unit kg.", {"field": "quantity"})
        value = quantity["value"]
        if not isinstance(value, str) or len(value) > 64 or not DECIMAL_RE.fullmatch(value) or Decimal(value) <= 0:
            raise APIError(422, "VALIDATION_ERROR", "quantity.value must be a positive decimal string.", {"field": "quantity.value"})
        for field, allowed in (("destination_country", COUNTRIES), ("currency", CURRENCIES)):
            if not isinstance(payload[field], str) or payload[field] not in allowed:
                raise APIError(422, "VALIDATION_ERROR", "Unsupported or invalid uppercase ISO code.", {"field": field})
        self._date(payload["as_of"], "as_of")
        certifications = payload["required_certifications"]
        if not isinstance(certifications, list) or len(certifications) > 25 or any(not isinstance(item, str) or not ID_RE.fullmatch(item) for item in certifications) or len(set(certifications)) != len(certifications):
            raise APIError(422, "VALIDATION_ERROR", "required_certifications must contain at most 25 unique identifiers.", {"field": "required_certifications"})
        lead = payload.get("max_lead_time_days")
        if lead is not None and (type(lead) is not int or not 0 <= lead <= 36500):
            raise APIError(422, "VALIDATION_ERROR", "max_lead_time_days must be null or an integer from 0 through 36500.", {"field": "max_lead_time_days"})
        return payload

    def _missing_evidence(self, payload):
        as_of = self._date(payload["as_of"], "as_of")
        known = {record["id"] for record in self.snapshot.catalog["ingredients"]}
        verified = {record["id"] for record in self.snapshot.catalog["ingredients"]
                    if record.get("evidence_status") == "verified" and (record.get("evidence") or record.get("evidence_ids"))}
        missing = []
        unknown = [item for item in payload["ingredient_ids"] if item not in known]
        if unknown:
            missing.append({"code": "UNKNOWN_INGREDIENT_ID", "ingredient_ids": unknown})
        if not verified:
            missing.append({"code": "NO_VERIFIED_INGREDIENTS", "message": "No verified ingredient identities with evidence are available."})
        unavailable = [item for item in payload["ingredient_ids"] if item not in verified]
        if unavailable:
            missing.append({"code": "INGREDIENT_IDENTITY_UNVERIFIED", "ingredient_ids": unavailable})
        products = {record["id"]: record for record in self.snapshot.catalog["products"]
                    if record.get("evidence_status") == "verified" and (record.get("evidence") or record.get("evidence_ids"))}
        eligible = [record for record in self.snapshot.catalog["offers"] if self._eligible_offer(record, as_of)]
        for ingredient_id in payload["ingredient_ids"]:
            mapped = {product_id for product_id, product in products.items()
                      if ingredient_id in product.get("ingredient_ids", ())}
            if not mapped:
                missing.append({"code": "NO_VERIFIED_TRADE_PRODUCT", "ingredient_id": ingredient_id})
            if not any(record.get("product_id") in mapped and record.get("supplier_id")
                       and record.get("supply_route_id") for record in eligible):
                missing.append({"code": "NO_VERIFIED_CURRENT_OFFER", "ingredient_id": ingredient_id})
        certificates = []
        for record in self.snapshot.catalog["certificates"]:
            try:
                if record.get("evidence_status") == "verified" and self._date(record.get("valid_until"), "valid_until") >= as_of:
                    certificates.append(record)
            except APIError:
                pass
        if not certificates:
            missing.append({"code": "NO_VERIFIED_CURRENT_CERTIFICATES", "message": "Certificate coverage cannot be established."})
        for certification in payload["required_certifications"]:
            if not any(record.get("certification_id") == certification for record in certificates):
                missing.append({"code": "REQUIRED_CERTIFICATION_UNVERIFIED", "certification_id": certification})
        return {"missing": missing, "as_of": payload["as_of"], "recommendation_generated": False,
                "procurement_advice": False, "clinical_advice": False}


def handler_for(api):
    """HTTP adapter with deliberately disabled URL/header/body/exception logging."""
    class Handler(BaseHTTPRequestHandler):
        server_version = "SkinTwinPilotReference"
        sys_version = ""

        def log_message(self, format, *args):
            pass

        def send_error(self, code, message=None, explain=None):
            # BaseHTTPRequestHandler parse/unsupported-method failures use JSON too.
            if code == 501:
                self._write(api.dispatch(self.command, self.path, dict(self.headers.items())))
                return
            status = 405 if code == 501 else (413 if code == 413 else 400)
            error = APIError(status, "METHOD_NOT_ALLOWED" if status == 405 else "BAD_REQUEST",
                             "Unsupported method." if status == 405 else "Invalid HTTP request.")
            self._write(api._response(status, str(uuid.uuid4()), error=error))

        def _write(self, response):
            self.send_response(response.status)
            for key, value in response.headers.items():
                self.send_header(key, value)
            self.send_header("Content-Length", str(len(response.body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            if self.command != "HEAD" and response.body:
                self.wfile.write(response.body)

        def _handle(self):
            headers = dict(self.headers.items())
            body = b""
            lengths = self.headers.get_all("Content-Length", [])
            if self.headers.get("Transfer-Encoding") or len(lengths) > 1:
                self._write(api._response(400, str(uuid.uuid4()), error=APIError(
                    400, "BAD_REQUEST", "Ambiguous or chunked request framing is unsupported.")))
                return
            try:
                length = int(lengths[0]) if lengths else 0
                if length < 0:
                    raise ValueError()
            except ValueError:
                self._write(api._response(400, str(uuid.uuid4()), error=APIError(
                    400, "BAD_REQUEST", "Invalid Content-Length.")))
                return
            if self.command == "POST" and urlsplit(self.path).path == "/pilot/v1/recommendations/query" and api.authorized(headers):
                if length > MAX_BODY_BYTES:
                    self._write(api._response(413, str(uuid.uuid4()), error=APIError(
                        413, "PAYLOAD_TOO_LARGE", "JSON body exceeds 64 KiB.")))
                    return
                body = self.rfile.read(length)
                if len(body) != length:
                    self._write(api._response(400, str(uuid.uuid4()), error=APIError(
                        400, "BAD_REQUEST", "Incomplete request body.")))
                    return
            elif self.command == "GET" and length and (not self.path.startswith("/pilot") or api.authorized(headers)):
                self._write(api._response(400, str(uuid.uuid4()), error=APIError(
                    400, "BAD_REQUEST", "GET requests must not contain a body.")))
                return
            self._write(api.dispatch(self.command, self.path, headers, body))

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD = do_TRACE = do_CONNECT = _handle

    return Handler


class QuietHTTPServer(HTTPServer):
    def handle_error(self, request, client_address):
        # Socket failures must not emit potentially sensitive request tracebacks.
        pass


def create_server(api, host="127.0.0.1", port=8765):
    if host != "127.0.0.1":
        raise ValueError("Reference runtime only permits loopback binding (127.0.0.1)")
    server = QuietHTTPServer((host, port), handler_for(api))
    server.timeout = 10
    # Bound socket reads; this is not a replacement for production gateway limits.
    original_get_request = server.get_request

    def get_request():
        connection, address = original_get_request()
        connection.settimeout(10)
        return connection, address

    server.get_request = get_request
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path(__file__).resolve().parents[1] / "data/cognitive/catalog.json")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)
    token = os.environ.get("PCARE_PILOT_TOKEN")
    if not token:
        parser.error("PCARE_PILOT_TOKEN is required; do not pass credentials on the command line")
    try:
        api = PilotAPI(CatalogSnapshot.from_path(args.catalog), token=token)
        server = create_server(api, args.host, args.port)
    except (OSError, ValueError):
        parser.error("Cannot initialize pilot: check token, immutable catalog, loopback host, and port")
    print("SkinTwin read-only reference pilot listening on 127.0.0.1:" + str(server.server_port), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
