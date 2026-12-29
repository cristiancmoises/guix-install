"""CLI entrypoint; installation is deliberately interactive."""

import argparse
import getpass
import json
import logging
import os
import shutil
import stat
import sys
import tempfile
from dataclasses import asdict

from . import __version__, core, kernels
from .branding import terminal_logo
from .i18n import tr, translated_plan


def parser():
    result = argparse.ArgumentParser(
        description="GNU Guix Installer — GUI and terminal wizard"
    )
    result.add_argument("--version", action="version", version=__version__)
    result.add_argument(
        "command",
        nargs="?",
        default="wizard",
        choices=["wizard", "gui", "doctor", "disks", "plan", "install"],
    )
    result.add_argument("--theme", choices=["dark", "light"], default="dark")
    result.add_argument("--lang", choices=["en", "pt-BR"], default="en")
    result.add_argument("--mode", choices=["manager", "system"], default="manager")
    for field in ["disk", "hostname", "username", "timezone", "locale", "keyboard"]:
        result.add_argument("--" + field, default=getattr(core.Options(), field))
    result.add_argument(
        "--desktop",
        choices=[
            "gnome",
            "xfce",
            "minimal",
            "kde",
            "sway",
            "xmonad-xlibre",
            "river-xmonad",
        ],
        default="gnome",
    )
    result.add_argument(
        "--terminal",
        action="append",
        choices=["wezterm", "kitty", "foot", "alacritty"],
        default=None,
        help="terminal to install (repeatable; default: wezterm)",
    )
    result.add_argument(
        "--default-terminal",
        choices=["wezterm", "kitty", "foot", "alacritty"],
        default=None,
        help="default terminal among the selected ones",
    )
    result.add_argument(
        "--browser",
        action="append",
        choices=["torbrowser", "librewolf", "chromium", "zen-browser"],
        default=None,
        help="browser to install (repeatable)",
    )
    result.add_argument(
        "--default-browser",
        choices=["torbrowser", "librewolf", "chromium", "zen-browser"],
        default=None,
        help="default browser among the selected ones",
    )
    result.add_argument(
        "--kernel",
        choices=["linux-libre", "linux", "zen", "securityops"],
        default="linux-libre",
        help="kernel to install (latest stable by default; Zen requires a matching upstream patch release)",
    )
    result.add_argument(
        "--kernel-version",
        default="",
        help="explicit kernel.org version (e.g. 7.3.4); empty means the newest stable",
    )
    result.add_argument(
        "--kernel-config",
        default="",
        help="defconfig file applied to the selected kernel (securityops defaults to the bundled hardened config)",
    )
    result.add_argument(
        "--channel",
        action="append",
        default=[],
        help="optional channel to install (repeatable)",
    )
    result.add_argument(
        "--nonguix",
        action="store_true",
        help="compatibility alias for --kernel linux",
    )
    result.add_argument(
        "--json",
        action="store_true",
        help="machine-readable plan, inventory or prerequisites",
    )
    result.add_argument("--hold", action="store_true", help=argparse.SUPPRESS)
    return result


def option_args(options):
    args = []
    for field, value in asdict(options).items():
        flag = "--" + field.replace("_", "-")
        if field == "channels":
            for name in value:
                args.extend(["--channel", name])
        elif field in {"terminals", "browsers"}:
            for name in value:
                args.extend(["--" + field[:-1], name])
        elif isinstance(value, bool):
            if value:
                args.append(flag)
        elif value:
            args.extend([flag, value])
    return args


def show_plan(options, language, json_output=False, theme="dark"):
    steps = translated_plan(options, language, core.make_plan(options))
    gold = (
        "\033[38;5;220m" if sys.stdout.isatty() and "NO_COLOR" not in os.environ else ""
    )
    orange = "\033[38;5;208m" if gold else ""
    white = ("\033[30;47m" if theme == "light" else "\033[97;40m") if gold else ""
    reset = "\033[0m" if gold else ""
    if json_output:
        print(
            json.dumps(
                {"options": asdict(options), "steps": steps, "executed": False},
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print("\n" + gold + terminal_logo() + reset)
        print("\n  " + gold + "GNU GUIX INSTALLER  /  " + __version__ + reset)
        print("  " + tr("subtitle", language))
        print("\n  " + orange + tr("plan", language) + reset + "\n")
        for number, step in enumerate(steps, 1):
            print(f"  {gold}{number:02d}{reset}  {white}{step}{reset}")
        print()


def choose_options(options, language):
    print("\n" + terminal_logo() + "\nGNU GUIX INSTALLER\n" + tr("subtitle", language))
    print("1. " + tr("manager", language) + "\n2. " + tr("system", language))
    default_mode = "2" if options.mode == "system" else "1"
    choice = input(f"[1/2] ({default_mode}): ").strip() or default_mode
    if choice not in {"1", "2"}:
        raise core.InstallError("Choose 1 or 2.")
    options.mode = "manager" if choice == "1" else "system"
    if options.mode == "system":
        for entry in core.inventory():
            if entry["type"] == "disk":
                print(f"  {entry['name']:20} {int(entry['size']) / 1024**3:7.1f} GiB")
        for field in [
            "disk",
            "hostname",
            "username",
            "timezone",
            "locale",
            "keyboard",
        ]:
            default = getattr(options, field)
            value = input(f"{tr(field, language)} ({default}): ").strip()
            if value:
                setattr(options, field, value)
        options.desktop = (
            input(
                tr("desktop", language)
                + " [minimal, gnome, xfce, kde, sway, xmonad-xlibre, "
                f"river-xmonad] ({options.desktop}): "
            ).strip()
            or options.desktop
        )
        terminal_answer = input(
            tr("terminals", language)
            + " [wezterm, kitty, foot, alacritty] "
            + "("
            + ",".join(options.terminals)
            + "): "
        ).strip()
        if terminal_answer:
            terminals = tuple(
                name.strip()
                for name in terminal_answer.replace(" ", ",").split(",")
                if name.strip()
            )
            if terminals:
                options.terminals = tuple(dict.fromkeys(terminals))
        if options.default_terminal not in options.terminals:
            options.default_terminal = options.terminals[0]
        if len(options.terminals) > 1:
            options.default_terminal = (
                input(
                    tr("default_terminal", language)
                    + " ["
                    + ", ".join(options.terminals)
                    + f"] ({options.default_terminal}): "
                ).strip()
                or options.default_terminal
            )
        browser_answer = input(
            tr("browsers", language)
            + " [torbrowser, librewolf, chromium, zen-browser] ("
            + (",".join(options.browsers) or "none") + "; - clears): "
        ).strip()
        if browser_answer == "-":
            options.browsers = ()
            options.default_browser = ""
        elif browser_answer:
            browsers = tuple(
                name.strip()
                for name in browser_answer.replace(" ", ",").split(",")
                if name.strip()
            )
            if browsers:
                options.browsers = tuple(dict.fromkeys(browsers))
                options.default_browser = options.browsers[0]
                if len(options.browsers) > 1:
                    options.default_browser = (
                        input(
                            tr("default_browser", language)
                            + " ["
                            + ", ".join(options.browsers)
                            + f"] ({options.default_browser}): "
                        ).strip()
                        or options.default_browser
                    )
            else:
                options.browsers = ()
                options.default_browser = ""
        print("\n" + tr("kernel", language) + ":")
        print("  1. " + tr("kernel_linux_libre", language))
        print("  2. " + tr("kernel_linux", language))
        print("  3. " + tr("kernel_zen", language))
        print("  4. " + tr("kernel_securityops", language))
        default_kernel = str(core.KERNEL_CHOICES.index(options.kernel) + 1)
        kernel = input(f"[1/2/3/4] ({default_kernel}): ").strip() or default_kernel
        options.kernel = {
            "1": "linux-libre",
            "2": "linux",
            "3": "zen",
            "4": "securityops",
        }.get(kernel)
        if not options.kernel:
            raise core.InstallError("Choose 1, 2, 3 or 4.")
        options.kernel_version = input(
            tr("kernel_version", language) + " ["
            + (options.kernel_version or tr("latest", language)) + "]: "
        ).strip() or options.kernel_version
        config = input(tr("kernel_config", language) + f" ({options.kernel_config}; - clears): ").strip()
        options.kernel_config = "" if config == "-" else config or options.kernel_config
        selected = []
        print("\n" + tr("channels_help", language))
        for name in core.channels_catalog.OPTIONAL_NAMES:
            channel = core.channels_catalog.CHANNELS[name]
            default_channel = "Y/n" if name in options.channels else "y/N"
            answer = (
                input(f"[{name}] {channel.description[language == 'pt-BR']} [{default_channel}]: ")
                .strip()
                .lower()
            ) or ("y" if name in options.channels else "n")
            if answer in {"y", "yes", "s", "sim"}:
                selected.append(name)
        options.channels = tuple(selected)
    return options


def elevate(options, language, theme, hold=False):
    if os.geteuid() == 0:
        return
    # GNU Guix exposes the privileged sudo wrapper separately from the
    # non-setuid profile binary. Do not change sudo authentication policy.
    sudo = None
    for candidate in ("/run/setuid-programs/sudo", "/run/privileged/bin/sudo"):
        try:
            metadata = os.stat(candidate)
        except OSError:
            continue
        if (stat.S_ISREG(metadata.st_mode) and metadata.st_uid == 0
                and metadata.st_mode & stat.S_ISUID
                and not metadata.st_mode & 0o022
                and os.access(candidate, os.X_OK)):
            sudo = candidate
            break
    sudo = sudo or shutil.which("sudo")
    if not sudo:
        raise core.InstallError(
            "sudo is required. Run this command as root in a terminal."
        )
    # A real file entrypoint avoids relying on sudo preserving PYTHONPATH.
    launcher = str(core.ROOT / "run.py")
    os.execv(
        sudo,
        [
            sudo,
            "--",
            sys.executable,
            launcher,
            "install",
            "--lang",
            language,
            "--theme",
            theme,
            *(["--hold"] if hold else []),
            *option_args(options),
        ],
    )


def install(options, language, theme="dark", hold=False):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise core.InstallError(
            "Installation requires an interactive terminal; run plan for unattended inspection."
        )
    core.validate_options(options)
    elevate(options, language, theme, hold)
    os.umask(0o022)
    log_fd, log_path = tempfile.mkstemp(
        prefix="guix-install-", suffix=".log", dir="/var/log"
    )
    os.close(log_fd)
    logging.basicConfig(
        filename=log_path, level=logging.INFO, format="%(asctime)s %(message)s"
    )
    print("Command status log: " + log_path)
    lock = core.exclusive_lock()
    try:
        show_plan(options, language, theme=theme)
        if options.mode == "manager":
            if input(tr("continue", language)).strip() != "INSTALL":
                raise core.InstallError(tr("cancelled", language))
            core.install_manager()
        else:
            # Fail early on disk protection before requesting a password or erase consent.
            expected_identity = core.inspect_target(options.disk)
            phrase = input(tr("confirm", language) + f" (ERASE {options.disk}): ")
            if phrase != f"ERASE {options.disk}":
                raise core.InstallError(tr("cancelled", language))
            password = getpass.getpass(tr("password", language))
            repeated = getpass.getpass(tr("repeat", language))
            if (
                password != repeated
                or len(password) < 12
                or any(ord(ch) < 32 or ord(ch) == 127 for ch in password)
            ):
                raise core.InstallError(tr("password_error", language))
            verifier = core.run(
                ["openssl", "passwd", "-6", "-stdin"],
                capture=True,
                input_text=password + "\n",
            )
            password = repeated = ""
            core.install_system(options, phrase, verifier, expected_identity)
        print(tr("done", language))
    finally:
        os.close(lock)


def main(argv=None):
    args = parser().parse_args(argv)
    options = core.Options()
    for field in asdict(options):
        if field in {"channels", "terminals", "browsers"}:
            continue
        if hasattr(args, field):
            setattr(options, field, getattr(args, field))
    options.terminals = tuple(args.terminal) if args.terminal else ("wezterm",)
    options.browsers = tuple(args.browser) if args.browser else ()
    if args.default_terminal:
        options.default_terminal = args.default_terminal
    elif options.default_terminal not in options.terminals:
        options.default_terminal = options.terminals[0]
    if args.default_browser:
        options.default_browser = args.default_browser
    elif options.default_browser not in options.browsers:
        options.default_browser = options.browsers[0] if options.browsers else ""
    options.channels = tuple(args.channel or ())
    if args.nonguix and options.kernel == "linux-libre":
        options.kernel = "linux"
    status = 0
    try:
        if args.command == "gui":
            from .gui import launch

            launch(options, args.lang, args.theme)
        elif args.command == "doctor":
            findings = core.doctor(options.mode)
            print(
                json.dumps(dict(findings), indent=2)
                if args.json
                else "\n".join(
                    f"{'OK     ' if ok else 'MISSING'}  {name}" for name, ok in findings
                )
            )
            status = int(not all(ok for _, ok in findings))
        elif args.command == "disks":
            entries = core.inventory()
            if args.json:
                print(json.dumps(entries, indent=2))
            else:
                for node in core.flatten(entries):
                    if node["type"] == "disk":
                        print(
                            f"{node['name']:22} {int(node['size']) / 1024**3:8.1f} GiB  ro={node['ro']}"
                        )
        elif args.command == "plan":
            show_plan(options, args.lang, args.json, args.theme)
        else:
            if args.command == "wizard":
                if not sys.stdin.isatty():
                    raise core.InstallError(
                        "Wizard requires a terminal. Use plan or gui."
                    )
                options = choose_options(options, args.lang)
            install(options, args.lang, args.theme, args.hold)
    except (
        core.InstallError,
        kernels.KernelError,
        OSError,
        ValueError,
        KeyError,
    ) as exc:
        print(tr("error", args.lang) + ": " + str(exc), file=sys.stderr)
        status = 1
    except (KeyboardInterrupt, EOFError):
        print("\n" + tr("interrupted", args.lang), file=sys.stderr)
        status = 130
    if args.hold and sys.stdin.isatty():
        input("\nEnter / Return...")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
