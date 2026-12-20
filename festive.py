"""Festive theme hooks (Christmas until 31 Dec 2026, New Year on 1 Jan 2027 until 9 PM India time). Dates, wording and slides live in js/festive.js; look in css/festive.css.
After 1 Jan 2027 9 PM it switches itself off. It can be removed any time: see the note at the top of js/festive.js."""
import hashlib, os

_D = os.path.dirname(os.path.abspath(__file__))


def _v(p):
    return hashlib.md5(open(os.path.join(_D, p), "rb").read()).hexdigest()[:8]


def head():
    return f'<link rel="stylesheet" href="/css/festive.css?v={_v("css/festive.css")}"><script src="/js/festive.js?v={_v("js/festive.js")}"></script>'


def call(fn):
    return f"<script>window.TRTT_FESTIVE&&TRTT_FESTIVE.{fn}()</script>"
