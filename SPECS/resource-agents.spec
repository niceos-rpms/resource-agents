%global ocfdir /usr/lib/ocf

# RU: Наборы агентов: rgmanager (устаревшее) и linux-ha (Pacemaker/OCF).
# EN: Agent sets: rgmanager (legacy) and linux-ha (Pacemaker/OCF).
%bcond_with rgmanager
%bcond_without linuxha

Name:           resource-agents
Version:        4.17.0
Release:        1%{?dist}
Summary:        HA cluster resource agents
Summary(ru):    HA-агенты ресурсов кластера

License:        GPL-2.0-or-later AND LGPL-2.1-or-later
URL:            https://github.com/ClusterLabs/resource-agents
Source0:        %{name}-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Obsoletes:      heartbeat-resources <= %{version}
Provides:       heartbeat-resources = %{version}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  docbook-dtds
BuildRequires:  docbook-style-xsl
BuildRequires:  gcc
BuildRequires:  glib2-devel
BuildRequires:  libnet-devel
BuildRequires:  libqb-devel
BuildRequires:  libtool
BuildRequires:  libxslt
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  pkgconfig
BuildRequires:  python3-devel
BuildRequires:  systemd
BuildRequires:  which

%if %{with linuxha}
BuildRequires:  perl-podlators
%endif

# RU: Базовые зависимости, необходимые агентам в типичном окружении.
# EN: Baseline dependencies needed by agents in a typical environment.
Requires:       bash
Requires:       coreutils
Requires:       gawk
Requires:       grep
Requires:       iproute
Requires:       lvm2
Requires:       net-tools
Requires:       procps-ng
Requires:       psmisc
Requires:       sed
Requires:       util-linux

%if %{with linuxha}
%package        -n ldirectord
Summary:        HA monitoring daemon for real servers
Summary(ru):    HA-демон мониторинга реальных серверов
License:        GPL-2.0-or-later
Obsoletes:      heartbeat-ldirectord <= %{version}
Provides:       heartbeat-ldirectord = %{version}
Requires:       ipvsadm
Requires:       logrotate
Requires:       perl
Requires:       perl-MailTools
Requires:       perl-Net-SSLeay
Requires:       perl-libwww-perl
Requires:       systemd

%description -n ldirectord
ldirectord is a standalone daemon for monitoring services on real servers to
maintain high availability setups.

%description -l ru -n ldirectord
ldirectord — самостоятельный демон для мониторинга сервисов на реальных серверах
в конфигурациях высокой доступности.
%endif

%description
A set of scripts to interface with several services to operate in a High
Availability environment (primarily Pacemaker/OCF), with optional legacy
rgmanager support.

%description -l ru
Набор скриптов (агентов ресурсов) для работы в окружении высокой доступности
(в первую очередь Pacemaker/OCF), с опциональной поддержкой устаревшего rgmanager.

%prep
%autosetup -n %{name}-%{version} -p1

%build
# RU: На случай, если в исходниках нет сгенерированного configure.
# EN: In case the sources do not ship a generated configure script.
if [ ! -f configure ]; then
    ./autogen.sh
fi

export CFLAGS="%{optflags}"

%if %{with rgmanager} && %{with linuxha}
%global rasset all
%endif
%if %{with rgmanager} && %{without linuxha}
%global rasset rgmanager
%endif
%if %{without rgmanager} && %{with linuxha}
%global rasset linux-ha
%endif

%configure \
    PYTHON="%{__python3}" \
    --enable-fatal-warnings=no \
    SYSTEMD_UNIT_DIR=%{_unitdir} \
    SYSTEMD_TMPFILES_DIR=%{_tmpfilesdir} \
    --with-rsctmpdir=/run/resource-agents \
    --with-pkg-name=%{name} \
    --with-ras-set=%{rasset}

%make_build

%install
%make_install DESTDIR=%{buildroot}

# RU: Удаляем лишние доки из дерева установки (доки описываются в секции %files).
# EN: Remove extra docs from the install tree (docs are listed in %files).
rm -rf %{buildroot}%{_docdir}/%{name} || :

rm -rf %{buildroot}%{_sysconfdir}/init.d/ldirectord || :

%if %{with linuxha}
%post -n ldirectord
%systemd_post ldirectord.service

%preun -n ldirectord
%systemd_preun ldirectord.service

%postun -n ldirectord
%systemd_postun_with_restart ldirectord.service
%endif

%files
%license COPYING COPYING.GPLv3 COPYING.LGPL
%doc AUTHORS ChangeLog

%if %{with linuxha}
%doc heartbeat/README.galera
%doc doc/README.webapps
%doc %{_datadir}/%{name}/ra-api-1.dtd
%doc %{_datadir}/%{name}/metadata.rng
%endif

%if %{with rgmanager}
%{_datadir}/cluster
%{_sbindir}/rhev-check.sh
%endif

%if %{with linuxha}
%dir %{ocfdir}
%dir %{ocfdir}/lib
%dir %{ocfdir}/resource.d
%{ocfdir}/lib/heartbeat
%{ocfdir}/resource.d/heartbeat
%if %{with rgmanager}
%{ocfdir}/resource.d/redhat
%endif
%endif

%{_datadir}/pkgconfig/%{name}.pc

%{_unitdir}/resource-agents-deps.target
%{_tmpfilesdir}/%{name}.conf

%dir %{_datadir}/%{name}
%dir %{_datadir}/%{name}/ocft
%{_datadir}/%{name}/ocft/*
%exclude %{_datadir}/%{name}/ocft/runocft
%exclude %{_datadir}/%{name}/ocft/runocft.prereq

%{_sbindir}/ocf-tester
%{_sbindir}/ocft

%{_includedir}/heartbeat

%dir %attr(1755,root,root) /run/resource-agents

%{_mandir}/man7/*.7*
%{_mandir}/man8/ocf-tester.8*

%dir %{_sysconfdir}/ha.d
%{_sysconfdir}/ha.d/shellfuncs

%{_libexecdir}/heartbeat

%if %{with linuxha}
%files -n ldirectord
%license COPYING
%doc ldirectord/ldirectord.cf
%config(noreplace) %{_sysconfdir}/ha.d/resource.d/ldirectord
%config(noreplace) %{_sysconfdir}/logrotate.d/ldirectord
%{_sbindir}/ldirectord
%{_mandir}/man8/ldirectord.8*
%{_unitdir}/ldirectord.service
%endif

%changelog
* Mon Jan 12 2026 NiceOS Team <niceos@ncsgp.ru> - 4.17.0-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
