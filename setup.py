# fcecodec Copyright (C) 2021 and later Benjamin Futasz <https://github.com/bfut>
#
# You may not redistribute this program without its source code.
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
"""
setup.py - adapted from https://github.com/pybind/python_example/blob/master/setup.py
"""
import os
import platform
import pathlib
import re
import setuptools
import sys
import sysconfig

from pybind11.setup_helpers import Pybind11Extension, build_ext

if os.environ.get("SCL_DEBUG") is not None:
    print(f'SCL_DEBUG={os.environ["SCL_DEBUG"]}')

script_path = pathlib.Path(__file__).parent.resolve()
os.chdir(script_path)

__version__ = re.findall(
    r"#define FCECVERS \"(.*)\"",
    (script_path / "./src/fcelib/fcelib.h").read_text("utf-8")
)[0]
print(f"VERSION_INFO={__version__}")

long_description = (script_path / "./python/README.md").read_text(encoding="utf-8")

if sys.version_info.minor >= 14:
    is_free_threaded = bool(sysconfig.get_config_var("Py_GIL_DISABLED") and sys._is_gil_enabled() == False)
else:
    is_free_threaded = False
if is_free_threaded:
    print(f'sysconfig.get_config_var("Py_GIL_DISABLED") = {sysconfig.get_config_var("Py_GIL_DISABLED")}')
    print(f'sys._is_gil_enabled() = {sys._is_gil_enabled()}')

extra_compile_args = []
if "FCELIB_PYTHON_DEBUG" in os.environ:
    print(f'FCELIB_PYTHON_DEBUG={os.environ["FCELIB_PYTHON_DEBUG"]}')
    extra_compile_args += [ "-FCELIB_PYTHON_DEBUG" ]
if platform.system().lower() == "windows":
    extra_compile_args += [
        ("/W4"),  # warning level 4

        ("/D_CRT_NONSTDC_NO_WARNINGS"),
        ("/wd4267"),  # prevents warnings on conversion from size_t to int
        ("/wd4996"),  # prevents warnings on fopen() and other POSIX functions
        ("/std:c++latest"), ("/Zc:__cplusplus"),  # sets __cplusplus
    ]
else:
    extra_compile_args += [
        # # debug
        # ("-g"),
        # ("-Og"),
        # ("-O0"),
        # ("-O2"),
        # ("-pedantic-errors"),
        ("-pedantic"),

        ("-fvisibility=hidden"),  # sets the default symbol visibility to hidden
        ("-Wformat-security"),
        ("-Wdeprecated-declarations"),
        ("-Wstrict-aliasing"),
    ]

    # set compiler through environment variables "CC" and "CXX", e.g., CC=gcc|g++|clang|clang++
    print(f"""platform.python_compiler(): {platform.python_compiler()}""")
    print(f"""CC={os.environ.get("CC")}""")

    if "gcc" in platform.python_compiler().lower():
        extra_compile_args += [
            ("-Wno-unused-parameter"),
            ("-Wno-missing-field-initializers"),

            ("-fasynchronous-unwind-tables"),
            ("-Wall"),
            ("-Wextra"),
            ("-Wstack-protector"),
            ("-Woverlength-strings"),
            ("-Wpointer-arith"),
            ("-Wunused-local-typedefs"),
            ("-Wunused-result"),
            ("-Wvarargs"),
            ("-Wvla"),
            ("-Wwrite-strings"),  # ("-Wno-discarded-qualifiers"),

            # # https://developers.redhat.com/blog/2018/03/21/compiler-and-linker-flags-gcc
            ("-D_FORTIFY_SOURCE=2"),
            # ("-D_GLIBCXX_ASSERTIONS"),  # runtime bounds-checking for C++ strings and containers
            # ("-fexceptions"),
            # ("-fplugin=annobin"),
            ("-fstack-clash-protection"),
            ("-fstack-protector-strong"),
            # ("-fcf-protection"),
            ("-Werror=format-security"),
            # ("-Werror=implicit-function-declaration"),  # C only
            # ("-Wl,-z,defs"),
            # ("-Wl,-z,now"),
            # ("-Wl,-z,relro"),
        ]
    elif "clang" in platform.python_compiler().lower():
        extra_compile_args += [
            # ("-fsanitize=address"), ("-fno-omit-frame-pointer"),

            # ("-Weverything"),
            ("-Wno-braced-scalar-init"),
            ("-Wno-deprecated-declarations"),
            # ("-Wno-newline-eof"),
        ]

define_macros = [
    # https://github.com/pybind/python_example/issues/12
    # https://github.com/pybind/python_example/blob/master/src/main.cpp
    ("VERSION_INFO", __version__),
]
if not is_free_threaded:
    define_macros += [("Py_LIMITED_API", "0x03090000")]
print(f'SCL_DEBUG={os.environ.get("SCL_DEBUG", "")}')
if "SCL_DEBUG" in os.environ:
    define_macros += [("SCL_DEBUG", os.environ.get("SCL_DEBUG"))]

# The main interface is through Pybind11Extension.
# * You can add cxx_std=11/14/17, and then build_ext can be removed.
# * You can set include_pybind11=false to add the include directory yourself,
#   say from a submodule.
#
# Note:
#   Sort input source files if you glob sources to ensure bit-for-bit
#   reproducible builds (https://github.com/pybind/python_example/pull/53)

ext_modules = [
    Pybind11Extension(
        "fcecodec",
        sorted(["python/fcecodecmodule.cpp"]),
        # Example: passing in the version to the compiled code
        define_macros=define_macros,
        extra_compile_args=extra_compile_args,
        py_limited_api=not is_free_threaded
    )
]

setuptools.setup(
    name="fcecodec",
    version=__version__,
    author="Benjamin Futasz",
    url="https://github.com/bfut/fcecodec",
    license="GPLv3+",
    description="FCE decoder/encoder",
    long_description=long_description,
    long_description_content_type="text/markdown",
    ext_modules=ext_modules,
    python_requires=">=3.09",
    # extras_require={"test": "pytest"},
    # # Currently, build_ext only provides an optional "highest supported C++
    # # level" feature, but in the future it may provide more features.
    cmdclass={"build_ext": build_ext},
    zip_safe=False,
)
