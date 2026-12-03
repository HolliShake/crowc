import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TINYCC_SOURCE = ROOT / "third_party" / "tinycc"
TINYCC_RUNTIME = ROOT / "third_party" / "tinycc-runtime"
RELEASE_DIR = ROOT / "release"


class PackageError(RuntimeError):
    pass


def run(command: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    process = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
    )
    if process.returncode != 0:
        raise PackageError(
            f"command failed with exit status {process.returncode}: "
            f"{subprocess.list2cmdline(command)}"
        )


def find_executable(name: str) -> str | None:
    return shutil.which(name)


def check_pyinstaller() -> str:
    pyinstaller = find_executable("pyinstaller")
    if pyinstaller is not None:
        return pyinstaller
    if importlib.util.find_spec("PyInstaller") is not None:
        return sys.executable
    raise PackageError(
        "PyInstaller is not installed. Install it with "
        "'python3 -m pip install pyinstaller'"
    )


def resolve_compiler(cli_compiler: str | None) -> str:
    compiler = cli_compiler or os.environ.get("CC") or "gcc"
    resolved = find_executable(compiler)
    if resolved is None:
        raise PackageError(
            f"C compiler '{compiler}' was not found in PATH"
        )
    return resolved


def platform_library_name() -> str:
    if sys.platform.startswith("win"):
        return "libtcc.dll"
    if sys.platform == "darwin":
        return "libtcc.dylib"
    return "libtcc.so"


def build_tinycc(compiler: str) -> tuple[Path, Path]:
    if not TINYCC_SOURCE.is_dir():
        raise PackageError(
            f"TinyCC submodule source is missing: {TINYCC_SOURCE}"
        )

    TINYCC_RUNTIME.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["CC"] = compiler
    build_dir = ROOT / "build" / "tinycc"
    build_dir.mkdir(parents=True, exist_ok=True)

    configure = TINYCC_SOURCE / "configure"
    configure_command = [
        str(configure),
        "--disable-static",
        f"--source-path={TINYCC_SOURCE}",
    ]
    if sys.platform.startswith("win"):
        configure_command.extend(["--config-mingw32=yes"])

    run(
        configure_command,
        cwd=build_dir,
        env={
            **env,
            "TOP": str(TINYCC_SOURCE),
            "TOPSRC": str(TINYCC_SOURCE),
        },
    )

    make = find_executable("make")
    if make is None:
        raise PackageError("make was not found in PATH")
    run([make, "-j2"], cwd=build_dir, env=env)

    library_name = platform_library_name()
    library = build_dir / library_name
    if not library.is_file():
        candidates = sorted(TINYCC_SOURCE.glob(library_name))
        if candidates:
            library = candidates[0]
        else:
            raise PackageError(
                f"TinyCC shared library was not produced: {library_name}"
            )

    runtime_library = TINYCC_RUNTIME / library_name
    shutil.copy2(library, runtime_library)

    support_library = build_dir / "libtcc1.a"
    if support_library.is_file():
        shutil.copy2(
            support_library,
            TINYCC_RUNTIME / "libtcc1.a",
        )

    runtime_include = TINYCC_RUNTIME / "include"
    runtime_include.mkdir(parents=True, exist_ok=True)
    source_include = TINYCC_SOURCE / "include"
    if source_include.is_dir():
        for include_file in source_include.iterdir():
            if include_file.is_file():
                shutil.copy2(
                    include_file,
                    runtime_include / include_file.name,
                )

    return runtime_library, TINYCC_RUNTIME


def build_pyinstaller(
    python: str,
    icon: Path,
    dist_dir: Path,
) -> Path:
    if not icon.is_file():
        raise PackageError(f"application icon is missing: {icon}")

    work_dir = ROOT / "build" / "pyinstaller"
    work_dir.mkdir(parents=True, exist_ok=True)
    dist_dir.mkdir(parents=True, exist_ok=True)

    command = [python]
    if Path(python).name.lower().startswith("pyinstaller"):
        command.extend([
            "--clean",
            "--noconfirm",
        ])
    else:
        command.extend([
            "-m",
            "PyInstaller",
            "--clean",
            "--noconfirm",
        ])
    command.extend(
        [
            "--onefile",
            "--name",
            "crowc",
            "--icon",
            str(icon),
            "--distpath",
            str(dist_dir),
            "--workpath",
            str(work_dir),
            "--specpath",
            str(ROOT / "build"),
            str(ROOT / "main.py"),
        ]
    )
    run(command, cwd=ROOT)

    executable_name = "crowc.exe" if sys.platform.startswith("win") else "crowc"
    executable = dist_dir / executable_name
    if not executable.is_file():
        raise PackageError(
            f"PyInstaller did not produce expected executable: {executable}"
        )
    return executable


def copy_directory(source: Path, destination: Path) -> None:
    if not source.is_dir():
        raise PackageError(f"required directory is missing: {source}")
    shutil.copytree(
        source,
        destination,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )


def assemble_release(executable: Path, runtime_library: Path) -> Path:
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)

    release_executable = RELEASE_DIR / executable.name
    shutil.copy2(executable, release_executable)

    runtime_dir = RELEASE_DIR / "third_party" / "tinycc-runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(runtime_library, runtime_dir / runtime_library.name)

    source_include = TINYCC_RUNTIME / "include"
    if source_include.is_dir():
        copy_directory(
            source_include,
            runtime_dir / "include",
        )
    support_library = TINYCC_RUNTIME / "libtcc1.a"
    if support_library.is_file():
        shutil.copy2(
            support_library,
            runtime_dir / "libtcc1.a",
        )

    copy_directory(ROOT / "core", RELEASE_DIR / "core")
    copy_directory(ROOT / "tests", RELEASE_DIR / "tests")

    return RELEASE_DIR


def cleanup_package_artifacts() -> None:
    for directory in (
        ROOT / "build" / "tinycc",
        ROOT / "build" / "pyinstaller",
    ):
        if directory.exists():
            shutil.rmtree(directory)

    spec_file = ROOT / "build" / "crowc.spec"
    if spec_file.exists():
        spec_file.unlink()

    executable_name = "crowc.exe" if sys.platform.startswith("win") else "crowc"
    dist_executable = ROOT / "dist" / executable_name
    if dist_executable.exists():
        dist_executable.unlink()

    for directory in (ROOT / "build", ROOT / "dist"):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="package.py",
        description="Build CROWC and assemble the release bundle.",
    )
    parser.add_argument(
        "--compiler",
        metavar="PATH",
        help="C compiler override (default: gcc)",
    )
    parser.add_argument(
        "--skip-tinycc",
        action="store_true",
        help="use an existing TinyCC runtime build",
    )
    parser.add_argument(
        "--skip-pyinstaller",
        action="store_true",
        help="skip the PyInstaller executable build",
    )
    return parser


def main() -> int:
    args = create_argument_parser().parse_args()

    try:
        compiler = resolve_compiler(args.compiler)
        print("[1/3] Checking dependencies")
        print(f"  C compiler: {compiler}")

        python = check_pyinstaller()
        print(f"  PyInstaller: {python}")

        if args.skip_tinycc:
            library_name = platform_library_name()
            runtime_library = TINYCC_RUNTIME / library_name
            if not runtime_library.is_file():
                raise PackageError(
                    f"existing TinyCC runtime library is missing: {runtime_library}"
                )
        else:
            print("[2/3] Building TinyCC")
            runtime_library, _ = build_tinycc(compiler)

        dist_dir = ROOT / "dist"
        if args.skip_pyinstaller:
            executables = (
                list(dist_dir.glob("crowc.exe"))
                if sys.platform.startswith("win")
                else list(dist_dir.glob("crowc"))
            )
            if not executables:
                raise PackageError(
                    "PyInstaller output is missing; remove --skip-pyinstaller "
                    "or build it first"
                )
            executable = executables[0]
        else:
            print("[3/3] Building CROWC and assembling release")
            executable = build_pyinstaller(
                python,
                ROOT / "assets" / "crow.ico",
                dist_dir,
            )

        release = assemble_release(executable, runtime_library)
        cleanup_package_artifacts()
        print(f"release: {release}")
        return 0
    except (PackageError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())