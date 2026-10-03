# Source only. The manifest is an immutable arm64 child of the measured index.
FROM --platform=linux/arm64 docker.io/library/postgres@sha256:cbe15165195f7f2d63885b4d990fdec7b602248533cb05bd992284a45a58fed3
USER root
COPY artifacts/ /opt/ret1-artifacts/
RUN set -eu; \
    test "$(apk --version)" = 'apk-tools 3.0.6-r0, compiled for aarch64.'; \
    test "$(apk --print-arch)" = aarch64; \
    cd /opt/ret1-artifacts; \
    sha256sum -c SHA256SUMS; \
    set -- /opt/ret1-artifacts/apks/gdbm-1.26-r0.apk \
        /opt/ret1-artifacts/apks/libbz2-1.0.8-r6.apk \
        /opt/ret1-artifacts/apks/libcrypto3-3.5.9-r0.apk \
        /opt/ret1-artifacts/apks/libexpat-2.8.5-r0.apk \
        /opt/ret1-artifacts/apks/libffi-3.5.2-r1.apk \
        /opt/ret1-artifacts/apks/libgcc-15.2.0-r5.apk \
        /opt/ret1-artifacts/apks/libncursesw-6.6_p20260516-r0.apk \
        /opt/ret1-artifacts/apks/libpanelw-6.6_p20260516-r0.apk \
        /opt/ret1-artifacts/apks/libssl3-3.5.9-r0.apk \
        /opt/ret1-artifacts/apks/libstdc++-15.2.0-r5.apk \
        /opt/ret1-artifacts/apks/mpdecimal-4.0.1-r0.apk \
        /opt/ret1-artifacts/apks/musl-1.2.6-r2.apk \
        /opt/ret1-artifacts/apks/ncurses-terminfo-base-6.6_p20260516-r0.apk \
        /opt/ret1-artifacts/apks/python3-3.14.8-r0.apk \
        /opt/ret1-artifacts/apks/readline-8.3.3-r1.apk \
        /opt/ret1-artifacts/apks/sqlite-libs-3.53.4-r0.apk \
        /opt/ret1-artifacts/apks/xz-libs-5.8.4-r0.apk \
        /opt/ret1-artifacts/apks/zlib-1.3.2-r0.apk; \
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin APK_CONFIG=/dev/null \
        apk --no-network --no-cache --repositories-file /dev/null \
        --keys-dir /opt/ret1-artifacts/keys verify "$@"; \
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin APK_CONFIG=/dev/null \
        apk --no-network --no-cache --repositories-file /dev/null \
        --keys-dir /opt/ret1-artifacts/keys add --no-scripts --no-commit-hooks "$@"; \
    printf '%s  %s\n' '33f5ee89a4d4092360a48449aec62ac9974ffb054a21c1a35d703b7e2574bd11' '/usr/lib/libpython3.14.so.1.0' | sha256sum -c -; \
    printf '%s  %s\n' 'e1664f81663f7eb7366122178b89402e480f56f6829127417a82c95c3302d72b' '/usr/lib/libpython3.so' | sha256sum -c -; \
    printf '%s  %s\n' '2dd10f1bf4c9ea5478e589216805e7f279d0e4bce134a19efa297404fb87407d' '/usr/lib/python3.14/json/__init__.py' | sha256sum -c -; \
    printf '%s  %s\n' '2135d18ded78bcb96b7b96e144b822039c90c37609fe6311ee239af2424a003a' '/usr/lib/python3.14/json/__main__.py' | sha256sum -c -; \
    printf '%s  %s\n' 'dc98d3e677612ea7311303f06a144cec6b91ebadc7ec037d1777501647578a07' '/usr/lib/python3.14/json/decoder.py' | sha256sum -c -; \
    printf '%s  %s\n' 'd68a4d04d2cfd95897498307f29349058b42c3f48ea6aa6739714a09200a7d01' '/usr/lib/python3.14/json/encoder.py' | sha256sum -c -; \
    printf '%s  %s\n' '572958017eae8842eeddd0e3d18d3c56cc0a197348224915e1d87ce937841764' '/usr/lib/python3.14/json/scanner.py' | sha256sum -c -; \
    printf '%s  %s\n' 'b4536fe48c3485d1d2bbf156498c74b3ea75e650221dabd6b2d9ec74ee4bf0c2' '/usr/lib/python3.14/json/tool.py' | sha256sum -c -; \
    printf '%s  %s\n' '1a1f2ac914aa63b24b23b1c3d91288767ec34898f4769096ba24f9b970779ba0' '/usr/lib/python3.14/lib-dynload/_json.cpython-314-aarch64-linux-musl.so' | sha256sum -c -; \
    printf '%s  %s\n' '57f2a76146f5591335cb13acf2e350c86d2e7028ac415d866e17f97b7f06f3c1' '/usr/local/lib/postgresql/plpython3.so' | sha256sum -c -; \
    printf '%s  %s\n' 'efdfc8503fb9e88e0ecf3c8352ea2fd187ef698e10d67f152b37c7855b9a6114' '/usr/local/share/postgresql/extension/plpython3u.control' | sha256sum -c -
# These are embedding inputs, not a claim that CLI -I/-S apply to PLPython.
ENV PYTHONHOME=/usr PYTHONPATH="" PYTHONNOUSERSITE=1 PYTHONSAFEPATH=1 \
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
WORKDIR /
USER 70:70
# Bypass the database image startup script; future initdb is an explicit separate action.
ENTRYPOINT ["/usr/local/bin/postgres"]
CMD ["-D", "/var/lib/postgresql/18/docker", "-c", "listen_addresses=", "-c", "unix_socket_directories=/var/run/postgresql"]
