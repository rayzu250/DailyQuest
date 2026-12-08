"""Install the package-scoped native extension in Ren'Py 8.5.3 RAPT templates.

Run again after moving the project or updating the SDK. --remove restores the
original templates only if no one has edited them since installation.
--check only reports whether the templates are configured.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEGIN = "{# DAILYQUEST_REMINDERS_BEGIN #}"
END = "{# DAILYQUEST_REMINDERS_END #}"

# (plantilla, ancla, comprobación de --check)
SPECS = (
    ("app-AndroidManifest.xml", "  </application>", "ReminderReceiver"),
    ("app-build.gradle", '    compileSdkVersion = "android-36"', "sourceSets"),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def resolve_sdk(explicit=None):
    """SDK por --sdk o por RENPY_SDK; error claro si no se puede usar."""
    value = explicit or os.environ.get("RENPY_SDK")
    if not value:
        raise SystemExit(
            "Indica el SDK de Ren'Py con --sdk o define la variable RENPY_SDK.")
    sdk = Path(value).expanduser().resolve()
    if not (sdk / "rapt" / "templates").is_dir():
        raise SystemExit("No parece un SDK de Ren'Py (falta rapt/templates): " + str(sdk))
    return sdk


def package_name():
    package = json.loads((ROOT / "android.json").read_text(encoding="utf-8-sig"))["package"]
    if not package or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._" for c in package):
        raise ValueError("Invalid Android package")
    return package


def fragments(package):
    native = (ROOT / "android/native").as_posix().replace("'", "\\'")
    manifest = '''
    <receiver android:name="com.dailyquest.reminders.ReminderReceiver" android:exported="false">
      <intent-filter>
        <action android:name="android.intent.action.BOOT_COMPLETED" />
        <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
        <action android:name="android.intent.action.TIME_SET" />
        <action android:name="android.intent.action.TIMEZONE_CHANGED" />
        <action android:name="android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED" />
      </intent-filter>
    </receiver>
    <activity android:name="com.dailyquest.reminders.ReminderOpenActivity"
        android:exported="false" android:excludeFromRecents="true"
        android:theme="@android:style/Theme.NoDisplay" />
'''
    gradle = "\n    sourceSets { main { java.srcDir '%s/src'; res.srcDir '%s/res' } }\n" % (native, native)
    return {"app-AndroidManifest.xml": manifest, "app-build.gradle": gradle}


def configure(sdk, remove=False):
    package = package_name()
    fragments_by_name = fragments(package)
    plans = []
    for name, anchor, _ in SPECS:
        path = sdk / "rapt/templates" / name
        if not path.exists():
            raise SystemExit("Falta la plantilla: " + str(path))
        backup = path.with_name(name + ".dailyquest-original")
        checksum = path.with_name(name + ".dailyquest-sha256")
        current = path.read_bytes()
        if backup.exists():
            known = checksum.read_text().strip() if checksum.exists() else ""
            if digest(current) == known:
                original = backup.read_bytes()
            elif remove:
                raise RuntimeError(
                    "Template changed externally; nothing to restore: " + str(path))
            elif BEGIN in current.decode("utf-8"):
                raise RuntimeError(
                    "Template changed externally; review before replacing: " + str(path))
            else:
                # Un SDK nuevo reemplazó la plantilla: esta es el original nuevo.
                original = current
        else:
            original = current
        source = original.decode("utf-8")
        if BEGIN in source or source.count(anchor) != 1:
            raise RuntimeError("Unrecognized SDK template: " + str(path))
        block = (BEGIN + "\n{% if config.package == '" + package + "' %}\n"
                 + fragments_by_name[name] + "{% endif %}\n" + END + "\n")
        updated = original if remove else source.replace(anchor, block + anchor).encode("utf-8")
        plans.append((path, backup, checksum, original, updated))
    for path, backup, checksum, original, updated in plans:
        if not remove:
            backup.write_bytes(original)
        path.write_bytes(updated)
        if remove:
            backup.unlink(missing_ok=True)
            checksum.unlink(missing_ok=True)
        else:
            checksum.write_text(digest(updated))
        print(("Restored: " if remove else "Configured: ") + str(path))


def check(sdk):
    """Devuelve 0 si las plantillas están listas para compilar con recordatorios."""
    package = package_name()
    problems = []
    for name, _, marker in SPECS:
        path = sdk / "rapt/templates" / name
        checksum = path.with_name(name + ".dailyquest-sha256")
        if not path.exists():
            problems.append("falta " + name)
            continue
        source = path.read_text(encoding="utf-8")
        if BEGIN not in source or END not in source:
            problems.append(name + ": sin bloque de recordatorios")
            continue
        if "config.package == '" + package + "'" not in source:
            problems.append(name + ": el bloque no es para " + package)
        if marker not in source:
            problems.append(name + ": falta " + marker)
        if not checksum.exists():
            problems.append(name + ": falta la huella de la instalación")
        elif digest(path.read_bytes()) != checksum.read_text().strip():
            problems.append(name + ": cambió después de instalar")
    if problems:
        for problem in problems:
            print("FALLA " + problem)
        print("Corrige con: python tools/configure_android_reminders.py --sdk <SDK>")
        return 1
    print("OK: plantillas configuradas para " + package)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, help="ruta del SDK de Ren'Py (o define RENPY_SDK)")
    parser.add_argument("--check", action="store_true", help="solo verifica, no escribe")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    if args.check and args.remove:
        parser.error("--check y --remove no se pueden usar juntos")
    sdk = resolve_sdk(args.sdk)
    if args.check:
        sys.exit(check(sdk))
    configure(sdk, args.remove)
