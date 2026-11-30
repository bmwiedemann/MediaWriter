#
# spec file for package mingw64-mediawriter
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

# Cross-compiles openSUSE Media Writer for 64-bit Windows.
#
# Neither openSUSE Tumbleweed nor windows:mingw:win64 provide a MinGW build
# of Qt 6 (only Qt 5), so this is built against the Fedora MinGW Qt 6
# packages (repository with a path to Fedora:44/update).
#
# Besides the usual sys-root installation, a self-contained, portable
# bundle (mediawriter.exe, helper.exe and all needed DLLs, Qt plugins and
# QML modules) is shipped as zip file and as NSIS installer in
# %%{_datadir}/mingw64-mediawriter/.

%global pkgname mediawriter
%global bundle openSUSEMediaWriter-win64-%{version}

Name:           mingw64-%{pkgname}
Version:        5.3.50
Release:        0
Summary:        openSUSE Media Writer for Windows (64-bit)
License:        GPL-2.0-or-later AND LGPL-2.0-or-later
URL:            https://github.com/FedoraQt/MediaWriter
# Source is generated from the opensuse branch with dist/opensuse/make-obs-tarball.sh
Source0:        MediaWriter-%{version}.tar.xz
BuildArch:      noarch
BuildRequires:  cmake
BuildRequires:  mingw32-nsis
BuildRequires:  mingw64-filesystem
BuildRequires:  mingw64-gcc-c++
BuildRequires:  mingw64-qt6-qtbase >= 6.10.2
BuildRequires:  mingw64-qt6-qtdeclarative
BuildRequires:  mingw64-qt6-qtsvg
BuildRequires:  mingw64-xz-libs
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  zip

%description
A tool to write images of openSUSE media to portable drives
like flash drives or memory cards. This is the Windows version.

A portable zip bundle and an installer are included in
%{_datadir}/%{name}/.

%prep
%autosetup -p1 -n MediaWriter-%{version}

%build
mkdir build_win64
cd build_win64
export MINGW_CMAKE_NO_VERBOSE=1
%mingw64_cmake -DCMAKE_BUILD_TYPE=Release
%mingw64_make %{?_smp_mflags}

%install
%mingw64_make -C build_win64 install DESTDIR=%{buildroot}

# --- create a self-contained bundle
B=%{_builddir}/%{bundle}
rm -rf $B
mkdir -p $B
cp -p %{buildroot}%{mingw64_bindir}/mediawriter.exe $B/
cp -p build_win64/src/app/helper.exe $B/

QTPLUGINS=%{mingw64_libdir}/qt6/plugins
QTQML=%{mingw64_libdir}/qt6/qml
for p in platforms/qwindows.dll styles/qmodernwindowsstyle.dll \
         iconengines/qsvgicon.dll imageformats/qsvg.dll imageformats/qico.dll imageformats/qjpeg.dll \
         tls/qschannelbackend.dll tls/qcertonlybackend.dll tls/qopensslbackend.dll ; do
    if [ -e $QTPLUGINS/$p ]; then
        mkdir -p $B/$(dirname $p)
        cp -p $QTPLUGINS/$p $B/$p
    fi
done
for m in QtQml QtQuick/Controls QtQuick/Layouts QtQuick/Templates QtQuick/Window \
         QtQuick/Shapes QtQuick/Dialogs QtQuick/NativeStyle QtQuick/tooling ; do
    if [ -d $QTQML/$m ]; then
        mkdir -p $B/qml/$(dirname $m)
        cp -pr $QTQML/$m $B/qml/$m
    fi
done
# the QtQuick module itself (qmldir and plugin), without its sub-modules
mkdir -p $B/qml/QtQuick
find $QTQML/QtQuick -maxdepth 1 -type f -exec cp -p {} $B/qml/QtQuick/ \;
# drop debug and static leftovers
find $B -name '*.debug' -delete -o -name '*.a' -delete

cat > $B/qt.conf <<EOF
[Paths]
Plugins = .
Qml2Imports = qml
EOF

# copy all DLLs the binaries and plugins depend on (recursively)
copy_deps() {
    local changed=1
    while [ $changed = 1 ]; do
        changed=0
        for f in $(find $B -iname '*.exe' -o -iname '*.dll'); do
            for dll in $(x86_64-w64-mingw32-objdump -p $f | sed -n 's/^\s*DLL Name: //p'); do
                [ -e $B/$dll ] && continue
                src=$(find %{mingw64_bindir} -maxdepth 1 -iname "$dll" | head -n1)
                [ -n "$src" ] || continue  # system DLL
                cp -p "$src" $B/
                changed=1
            done
        done
    done
}
copy_deps
# OpenSSL is loaded at runtime by the TLS plugin, not linked
for dll in libssl-3-x64.dll libcrypto-3-x64.dll; do
    [ -e %{mingw64_bindir}/$dll ] && cp -p %{mingw64_bindir}/$dll $B/
done
copy_deps
x86_64-w64-mingw32-strip --strip-unneeded $(find $B -iname '*.exe' -o -iname '*.dll')

cp -p LICENSE.GPL-2 LICENSE.LGPL-2 $B/
mkdir -p %{buildroot}%{_datadir}/%{name}
(cd %{_builddir} && zip -9 -r -q -X %{buildroot}%{_datadir}/%{name}/%{bundle}.zip %{bundle})

# --- NSIS installer
VERSION_STRIPPED=$(echo %{version} | sed 's/+.*//')
makensis -V2 \
    -DBUNDLEDIR=$B \
    -DOUTFILE=%{buildroot}%{_datadir}/%{name}/openSUSEMediaWriter-win64-%{version}-setup.exe \
    -DVERSIONMAJOR=$(echo $VERSION_STRIPPED | cut -d. -f1) \
    -DVERSIONMINOR=$(echo $VERSION_STRIPPED | cut -d. -f2) \
    -DVERSIONBUILD=$(echo $VERSION_STRIPPED | cut -d. -f3) \
    -DICONFILE=$PWD/src/app/data/icons/mediawriter.ico \
    -DLICENSEFILE=$PWD/LICENSE.GPL-2 \
    dist/opensuse/mediawriter-mingw.nsi

%files
%license LICENSE.GPL-2 LICENSE.LGPL-2
%{mingw64_bindir}/mediawriter.exe
%{mingw64_libexecdir}/mediawriter/
%{_datadir}/%{name}/

%changelog
