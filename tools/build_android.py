"""Run the Ren'Py Android build with bounded retries for Windows sharing locks."""
import argparse
import os
from pathlib import Path
import runpy
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from configure_android_reminders import check, configure, resolve_sdk  # noqa: E402

REQUIRED_JAVA = 21


def java_major(java_home):
    """Versión mayor declarada por el JDK en $JAVA_HOME/release, si existe."""
    release = Path(java_home) / "release"
    if not release.exists():
        return None
    for line in release.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("JAVA_VERSION="):
            value = line.split("=", 1)[1].strip().strip('"').split("-")[0].split(".")[0]
            return int(value) if value.isdigit() else None
    return None


def check_java_home():
    """RAPT usa JAVA_HOME antes que PATH; un JDK viejo falla en silencio."""
    home = os.environ.get("JAVA_HOME")
    if not home:
        return
    major = java_major(home)
    if major is not None and major < REQUIRED_JAVA:
        raise SystemExit(
            "JAVA_HOME apunta a JDK %d y Ren'Py exige %d. JAVA_HOME tiene prioridad"
            " sobre el java del PATH.\nPara este comando solo:\n"
            '  $env:JAVA_HOME = "C:\\Program Files\\Java\\jdk-21"'
            % (major, REQUIRED_JAVA))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, help="ruta del SDK de Ren'Py (o define RENPY_SDK)")
    args = parser.parse_args()
    sdk = resolve_sdk(args.sdk)
    check_java_home()
    # Sin este paso Gradle no compila android/native y el APK sale sin avisos.
    configure(sdk)
    if check(sdk) != 0:
        raise SystemExit("El APK saldría sin recordatorios; se cancela la compilación.")
    # Solo reintentar la eliminación que el SDK ya realiza en su carpeta temporal.
    # No ocultar otros errores ni ampliar las rutas que puede borrar el compilador.
    temporary = (sdk / "tmp").resolve()
    original_rmdir = os.rmdir

    def retry_rmdir(path, *positional, **keyword):
        resolved = Path(path).resolve()
        for attempt in range(41):
            try:
                return original_rmdir(path, *positional, **keyword)
            except OSError as error:
                if (getattr(error, "winerror", None) != 32 or attempt == 40
                        or not resolved.is_relative_to(temporary)):
                    raise
                time.sleep(0.05)

    os.rmdir = retry_rmdir
    sys.path.insert(0, str(sdk))
    sys.argv = [str(sdk / "renpy.py"), str(sdk / "launcher"), "android_build",
                str(ROOT), "--destination", str(ROOT / "dist")]
    try:
        runpy.run_path(str(sdk / "renpy.py"), run_name="__main__")
    finally:
        os.rmdir = original_rmdir


if __name__ == "__main__":
    main()
