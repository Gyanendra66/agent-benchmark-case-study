FROM ubuntu:24.04@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential ca-certificates ccache cmake git ninja-build python3 \
    && rm -rf /var/lib/apt/lists/*

# RocksDB at 3f56cbf410d680da46af16e6f19ab10da52be2f5, as one commit without upstream history.
ADD rocksdb-src.tar.gz /
WORKDIR /app
RUN git config --system --add safe.directory /app \
    && git init -q -b main \
    && git add -A -f \
    && GIT_AUTHOR_DATE=2026-11-05T19:37:29Z GIT_COMMITTER_DATE=2026-11-05T19:37:29Z \
       git -c user.name=task -c user.email=task@example.invalid commit -q -m "RocksDB source"

ENV CCACHE_DIR=/opt/rocksdb-ccache \
    CCACHE_NOHASHDIR=1 \
    CCACHE_MAXSIZE=2G

# Warm the compiler cache with the flags the verifier uses, so a rebuild is quick.
RUN cmake -S . -B /tmp/rocksdb-build -G Ninja \
        -DCMAKE_BUILD_TYPE=Debug "-DCMAKE_CXX_FLAGS_DEBUG=-O0 -g0" "-DCMAKE_C_FLAGS_DEBUG=-O0 -g0" \
        -DROCKSDB_BUILD_SHARED=OFF -DPORTABLE=1 -DWITH_TESTS=ON -DWITH_ALL_TESTS=ON \
        -DWITH_BENCHMARK_TOOLS=OFF -DWITH_CORE_TOOLS=OFF -DWITH_TOOLS=OFF -DWITH_GFLAGS=OFF \
        -DWITH_LIBURING=OFF -DWITH_JNI=OFF -DWITH_TRACE_TOOLS=OFF -DFAIL_ON_WARNINGS=OFF \
    && cmake --build /tmp/rocksdb-build --parallel 4 --target \
        rocksdb write_batch_with_index_test optimistic_transaction_test \
    && rm -rf /tmp/rocksdb-build \
    && chmod -R a+rX /opt/rocksdb-ccache

ENV CCACHE_READONLY=1

CMD ["/bin/bash"]
