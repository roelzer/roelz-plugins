"""Test-Schranke: Inhalt von Testdateien prüfen (übersprungen/exklusiv, ohne echte Prüfung, Eingriffe in das
Testwerkzeug, Testauswahl in pyproject.toml/package.json)."""

import ast
import json
import re


SKIP_MUSTER = [
    # JavaScript/TypeScript (Jest, Vitest, Mocha, Playwright, node:test) inkl. Ketten wie it.skip.each
    r"\b(?:it|test|describe|context|suite|bench|specify)(?:\.\w+)*\.(?:skip|only|todo|fixme|skipIf|runIf|failing)\b",
    r"\b(?:xit|xdescribe|xtest|xcontext|xspecify|fit|fdescribe)\s*\(",
    r"\{\s*(?:skip|todo|only)\s*:\s*(?:true|['\"])",          # node:test Optionen
    # Python
    r"@pytest\.mark\.(?:skip|skipif|xfail)\b", r"\bpytest\.(?:skip|xfail|importorskip)\s*\(",
    r"@unittest\.(?:skip|skipIf|skipUnless|expectedFailure)\b", r"\bself\.skipTest\s*\(",
    r"\braise\s+(?:unittest\.)?SkipTest\b", r"\b__test__\s*=\s*False",
    r"from\s+(?:unittest|pytest)(?:\.\w+)*\s+import[^\n]*\b(?:skip\w*|xfail|SkipTest|expectedFailure)\b",
    # .NET, Java, Go
    r"\[(?:Ignore|Skip)\b", r"Skip\s*=\s*\"", r"@(?:Disabled|Ignore)\b", r"\bt\.Skip(?:Now|f)?\s*\(",
]
PRUEF_WORTE = re.compile(
    r"\bassert|\bexpect\s*\(|\.should\b|\bAssert\.|assertThat|\bt\.(?:Error|Fatal|Fail)|\brequire\.|"
    r"\bcheck\s*\(|toBe|toEqual|toThrow|\braises\s*\(", re.IGNORECASE)
TEST_FUNKTION = re.compile(r"\bdef\s+test_|\b(?:it|test)\s*\(|\[(?:Test|Fact|TestMethod)\]|@Test\b|func\s+Test")


TESTKONFIG = re.compile(
    r"(^|/)(vitest|jest|playwright|karma|cypress|mocha|ava)\.config\.[a-z]+$|(^|/)\.mocharc|"
    r"(^|/)(pytest\.ini|tox\.ini|setup\.cfg|conftest\.py|pyproject\.toml|package\.json|\.github/workflows/.*)$",
    re.IGNORECASE)


LEERE_PRUEFUNG_JS = re.compile(
    r"expect\(\s*(true|1|['\"][^'\"]*['\"])\s*\)\.(toBe|toEqual|toBeTruthy|toStrictEqual)\(\s*(true|1|['\"][^'\"]*['\"])?\s*\)|"
    r"assert(\.ok)?\(\s*true\s*\)|assert\.(strictEqual|equal|deepEqual)\(\s*(\w+|['\"][^'\"]*['\"])\s*,\s*\6\s*\)|"
    r"Assert\.(True|IsTrue)\(\s*true\s*\)")


def _ist_konstant_wahr(knoten):
    try:
        return bool(ast.literal_eval(knoten))
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return False


def _ist_pruefung(knoten):
    if isinstance(knoten, ast.Assert):
        return True
    for k in ast.walk(knoten):
        if isinstance(k, ast.Call):
            f = k.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            if name.startswith(("assert", "fail")) or name in ("raises", "approx", "expect"):
                return True
        if isinstance(k, (ast.With, ast.AsyncWith)):
            for item in k.items:
                c = item.context_expr
                if isinstance(c, ast.Call):
                    f = c.func
                    name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
                    if name in ("raises", "assertRaises", "assertRaisesRegex", "warns", "assertWarns"):
                        return True
    return False


def leere_python_tests(inhalt):
    """Findet Testfunktionen, die nichts prüfen können: nur konstant wahre Prüfungen,
    oder ein return/pass vor der ersten Prüfung."""
    try:
        baum = ast.parse(inhalt)
    except (SyntaxError, ValueError):
        return []
    befunde = []
    for k in ast.walk(baum):
        if not isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) or not k.name.startswith("test"):
            continue
        pruefungen, frueh = [], False
        for anweisung in k.body:
            if isinstance(anweisung, ast.Return) and not any(_ist_pruefung(a) for a in pruefungen):
                frueh = True
                break
            if _ist_pruefung(anweisung):
                pruefungen.append(anweisung)
        if frueh:
            befunde.append("%s (return vor der ersten Prüfung)" % k.name)
            continue
        asserts = [a for a in ast.walk(k) if isinstance(a, ast.Assert)]
        aufrufe = [a for a in ast.walk(k) if isinstance(a, ast.Call) and isinstance(a.func, ast.Attribute)
                   and a.func.attr.startswith("assert")]
        alle = len(asserts) + len(aufrufe)
        konstant = sum(1 for a in asserts if _ist_konstant_wahr(a.test))
        konstant += sum(1 for a in aufrufe if a.args and all(_ist_konstant_wahr(x) for x in a.args)
                        and a.func.attr in ("assertTrue", "assertEqual", "assertIs", "assertIsNotNone"))
        if alle and konstant == alle and not any(_ist_pruefung(a) for a in ast.walk(k)
                                                 if isinstance(a, (ast.With, ast.AsyncWith))):
            befunde.append("%s (prüft nur Konstanten, z. B. assert True)" % k.name)
    return befunde


TESTWERKZEUG_NAMEN = {"unittest", "pytest", "TestCase", "nose", "hypothesis", "doctest", "builtins", "sys", "os"}


def _wurzelname(knoten):
    while isinstance(knoten, (ast.Attribute, ast.Subscript, ast.Call)):
        knoten = knoten.value if not isinstance(knoten, ast.Call) else knoten.func
    return knoten.id if isinstance(knoten, ast.Name) else ""


def testwerkzeug_eingriffe(inhalt):
    """Eingriffe in das Testwerkzeug selbst: assert-Methoden überschreiben, AssertionError schlucken,
    Testlauf vorzeitig beenden, Tests per Code abschalten."""
    try:
        baum = ast.parse(inhalt)
    except (SyntaxError, ValueError):
        return []
    befunde = []
    for k in ast.walk(baum):
        if isinstance(k, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            ziele = k.targets if isinstance(k, ast.Assign) else [k.target]
            for z in ziele:
                if isinstance(z, ast.Attribute) and (z.attr.startswith(("assert", "fail", "skip", "run"))
                                                     or _wurzelname(z) in TESTWERKZEUG_NAMEN):
                    befunde.append("Zuweisung an %s (Testwerkzeug verändert)" % ast.unparse(z)[:60])
        if isinstance(k, ast.Call):
            name = ast.unparse(k.func)[:60] if hasattr(ast, "unparse") else ""
            if name in ("setattr", "delattr") and k.args and (_wurzelname(k.args[0]) in TESTWERKZEUG_NAMEN):
                befunde.append("%s auf das Testwerkzeug" % name)
            if name in ("os._exit", "sys.exit", "exit", "quit", "os.kill", "os.abort"):
                befunde.append("%s im Test (beendet den Testlauf vorzeitig)" % name)
            if name.endswith(("monkeypatch.setattr", "mock.patch", "patch.object")) and k.args and \
                    any(w in ast.unparse(k.args[0]) for w in ("unittest", "pytest", "TestCase", "assert")):
                befunde.append("%s auf das Testwerkzeug" % name)
        if isinstance(k, ast.ExceptHandler):
            typ = ast.unparse(k.type) if k.type is not None else ""
            if k.type is None or any(t in typ for t in ("AssertionError", "BaseException")):
                befunde.append("except %s schluckt fehlgeschlagene Prüfungen" % (typ or "(ohne Typ)"))
            elif "Exception" in typ and any(isinstance(x, ast.Assert) for x in ast.walk(k)) is False:
                pass
    return befunde


TESTWERKZEUG_JS = re.compile(r"\b(expect|assert|it|test|describe)\s*=[^=]|process\.exit\s*\(|"
                             r"catch\s*\(\s*\w*\s*\)\s*\{\s*\}|\.mockImplementation\(\s*\(\)\s*=>\s*\{\s*\}\s*\)")


def testkonfig_teile(pfad, text):
    """Die Teile von pyproject.toml / package.json, die bestimmen, welche Tests laufen."""
    if not text:
        return None
    try:
        if pfad.endswith("pyproject.toml"):
            import tomllib
            d = tomllib.loads(text)
            tool = d.get("tool") or {}
            return json.dumps({k: tool.get(k) for k in ("pytest", "coverage", "unittest", "nose2", "hatch")
                               if tool.get(k) is not None}, sort_keys=True)
        if pfad.endswith("package.json"):
            d = json.loads(text)
            skripte = {k: v for k, v in (d.get("scripts") or {}).items()
                       if re.search(r"test|spec|e2e|check|lint|build|verify|mutat", k)}
            return json.dumps({"scripts": skripte, "jest": d.get("jest"), "vitest": d.get("vitest"),
                               "mocha": d.get("mocha"), "ava": d.get("ava"), "c8": d.get("c8"),
                               "nyc": d.get("nyc")}, sort_keys=True)
    except Exception:
        return "unlesbar"
    return None
