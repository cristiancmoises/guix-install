Name:           guix-install
Version:        0.5.7
Release:        1
Summary:        Install GNU Guix from any GNU/Linux distribution
License:        GPL-3.0-or-later
URL:            https://github.com/cristiancmoises/guix-install
Source0:        guix-install-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3 >= 3.10
Requires:       python3-tkinter
Recommends:     sudo
Recommends:     curl
Recommends:     wget
Recommends:     gnupg
Recommends:     xz

%description
Native GUI and terminal installer for the GNU Guix package manager and for
Guix System. Plans are read-only and disk installation always requires the
exact device name, with busy and protected disks refused.

%prep
%autosetup

%build
# Pure Python runtime; nothing to compile.

%install
mkdir -p %{buildroot}%{_prefix}/lib/guix-install
cp -r guix_installer run.py vendor assets %{buildroot}%{_prefix}/lib/guix-install/
find %{buildroot}%{_prefix}/lib/guix-install -type d -name '__pycache__' -prune -exec rm -r {} +
install -Dm755 packaging/linux/guix-install %{buildroot}%{_bindir}/guix-install
install -Dm644 packaging/linux/guix-install.desktop %{buildroot}%{_datadir}/applications/guix-install.desktop
install -Dm644 assets/guix-logo.png %{buildroot}%{_datadir}/pixmaps/guix-logo.png

%files
%license LICENSE COPYING LICENSE-AGPL-3.0
%{_bindir}/guix-install
%{_prefix}/lib/guix-install/
%{_datadir}/applications/guix-install.desktop
%{_datadir}/pixmaps/guix-logo.png

%changelog
* Thu Dec 31 2026 Security Ops <sac@securityops.co> - 0.5.7-1
- Simplify the authenticated catalogue to three channels.
* Tue Dec 29 2026 Security Ops <sac@securityops.co> - 0.5.6-1
- Correct live-media preflight, KDE terminal and wizard defaults.
* Tue Nov 17 2026 Security Ops <sac@securityops.co> - 0.5.5-1
- Configure native desktop defaults and retry release download transport failures.
* Mon Nov 16 2026 Security Ops <sac@securityops.co> - 0.5.4-1
- Preserve kernel inputs and verify manager archives and Windows builds.
* Mon Nov 16 2026 Security Ops <sac@securityops.co> - 0.5.3-1
- Validate Guix readiness, fix minimal networking and responsive GUI reviews.
* Mon Nov 16 2026 Security Ops <sac@securityops.co> - 0.5.2-1
- Verify Windows images, lock target volumes, and test installed packages.
