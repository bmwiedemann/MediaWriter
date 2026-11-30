#
# spec file for package mediawriter
#
# Copyright (c) 2026 SUSE LLC and contributors
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.

# Please submit bugfixes or comments via https://bugs.opensuse.org/
#


Name:           mediawriter
Version:        5.3.50
Release:        0
Summary:        openSUSE Media Writer
License:        GPL-2.0-or-later AND LGPL-2.0-or-later
URL:            https://github.com/FedoraQt/MediaWriter
# Source is generated from the opensuse branch with dist/opensuse/make-obs-tarball.sh
Source0:        MediaWriter-%{version}.tar.xz
BuildRequires:  appstream-glib
BuildRequires:  cmake >= 3.17
BuildRequires:  gcc-c++
BuildRequires:  hicolor-icon-theme
BuildRequires:  cmake(Qt6Core) >= 6.10.2
BuildRequires:  cmake(Qt6DBus)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6Svg)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  pkgconfig(liblzma)
Requires:       polkit
Requires:       qt6-declarative-imports
Requires:       udisks2

%description
A tool to write images of openSUSE media to portable drives
like flash drives or memory cards.

It can download openSUSE Tumbleweed, Leap, Slowroll, MicroOS,
Aeon, Kalpa and the Agama installer and verifies their checksums.

It is based on Fedora Media Writer.

%prep
%autosetup -p1 -n MediaWriter-%{version}

%build
%cmake
%cmake_build

%install
%cmake_install

%check
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/org.opensuse.MediaWriter.metainfo.xml

%files
%license LICENSE.GPL-2 LICENSE.LGPL-2
%doc README.md
%{_bindir}/%{name}
%{_libexecdir}/%{name}/
%{_datadir}/metainfo/org.opensuse.MediaWriter.metainfo.xml
%{_datadir}/applications/org.opensuse.MediaWriter.desktop
%{_datadir}/icons/hicolor/*/apps/org.opensuse.MediaWriter.png

%changelog
