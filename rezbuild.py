# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess

def run_cmd(cmd, cwd=None):
    print(f"[RUN] {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, check=True)
    return result

def clean_build_dir(path):
    """build_path 내부만 삭제하되, build.rxt 마커는 보존합니다."""
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)
        return
    print(f"🧹 Cleaning build dir (preserve *.rxt): {path}")
    for entry in os.listdir(path):
        p = os.path.join(path, entry)
        if entry.endswith(".rxt"):
            print(f"🔒 Preserving marker: {p}")
            continue
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        else:
            os.remove(p)

def clean_install_dir(path):
    """install_path 전체를 삭제합니다."""
    if os.path.isdir(path):
        print(f"🧹 Removing install dir: {path}")
        shutil.rmtree(path, ignore_errors=True)

def find_sqlite_source(source_path):
    """SQLite 소스 디렉토리를 찾습니다."""
    parent = os.path.join(source_path, "source")
    if not os.path.isdir(parent):
        sys.exit(f"❌ source 디렉터리 자체가 없습니다: {parent}")
    
    candidates = [
        d for d in os.listdir(parent)
        if d.startswith("sqlite-autoconf-") and os.path.isdir(os.path.join(parent, d))
    ]
    
    if not candidates:
        sys.exit(f"❌ sqlite-autoconf-* 소스 폴더를 찾을 수 없습니다: {parent}")
    
    if len(candidates) > 1:
        print(f"⚠️ 여러 버전 폴더 발견: {candidates}. '{candidates[0]}' 사용합니다.")
    
    src = os.path.join(parent, candidates[0])
    print(f"✅ Using SQLite source directory: {src}")
    
    # 필수 파일들 확인
    required_files = ["configure", "sqlite3.c", "sqlite3.h"]
    for file in required_files:
        file_path = os.path.join(src, file)
        if not os.path.isfile(file_path):
            sys.exit(f"❌ Required file not found: {file_path}")
    
    return src

def copy_license(src_root, install_root):
    """라이선스 파일을 복사합니다."""
    for fname in ("LICENSE", "COPYING", "COPYRIGHT"):
        p = os.path.join(src_root, fname)
        if os.path.isfile(p):
            dst = os.path.join(install_root, "LICENSE")
            print(f"📄 Copying {fname} → {dst}")
            shutil.copy(p, dst)
            return
    
    # SQLite는 Public Domain이므로 간단한 라이선스 파일 생성
    license_content = """SQLite is in the Public Domain.
All of the code and documentation in SQLite has been dedicated to the public domain by the authors.
All code authors, and representatives of the companies they work for, have signed affidavits dedicating their contributions to the public domain.

For more information: https://www.sqlite.org/copyright.html
"""
    license_path = os.path.join(install_root, "LICENSE")
    with open(license_path, 'w') as f:
        f.write(license_content)
    print(f"📄 Created LICENSE file: {license_path}")

def copy_package_py(source_path, install_root):
    """package.py 파일을 복사합니다."""
    src = os.path.join(source_path, "package.py")
    dst = os.path.join(install_root, "package.py")
    if os.path.isfile(src):
        print(f"📄 Copying package.py → {dst}")
        shutil.copy(src, dst)

def write_build_marker(build_root):
    """빌드 마커 파일을 생성합니다."""
    marker = os.path.join(build_root, "build.rxt")
    print(f"📝 Touching build marker: {marker}")
    open(marker, "a").close()

def verify_sqlite_build(install_root):
    """SQLite 빌드가 성공했는지 확인합니다."""
    sqlite_bin = os.path.join(install_root, "bin", "sqlite3")
    sqlite_lib = os.path.join(install_root, "lib", "libsqlite3.so")
    sqlite_header = os.path.join(install_root, "include", "sqlite3.h")
    
    if not os.path.isfile(sqlite_bin):
        sys.exit(f"❌ SQLite binary not found: {sqlite_bin}")
    
    if not os.path.isfile(sqlite_lib):
        sys.exit(f"❌ SQLite library not found: {sqlite_lib}")
    
    if not os.path.isfile(sqlite_header):
        sys.exit(f"❌ SQLite header not found: {sqlite_header}")
    
    # 버전 확인
    try:
        result = subprocess.run([sqlite_bin, "-version"], 
                              capture_output=True, text=True, check=True)
        version_output = result.stdout.strip()
        print(f"✅ SQLite build verified: {version_output}")
    except subprocess.CalledProcessError as e:
        sys.exit(f"❌ SQLite binary test failed: {e}")

def build(source_path, build_path, install_path, targets):
    # 1) 소스 자동 탐색
    src_root = find_sqlite_source(source_path)
    
    # 2) 버전 정보 가져오기
    version = os.environ.get("REZ_BUILD_PROJECT_VERSION", "3.44.0")
    
    # 3) install override (production 환경)
    if "install" in targets:
        install_root = f"/core/Linux/APPZ/packages/sqlite/{version}"
        clean_install_dir(install_root)
    else:
        install_root = install_path
    
    # 4) build dir 초기화
    clean_build_dir(build_path)
    os.makedirs(build_path, exist_ok=True)
    
    # 5) 소스 트리 정리 (make clean은 Makefile이 없을 수 있으므로 선택적)
    print(f"🧹 Cleaning source tree: {src_root}")
    if os.path.isfile(os.path.join(src_root, "Makefile")):
        try:
            run_cmd(f"make -C {src_root} clean")
        except subprocess.CalledProcessError:
            print("⚠️ make clean failed, continuing...")
    
    # 6) Configure (out-of-source build)
    os.chdir(build_path)
    
    # 환경변수 설정
    os.environ["LDFLAGS"] = f"-Wl,-rpath={install_root}/lib"
    
    # SQLite 컴파일 옵션 (성능 및 기능 향상)
    cflags = [
        "-DSQLITE_ENABLE_COLUMN_METADATA=1",     # 컬럼 메타데이터 지원
        "-DSQLITE_ENABLE_FTS5=1",                # Full-Text Search 5
        "-DSQLITE_ENABLE_JSON1=1",               # JSON 지원
        "-DSQLITE_ENABLE_RTREE=1",               # R-Tree 지원
        "-DSQLITE_ENABLE_GEOPOLY=1",             # Geometry 지원
        "-DSQLITE_ENABLE_STAT4=1",               # 통계 개선
        "-DSQLITE_ENABLE_UPDATE_DELETE_LIMIT=1", # UPDATE/DELETE LIMIT
        "-DSQLITE_SOUNDEX=1",                    # SOUNDEX 함수
        "-DSQLITE_ENABLE_UNLOCK_NOTIFY=1",       # 멀티스레딩 지원
        "-DSQLITE_ENABLE_DBSTAT_VTAB=1",         # DB 통계 가상 테이블
        "-DSQLITE_SECURE_DELETE=1",              # 보안 삭제
        "-DSQLITE_MAX_VARIABLE_NUMBER=250000",   # 변수 개수 증가
    ]
    
    existing_cflags = os.environ.get("CFLAGS", "")
    os.environ["CFLAGS"] = f"{existing_cflags} {' '.join(cflags)}".strip()
    
    configure_cmd = [
        f"{src_root}/configure",
        f"--prefix={install_root}",
        "--enable-shared",
        "--enable-static",
        "--enable-fts5",
        "--enable-json1",
        "--enable-rtree",
        "--enable-session",
        "--enable-threadsafe",
        "--disable-tcl",  # Tcl 바인딩 비활성화 (VFX에서 불필요)
    ]
    
    print(f"🔧 Configuring SQLite with options:")
    for opt in configure_cmd[1:]:
        print(f"   {opt}")
    
    run_cmd(" ".join(configure_cmd))
    
    # 7) 빌드
    print(f"🔨 Building SQLite...")
    run_cmd("make -j$(nproc)")
    
    # 8) 설치
    if "install" in targets:
        print(f"📦 Installing SQLite to {install_root}")
        os.makedirs(install_root, exist_ok=True)
        run_cmd("make install")
        
        # 추가 파일들 복사
        copy_license(src_root, install_root)
        copy_package_py(source_path, install_root)
        
        # 빌드 검증
        verify_sqlite_build(install_root)
    
    # 9) 빌드 마커 생성
    write_build_marker(build_path)
    
    print(f"✅ SQLite {version} build & install completed: {install_root}")

if __name__ == "__main__":
    build(
        source_path  = os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path   = os.environ["REZ_BUILD_PATH"],
        install_path = os.environ["REZ_BUILD_INSTALL_PATH"],
        targets      = sys.argv[1:]
    )
