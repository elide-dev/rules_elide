"""Check that each JavaBuilder action emits only its own JNI headers."""

from zipfile import ZipFile

for target, entries in (
    ("direct", {"jni_Direct.h": b"Java_jni_Direct_answer"}),
    ("archived", {"jni_Archived.h": b"Java_jni_Archived_create"}),
    ("plain", {}),
):
    with ZipFile(f"bazel-bin/libnative_{target}-native-header.jar") as jar:
        if jar.namelist() != list(entries):
            raise SystemExit(f"Wrong JNI headers for {target}: {jar.namelist()}")
        for path, symbol in entries.items():
            if symbol not in jar.read(path):
                raise SystemExit(f"Missing {symbol!r} in {path}")
