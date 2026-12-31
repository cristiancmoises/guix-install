# Changelog

## 0.5.7 — 2026-12-31

- Reduce the authenticated catalogue to Guix, Nonguix and SecurityOps; SecurityOps explicitly requires Nonguix. Refuse retired channels and preserve the pure Linux-libre choice.

## 0.5.6 — 2026-12-29

- Protect read-only optical live media while failing closed on malformed or writable optical inventories.
- Prefer verified root-owned Guix setuid sudo wrappers and KDE's native terminal.
- Retain selected system, kernel, browser and channel presets when accepting terminal defaults.
- Prevent duplicate installer terminals; offer the guided Windows alongside action only in the verified Security Ops distribution adapter.
- Include the optional Security Ops release adapter and guarded live COW lifecycle, scoped preflight and authenticated pinned profile selection. These require the distribution's release provider; the standalone launcher does not activate them.
- The Desktop r19 integration completed a graphical KDE installation and first boot from its installed disk. Secure Boot and Windows alongside end-to-end validation remain separate, pending tests.

## 0.5.5 — 2026-11-17

- Retry a second HTTPS mirror on manager release transport failures, select the newest matching architecture, and keep signature failures fatal.
- Build and rebuild the generated terminal helper with a normal Guix daemon and exercise its installed wrapper.

- Generate browser defaults for HTTP, HTTPS and HTML, including desktop entries without a declared MIME type.
- Configure selected terminal defaults for GNOME, XFCE, KDE and XMonad while preserving Sway and River keybindings.
- Refuse Foot as the default terminal on X11-only desktop profiles while permitting it as an additional package.
- Generate an executable River init file and preserve all application preferences in the account skeleton.
- Pin the standard terminal launcher source and verify that Guix recognizes its archive before building.
- Add native desktop launch acceptance checks for isolated test environments.

## 0.5.4 — 2026-11-16

- Correct GUI and sudo forwarding of kernel versions, custom defconfigs and default applications.
- Read selected defconfigs with the selecting account’s permissions, reject symlinks and changing or oversized files, and reuse one content snapshot throughout preparation and installation.
- Select a complete GCC compiler for custom defconfigs and the bundled SecurityOps profile, preserving GCC plugin hardening options during Kconfig verification.
- Bind manager archive signatures to the exact downloaded file and allowed release signing fingerprints in an ephemeral keyring; preserve upstream provenance.
- Leave personal Bash configuration files untouched and match substitute ACL ownership to the selected daemon mode.
- Verify Windows disk readback against the bytes actually written, including source replacement and size changes.
- Resolve PowerShell through the native Windows system directory, restrict module loading to system modules and use the correct Win32 BOOL widths.
- Exchange PowerShell JSON as UTF-8 so localized disk names and other Unicode values survive native queries.
- Fail Windows packaging immediately on native-tool failures or missing outputs, with a native regression gate.
- Use a Windows Installer advertised shortcut compatible with per-machine installation and validate its creation and removal.
- Select Nonguix automatically for Zen in the GUI.
- Include project notices and the complete GPLv3 terms in every package; expose the bundled license with `GuixInstall.exe --license`.

## 0.5.3 — 2026-11-16

- Qualify complete installation and independent first boot in a disposable x86-64 UEFI VM with Linux-libre/minimal/Foot, including administrator login, sudo and DHCP.

- Prepare the authenticated pinned Guix environment and lower the planned system configuration before partitioning, so detected bootstrap, channel and configuration failures leave the target disk untouched.
- Use the current dhcpcd service in generated minimal systems. Guix checks now force record fields, fold services and parse the bundled defconfig to catch deferred configuration errors.
- Replace the existing desktop login service for XLibre instead of defining a conflicting second Xorg server.
- Apply the matching upstream Zen patchset, currently 7.3.4-zen2, instead of presenting tuned mainline as Zen. Refuse unresolved latest versions or missing Zen patches instead of silently substituting older/mainline sources.
- Correct ambiguous defconfig comments rejected by Guix configuration parsing.
- Update obsolete SecurityOps settings and missing parent/Guix boot options against Linux 7.3.4 Kconfig, and retain integrity/BPF in the LSM boot override. The bundled profile passes Guix configuration verification; a full kernel build and boot remain separate qualification steps.
- Ship the signed GNU Guix 1.5.0 image by default in the Windows migration tool, pinned by its verified SHA-256.
- Include the native Tk GUI dependency in Linux packages and support launching installation through WezTerm, Kitty, Foot and Alacritty.
- Run kernel version lookups in the GUI background worker and discard reviews when settings change, keeping the interface responsive during network requests.

## 0.5.2 — 2026-11-16

- Read disk sequence numbers directly from kernel sysfs, supporting live environments whose older blockdev lacks --getdiskseq.
- Lock and dismount Windows volumes through their volume GUID handles, and refuse protected or changed disk identities before writes.
- Verify downloaded images against a pinned SHA-256; reject empty, truncated or mismatching downloads. Custom image URLs require a publisher checksum.
- Retry a GNU mirror if the default image server is unavailable, preserving the pinned checksum requirement.
- Abort on failed disk seeks and invalid write counts; flush writes before read-back verification, which is enabled by default in the Windows CLI.
- Qualify Windows raw writing on disposable virtual disks and install/remove MSI packages in CI.
- Exercise installed Debian, RPM and Arch packages in CI; upgrade Arch build environments consistently.

## 0.5.1 — 2026-11-15

- Refuse conflicting host defconfig files before partitioning starts.
- Recheck the selected defconfig during staging to catch changes before Guix evaluation.

## 0.5.0 — 2026-11-14

- Add a Zen kernel choice: the newest kernel.org source on the Nonguix Linux
  base with low-latency desktop tuning and firmware, still resolved at plan
  time and SHA-256-pinned.
- Let every kernel accept an optional defconfig: linux-libre, linux, zen and
  securityops now stage the selected file and build through `customize-linux`,
  so the defconfig is actually applied instead of being silently ignored.
- Keep linux and securityops on the newest stable kernel.org release, 7.3.4.

## 0.4.1 — 2026-11-13

- Align the channel catalogue with the Security Ops OS v1.14.0 channel graph:
  guix 505ade83, nonguix c241d19f, small-guix 26cc257 with its signed Security
  Ops trust checkpoint, securityops 017b9e3, gocix d4beb391 and sops-guix
  c53e27e5, served from the maintainer's primary Forgejo namespace.
- Add the authenticated radix and rosenthal channels so generated
  configurations can layer Radix/Rosenthal system and home management.
- Retire the separate guix-xlibre channel: the XLibre server and drivers now
  ship inside the securityops channel, so XMonad-on-XLibre selects
  securityops automatically.
- Keep the newest-stable kernel resolution at Linux 7.3.4 with its bundled
  SHA-256 verification.
- Add browser-selected channels to the target channels.scm so the
  time-machine closure resolves the Security Ops browser packages.
- Ask the wizard for an optional custom securityops defconfig path.
- Use exact-size buffers for the Windows read-back verification and report
  actual PowerShell availability in the Windows doctor command.
- Keep the bootstrap launcher User-Agent in sync with the release and ship
  Windows exe/msi build artifacts for this version.
- Ship native Linux packages for 0.4.1: a Debian `.deb`, a Fedora/EL
  `.noarch.rpm`, an Arch `pkg.tar.zst` and a relocatable portable tarball,
  built by a new packaging workflow and attached to the release on GitHub
  and Codeberg.
- Document package installation commands in the bilingual READMEs.

## 0.4.0 — 2026-11-13

- Add kernel choice: linux-libre (default), linux and securityops; the two
  blob kernels always build the newest stable kernel.org release (resolved at
  plan time, SHA-256-pinned in the generated configuration, 7.3.4 today).
- Reproduce the maintainer's in-use securityops kernel: nonguix base,
  vanilla source, `#:defconfig` from the bundled defconfig and hardened
  runtime `kernel-arguments`; `--kernel-version` pins an exact release.
- Add selectable authenticated channels with short EN/PT descriptions
  (nonguix, securityops, small-guix, sops-guix, gocix, guix-xlibre) with
  automatic dependency closure and dynamically generated channels.scm.
- Add desktops KDE Plasma, Sway, XMonad on XLibre and River + XMonad
  (Wayland) with a generated GDM session entry, XLibre X server override
  and pre-wired Sway/River key bindings.
- Add multi-select terminals (wezterm, kitty, foot, alacritty) and browsers
  (torbrowser, librewolf, chromium, zen-browser) with a configurable default
  in the GUI, wizard and CLI; browsers come from the authenticated
  securityops channel, which is added automatically.
- Add Windows migration tooling: raw disk writer via PowerShell/ctypes with
  volume lock and read-back verification, PyInstaller one-file build and
  WiX MSI, built by GitHub Actions on windows-latest.
- Fix restrictive initialization umask (077 to 022 with explicit private
  file permissions); keep partition/mount identity and cancellation fixes.
- Extend evaluation checks to all three kernels, every desktop and browser
  sets with local nonguix/securityops checkouts; update bilingual docs and
  screenshots.
- Preserve the existing VM/boot qualification limitation and authenticated
  channel pins.

## 0.3.0 — 2026-11-11

- Add attributed official GNU Guix SVG, transparent GUI/window icon, and derived ASCII CLI mark; bundle all assets offline.
- Fix acceptance of unknown disk read-only state; bind new partitions to kernel identity and size before formatting; verify mount ownership before access and cleanup.
- Bound inventory queries and use a lightweight read-only daemon handshake instead of enumerating dead store paths.
- Keep Tk responsive with background read-only queries and discard stale results after settings/theme/language changes.
- Verify bootstrap files with at most four parallel requests; handle transport timeout fallback without bypassing integrity failures.
- Add regression/native GUI checks, controlled HTTPS download benchmark, updated screenshots, packaging and bilingual documentation.
- Preserve the existing VM/boot qualification limitation and authenticated Guix/Nonguix compatibility pins.

## 0.2.0 — 2026-11-11

- Replace the legacy disk installer and `/mnt` rewrite path with a shared Python backend, terminal wizard and unprivileged native Tk GUI.
- Add package-manager and Guix System modes, read-only planning, prerequisite checks and explicit disk consent.
- Add root/live-media, mount, swap, holder and disk-identity checks, private command logs and non-recursive mount cleanup.
- Vendor the unchanged, SHA-256-pinned upstream installer; retain authenticated channel introductions and explicit system-channel commits.
- Default to black, white text, golden yellow and orange; offer a white/black light theme in GUI and CLI.
- Add English/PT-BR documentation, real screenshots, source bootstrap integrity checks, non-destructive tests and CI.
- No completed disk-installation or boot qualification is claimed for this release.
