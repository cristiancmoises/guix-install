# GNU Guix Installer

**One launcher. A native GUI and a terminal wizard. Your choice of Guix alongside Linux or a complete Guix System.**

[Português (Brasil)](README.pt-BR.md) · [Security and limitations](SECURITY.md)

![Native GUI with the default black, gold and orange theme](docs/screenshots/gui-en.png)

The optional Security Ops integration modules retain their AGPL-3.0-or-later notices and [license text](LICENSE-AGPL-3.0). The standalone installer retains its existing GPL license.

## What changed in 0.5.7

The authenticated channel catalogue now contains Guix, Nonguix and SecurityOps. SecurityOps requires Nonguix; a Guix-only Linux-libre installation remains available. Retired channels are refused. The distribution release remains subject to its own end-to-end qualification.

## What changed in 0.5.6

The installer protects read-only optical boot media, selects the trusted Guix sudo wrapper, prefers Konsole on KDE, preserves terminal defaults, and prevents duplicate installation terminals. The optional Security Ops live adapter contains guarded COW and pinned-profile integration; it requires the matching distribution release provider. Desktop r19 completed installation and first boot. The Secure Boot/Windows alongside end-to-end test is still pending.

## What changed in 0.5.5

This update applies selected browser and terminal defaults to new user homes, makes River startup executable, and retries a second HTTPS mirror when manager release downloads fail. Release signatures remain mandatory.

The system installer now offers four kernels. By default, the three non-free choices
track the newest stable release from kernel.org (resolved at plan time and
pinned by SHA-256 in the generated configuration, 7.3.4 at this release):

| Kernel | Base | Source | Extra |
|---|---|---|---|
| **linux-libre** | GNU Guix default | pinned by the Guix channel | none |
| **linux** | Nonguix broad driver config | newest kernel.org stable | proprietary firmware |
| **zen** | Nonguix + upstream Zen patches | newest kernel.org stable with a matching Zen release | proprietary firmware |
| **securityops** | Nonguix + the maintainer's `/etc/securityops.defconfig` | newest kernel.org stable | hardened `kernel-arguments` |

The SecurityOps choice uses the maintainer's Linux kernel configuration and hardened boot arguments. Every kernel accepts an optional `--kernel-config` file. Zen applies the corresponding upstream patchset, 7.3.4 at this release-zen2, verified by SHA-256. A missing Zen release produces an error instead of substituting mainline Linux. `--kernel-version 7.3` pins an exact release; blank means
newest stable. Optional channels from the maintainer's authenticated
`channels.guix` (Nonguix and Security Ops) are selectable in the GUI, the wizard and `--channel`, each
with a short description. Dependencies close automatically; XLibre ships
inside the Security Ops channel.

Desktops now cover KDE Plasma, Sway, XMonad on XLibre and River + XMonad on
Wayland, alongside GNOME, XFCE and minimal. Terminals are multi-select from
Wezterm, Kitty, Foot and Alacritty with one chosen as the default. Generated
preferences cover GNOME, XFCE, KDE and XMonad, as well as Sway and River
keybindings. Foot requires Wayland and cannot be the default for the X11-only
XFCE and XMonad/XLibre profiles; it can still be installed as an additional
terminal. Browsers are also multi-select
(Tor Browser, LibreWolf, Chromium, Zen Browser) with one default; they come
from the authenticated Security Ops channel, which is added automatically.
The chosen browser handles web links and HTML files. These preferences are
created for new user homes during system installation.

Windows users can download the build artifacts of this repository
(`GuixInstall.exe` and `GuixInstall.msi`, built by CI on windows-latest):
the program downloads the GNU Guix image and writes it to a USB disk under a
volume lock, so a Windows machine can be migrated to Guix System.

## What changed in 0.3.0

The GUI and terminal now include the official GNU Guix mark, attributed to Luis Felipe López Acevedo under CC BY-SA 4.0. The GUI uses a bundled transparent image and window icon; the CLI uses an ASCII adaptation of the same silhouette and a wordmark on narrow terminals. No runtime image package or logo download is needed. See [artwork provenance and license](assets/README.md).

This update fixes unknown read-only disk state, rechecks partition layout and mount identity before access/cleanup, bounds inventory queries, and replaces full dead-store enumeration with a daemon handshake. Read-only GUI queries run in the background and discard stale results after settings change. The bootstrap verifies up to four concurrent downloads and tries its next mirror on transport timeouts; any integrity failure still stops execution.


## Start with one command

Run as your ordinary user in a terminal on GNU/Linux:

```sh
bash -o pipefail -c 'curl --proto "=https" --tlsv1.2 -fsSL https://raw.githubusercontent.com/cristiancmoises/guix-install/main/bootstrap.sh | bash'
```

The launcher opens the GUI when Python Tk and a display are available, otherwise the terminal wizard. It downloads a commit-pinned source set with up to four concurrent requests and verifies every runtime file against embedded SHA-256 checksums. It keeps those sources in a private temporary directory so an installation terminal can continue after the GUI closes. Remove that printed directory only after all installation terminals have closed.

To explicitly select the terminal wizard:

```sh
bash -o pipefail -c 'curl --proto "=https" --tlsv1.2 -fsSL https://raw.githubusercontent.com/cristiancmoises/guix-install/main/bootstrap.sh | bash -s -- wizard'
```

A downloaded launcher is executable code: inspect `bootstrap.sh` first if you need to audit it. HTTPS protects the initial download; the embedded hashes protect its pinned payload, not a compromised launcher or hosting account. The launcher never installs distribution dependencies automatically.

## Install a native package

Prebuilt packages for 0.5.5 are attached to the release page on GitHub,
Codeberg and
[git.securityops.com.br](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5),
alongside the Windows `GuixInstall.exe` and `GuixInstall.msi`. On the
Security Ops host all six formats are available together in
[`guix-install-0.5.5-all-platforms.tar.xz`](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5), with original filenames
and SHA-256 checksums.

Debian, Ubuntu and derivatives:

```sh
sudo apt install ./guix-install_0.5.5-1_all.deb
```

Fedora, RHEL, openSUSE and other RPM distributions:

```sh
sudo dnf install ./guix-install-0.5.5-1.noarch.rpm
```

Arch Linux and derivatives (build from the `packaging/arch` PKGBUILD):

```sh
cd packaging/arch
makepkg -si
```

Any other distribution: extract the portable tarball and add its `bin`
directory to your `PATH`:

```sh
tar -xzf guix-install-0.5.5-linux-x86_64.tar.gz
export PATH="$PWD/guix-install-0.5.5-linux-x86_64/bin:$PATH"
guix-install gui
```

Every package installs the same runtime: the `guix-install` command opens the
GUI when Python Tk and a display are available, otherwise the terminal
wizard. As with the one-line launcher, the packages never install
distribution dependencies automatically; they require Python 3.10+ and
recommend tk, sudo, curl, wget, gnupg and xz.

## Choose what to install

| Mode | What changes | Requirements |
|---|---|---|
| **Guix package manager** — default | Adds Guix to the current distribution through the bundled official interactive installer. Creates its store, accounts, daemon and shell integration; asks about official substitutes. No partitioning. | GNU/Linux, Python 3.10+, Bash, wget, GnuPG, xz, standard account utilities; sudo/root for installation. Supported architectures and init systems follow the bundled upstream installer. |
| **Guix System** | **Erases one explicitly selected disk**, creates a GPT/FAT ESP/ext4 system, and runs authenticated `guix time-machine … system init`. | x86_64, UEFI, Secure Boot explicitly disabled, separate disk ≥32 GiB, network, an already working Guix daemon, partitioning/filesystem utilities. |

This release is an installation candidate. Complete installation and independent first boot passed in a disposable x86-64 UEFI VM using Linux-libre, minimal mode and Foot, including administrator login, sudo, locked root and DHCP. Native Linux packages and Windows EXE/MSI passed their installation/runtime CI checks. Other hardware, desktop combinations and custom-kernel builds/boots remain unqualified. Package-manager installation follows upstream compatibility checks.

For Guix System, first install the package manager if your live environment does not include it, then launch again and choose System. The tool refuses the running system's disk, mounted descendants, active swap, and device-mapper/RAID/LVM holders. Unknown root media or Secure Boot state is a refusal. Keep backups and use a separate disk. There is no `--yes` or `--force` bypass.

The authenticated, pinned Guix environment is prepared before partitioning.
Bootstrap, channel or store-space failures at this stage leave the target disk
untouched. Live environments need enough writable store/cache space; a small
RAM-backed filesystem may need additional preparation before System mode.

Initial system scope: unencrypted x86_64 UEFI with GNOME, XFCE, KDE Plasma,
Sway, XMonad (XLibre), River + XMonad (Wayland) or a minimal system;
Linux-libre by default. The `linux`, `zen` and `securityops` kernels are
explicit opt-ins through authenticated pinned channels. They resolve the newest kernel.org stable release by default, or an explicitly selected version; `zen` applies the matching SHA-256-pinned upstream Zen patchset (7.3.4 at this release-zen2). A missing matching Zen release is reported instead of substituting mainline Linux.
Resolving the latest version requires network access; offline users must select an explicit supported version.
The bundled SecurityOps profile passes Linux 7.3.4 Kconfig generation and Guix configuration verification. Full custom-kernel compilation and boot remain unqualified. Custom defconfigs must retain the boot, filesystem and hardware support needed by the selected system.

Every kernel accepts an optional `--kernel-config` defconfig, so users can
apply their own kernel configuration to Linux-libre, Linux, Zen or
SecurityOps. BIOS boot, ARM system installation, automatic dual-boot
resizing, RAID/LVM targets, encryption and disk recovery are outside this
release. A removable whole disk is allowed if it passes the same checks;
loop devices are refused. Minimal mode provides wired DHCP, not a Wi-Fi
setup wizard.

## GUI and CLI

From a checkout:

```sh
git clone https://codeberg.org/berkeley/guix-install.git
cd guix-install
./installer.sh                      # GUI when available; otherwise wizard
./installer.sh gui                  # native desktop wizard
./installer.sh wizard --lang pt-BR  # terminal wizard in Portuguese
./installer.sh doctor               # package-manager prerequisites
./installer.sh doctor --mode system
./installer.sh disks
./installer.sh plan --mode system --disk /dev/example --username alice
./installer.sh plan --mode system --disk /dev/example --kernel securityops \
    --channel securityops --channel nonguix
./installer.sh plan --kernel linux --kernel-version 7.3.4
./installer.sh plan --kernel zen --kernel-config ./my-zen.defconfig
./installer.sh plan --desktop sway --terminal kitty --terminal foot \
    --default-terminal foot --browser librewolf --default-browser librewolf
./installer.sh plan --json          # machine-readable; no installation commands
./installer.sh gui --theme light
```

`/dev/example` is a placeholder, never a suggested device. Use **Refresh disks** to inspect real disks and **Review installation** before continuing. For system settings, select System first. The GUI opens a terminal for sudo, private password entry, the exact `ERASE /dev/…` phrase and live progress. The GUI itself stays unprivileged. Supported terminal launchers: xterm, GNOME Terminal, Konsole, XFCE Terminal and MATE Terminal, WezTerm, Kitty, Foot and Alacritty.

The default theme is **black, white text, golden yellow and orange**, inspired by Guix colors. Select **Light** for a white background and black text. The CLI accepts `--theme dark|light`, colors interactive plan output, and respects `NO_COLOR`; JSON and redirected output stay plain. English is the default; use the language selector or `--lang pt-BR`. The bundled upstream installer's own prompts and low-level system errors may remain English.

### Windows: migrate to Guix System from Windows

CI builds `GuixInstall.exe` (PyInstaller one-file) and `GuixInstall.msi`
(WiX) on windows-latest. The CI-built artifacts are attached to the
[v0.5.5 release](https://github.com/cristiancmoises/guix-install/releases/tag/v0.5.5)
(mirrors: [Codeberg](https://codeberg.org/berkeley/guix-install/releases/tag/v0.5.5),
[git.securityops.com.br](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5)).
Run as Administrator:

```bat
GuixInstall.exe list                      # inspect disks
GuixInstall.exe image --disk 2 --verify   # download GNU Guix, write disk 2, verify
GuixInstall.exe image --disk 2 --image D:\guix.iso
GuixInstall.exe doctor
```

The image writer refuses boot/system, unknown, read-only, offline and undersized
disks, locks each target volume, and asks you to type the disk number before writing.
Reboot from the USB disk and the official Guix installer takes over. The
default image is the GNU Guix system installer from `ftp.gnu.org`. Its SHA-256
is pinned from the release image verified with GNU Guix OpenPGP release key
`A28BF40C3E551372662D14F741AAE7DCCA3D8351`. Custom URLs require `--sha256`
from a trusted publisher source. Downloads must match before writing; disk
read-back verification is always enabled by the Windows CLI. Local `--image`
files are chosen and trusted by the user.
If the GNU FTP server is unavailable, the default download retries a GNU mirror
and still requires the identical pinned checksum.

The GUI needs Python's actual Tk extension, usually `python3-tk` on Debian/Ubuntu or `python3-tkinter` on Fedora. Check with `python3 -c 'import tkinter'`. On Guix, include Python's `tk` output in your environment. CLI planning and the terminal wizard do not need Tk. Use Tab/Shift+Tab, Space and Enter; Ctrl+Enter reviews the plan. Content scrolls in smaller windows. Linux Tk screen-reader support depends on the desktop/toolkit; full accessibility certification is not claimed.

![CLI system installation plan; no writes performed](docs/screenshots/cli-en.png)

<details>
<summary>Light theme</summary>

![GUI with white background and black text](docs/screenshots/gui-light-en.png)

</details>

These are captures of the real application. The CLI screenshot shows a plan for a fictional disk; none shows a completed installation.

## Safety and recovery

The system installer snapshots disk identity before consent, including kernel disk sequence, major/minor number, size and hardware identifiers, then rechecks before destructive commands. It uses a root-owned exclusive lock. These checks narrow races; they cannot defend against a malicious root process or concurrent privileged disk-management tools. Do not run other partitioning tools during installation.

Before erasing a disk, the system installer prepares the authenticated pinned Guix environment and asks Guix to lower the planned configuration. This can download or build prerequisites and consume space in the host Guix store. A successful preflight does not prove that the subsequent build or boot will succeed.

Administrator passwords are entered privately in the terminal, passed to OpenSSL through standard input, and never placed in arguments or command logs. The salted SHA-512 verifier is written atomically only to the target's mode-0600 `/etc/shadow` after Guix init succeeds. The declarative configuration keeps accounts locked and does not put the verifier in the store; Guix account activation preserves the protected entry on first boot. Root remains locked. No SSH service or automatic reboot is added.

Command names and exit statuses are retained in a root-readable `/var/log/guix-install-*.log`; live subprocess output stays in the terminal. If a step fails, stop and inspect the log and disk. Only mounts created by that run are unmounted. A failed unmount preserves the recovery directory; cleanup never recursively removes a target filesystem. Partition changes cannot be undone by the tool. `install.sh` now forwards to the new launcher; it no longer rewrites an existing `/mnt/etc/config.scm`.

## Provenance and validation

The installer carries forward **specific safeguards**, not the full Security Ops OS distribution: fail-closed target checks, swap/holder protection, disk identity rechecks, private state, authenticated pinned channels, explicit firmware choice and no automatic reboot. It does not copy the ISO's package set, hardening claims, custom substitute keys or build gate status.

The bundled installer is based on [GNU Guix commit 94bbecec](https://codeberg.org/guix/guix/src/commit/94bbecec92475689df5b9056720795d40e0198a3/etc/guix-install.sh); its original and local hashes and verification changes are in [vendor/provenance.json](vendor/provenance.json). The system-channel pins reproduce the maintainer's `securityops-iso/channels.guix` graph at the three-channel release-candidate revisions (Guix `6014a8bb`, Nonguix `c241d19f`, Security Ops `3bc183e`), with their published introductions retained. Pins are deliberate compatibility inputs, not a promise that they are the latest or security-qualified releases. No custom substitute key is authorized by this wrapper.

```sh
python3 -m unittest discover -s tests -v
ruff check guix_installer tests scripts/prepare-bootstrap.py run.py
ruff format --check guix_installer tests scripts/prepare-bootstrap.py run.py
pyright guix_installer run.py scripts/prepare-bootstrap.py windows_main.py
shellcheck installer.sh install.sh bootstrap.sh
./scripts/check-guix.sh  # record/service/defconfig checks; requires existing Guix
```


Upstream reference: [installing Guix on another distribution](https://guix.gnu.org/manual/en/html_node/Binary-Installation.html) and [installing Guix System](https://guix.gnu.org/manual/en/html_node/Proceeding-with-the-Installation.html).

## Mirrors and license

[Codeberg](https://codeberg.org/berkeley/guix-install) · [GitHub](https://github.com/cristiancmoises/guix-install) · [Security Ops BR](https://git.securityops.com.br/cristiancmoises/guix-install) · [Security Ops CO](https://git.securityops.co/cristiancmoises/guix-install)

GNU GPL; see [LICENSE](LICENSE) and the complete terms in [COPYING](COPYING). Notices accompany every package; the standalone Windows executable also provides `--license`. The vendored upstream file retains its own GPL-3.0-or-later copyright notice. This community project is not an official GNU Guix installer release.
