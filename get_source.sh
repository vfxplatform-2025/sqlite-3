#!/bin/bash
set -e

VER="3.44.0"
# SQLite 버전을 다운로드 URL 형식으로 변환 (3.44.0 -> 3440000)
VERSION_MAJOR=$(echo $VER | cut -d. -f1)
VERSION_MINOR=$(echo $VER | cut -d. -f2)
VERSION_PATCH=$(echo $VER | cut -d. -f3)
VERSION_CODE="${VERSION_MAJOR}$(printf "%02d" $VERSION_MINOR)$(printf "%02d" $VERSION_PATCH)00"

ARCHIVE="sqlite-autoconf-${VERSION_CODE}.tar.gz"
URL="https://www.sqlite.org/2023/sqlite-autoconf-${VERSION_CODE}.tar.gz"
SRC_DIR="sqlite-autoconf-${VERSION_CODE}"

echo "🔍 SQLite version: $VER (code: $VERSION_CODE)"
echo "📦 Archive: $ARCHIVE"
echo "🌐 URL: $URL"

# source 디렉토리로 이동
cd source

# 기존 아카이브 확인
if [ ! -f "$ARCHIVE" ]; then
    echo "📦 Downloading $ARCHIVE"
    wget -O "$ARCHIVE" "$URL" || {
        echo "❌ Failed to download $ARCHIVE"
        echo "💡 Alternative URLs to try:"
        echo "   - https://www.sqlite.org/2024/sqlite-autoconf-${VERSION_CODE}.tar.gz"
        echo "   - https://sqlite.org/src/tarball/sqlite.tar.gz"
        exit 1
    }
else
    echo "✅ Archive already exists: $ARCHIVE"
fi

# 기존 소스 디렉토리 제거
if [ -d "$SRC_DIR" ]; then
    echo "⚠️ Removing existing source directory: $SRC_DIR"
    rm -rf "$SRC_DIR"
fi

# 아카이브 추출
echo "📂 Extracting $ARCHIVE"
tar -xzf "$ARCHIVE" || {
    echo "❌ Failed to extract $ARCHIVE"
    exit 1
}

# 추출된 디렉토리 확인
if [ ! -d "$SRC_DIR" ]; then
    echo "❌ Expected source directory not found: $SRC_DIR"
    echo "📁 Available directories:"
    ls -la
    exit 1
fi

# 소스 내용 간단 확인
echo "📋 Verifying SQLite source contents:"
if [ -f "$SRC_DIR/configure" ]; then
    echo "✅ configure script found"
else
    echo "❌ configure script not found"
    exit 1
fi

if [ -f "$SRC_DIR/sqlite3.c" ]; then
    echo "✅ sqlite3.c amalgamation found"
else
    echo "❌ sqlite3.c amalgamation not found"
    exit 1
fi

if [ -f "$SRC_DIR/sqlite3.h" ]; then
    echo "✅ sqlite3.h header found"
else
    echo "❌ sqlite3.h header not found"
    exit 1
fi

# 버전 정보 확인
VERSION_INFO=$(grep "SQLITE_VERSION " "$SRC_DIR/sqlite3.h" | head -1)
echo "🏷️ Source version info: $VERSION_INFO"

echo "✨ Successfully prepared SQLite source: $SRC_DIR"
echo "📍 Source location: $(pwd)/$SRC_DIR"
