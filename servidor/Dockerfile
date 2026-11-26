# TEPIXKI · hbbs + hbbr (rustdesk-server 1.1.16, AGPL-3.0) con el parche «iniciador autorizado».
# Compila los binarios ESTÁTICOS (musl) desde el tag oficial + el parche de esta carpeta y los pone sobre la imagen oficial
# (todo lo demás queda idéntico). Sin la variable TEPIXKI_INICIADOR se comporta exactamente como el original.
# Código fuente corresponsal (AGPL §13): el tag 1.1.16 de github.com/rustdesk/rustdesk-server + 0001-*.patch.
FROM rust:1.82-alpine AS build
RUN apk add --no-cache build-base git cmake perl linux-headers
WORKDIR /src
RUN git clone --quiet --depth 1 --branch 1.1.16 --recurse-submodules --shallow-submodules \
      https://github.com/rustdesk/rustdesk-server.git .
COPY 0001-tepixki-iniciador-autorizado.patch /tmp/
RUN git apply --check /tmp/0001-tepixki-iniciador-autorizado.patch && git apply /tmp/0001-tepixki-iniciador-autorizado.patch
ENV RUSTFLAGS="-C target-feature=+crt-static"
RUN cargo build --release --bin hbbs --bin hbbr --target x86_64-unknown-linux-musl
RUN for b in hbbs hbbr; do f=target/x86_64-unknown-linux-musl/release/$b; ls -l $f; if readelf -lW $f | grep -q INTERP; then echo "NO ESTATICO: $b"; exit 1; fi; echo ESTATICO_OK_$b; done

FROM rustdesk/rustdesk-server:1.1.16
COPY --from=build /src/target/x86_64-unknown-linux-musl/release/hbbs /usr/bin/hbbs
COPY --from=build /src/target/x86_64-unknown-linux-musl/release/hbbr /usr/bin/hbbr
