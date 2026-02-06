# -*- coding: utf-8 -*-
name = "sqlite"
version = "3.44.0"
description = "SQLite Database Engine for VFX Platform"

authors = ["SQLite Development Team"]
url = "https://www.sqlite.org/"

build_requires = [
    "gcc-11.5.0",
    "cmake-3.26.5",
]

requires = [
    "zlib-1.2.13",
]

tools = [
    "sqlite3",
]

variants = [
]

build_command = "python {root}/rezbuild.py {install}"

def commands():
    env.PATH.prepend("{root}/bin")
    env.LD_LIBRARY_PATH.prepend("{root}/lib")
    env.PKG_CONFIG_PATH.prepend("{root}/lib/pkgconfig")
    env.CMAKE_PREFIX_PATH.append("{root}")
    env.SQLITE_ROOT.set("{root}")
    
    # SQLite 개발 헤더 경로
    env.CPATH.prepend("{root}/include")
    env.C_INCLUDE_PATH.prepend("{root}/include")
    env.CPLUS_INCLUDE_PATH.prepend("{root}/include")
    
    # 라이브러리 링크 경로
    env.LIBRARY_PATH.prepend("{root}/lib")
    env.LDFLAGS.prepend("-L{root}/lib")
    env.CPPFLAGS.prepend("-I{root}/include")
