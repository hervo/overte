import os
from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMakeDeps
from conan.tools.files import copy, save


class Overte(ConanFile):
    name = "Overte"
    settings = "os", "compiler", "build_type", "arch"
    options = {
        "qt_source": ["system", "aqt", "source"],
    }
    default_options = {
        "qt_source": "system",
        "sdl*:alsa": "False",
        "sdl*:pulse": "False",
        "sdl*:wayland": "False",
        "sdl*:xcursor": "False",
        "sdl*:xinerama": "False",
        "sdl*:xrandr": "False",
        "sdl*:xscrnsaver": "False",
        "sdl*:xshape": "False",
        "sdl*:xvm": "False",
        "openssl*:shared": "True",
        "qt*:shared": "True",
        "qt*:gui": "True",
        "qt*:qtdeclarative": "True",
        "qt*:qtimageformats": "True",  # WebP texture support
        "qt*:qtlocation": "True",
        "qt*:qtmultimedia": "True",
        "qt*:qtquickcontrols": "True",  # For QtQuick.Dialogs
        "qt*:qtquickcontrols2": "True",
        "qt*:qtscxml": "True",
        "qt*:qtsvg": "True",
        "qt*:qtwebchannel": "True",
        "qt*:qtwebengine": "True",
        "qt*:qtwebsockets": "True",
        "qt*:qtwebview": "True",
        "qt*:qtxmlpatterns": "True",
        "qt*:qttools": "True",  # windeployqt for Windows
        "glad*:spec": "gl",
        "glad*:gl_profile": "core",
        "glad*:gl_version": "4.6",
    }

    def layout(self):
        self.folders.generators = os.path.join(self.folders.build, "generators")

    def requirements(self):
        self.requires("artery-font-format/1.0.1")
        self.requires("bullet3/3.25")
        self.requires("cgltf/1.14@overte/stable")
        # self.requires("crashpad/cci.20220219" ) # Broken
        self.requires("discord-rpc/3.4.0@anotherfoxguy/stable")
        self.requires("draco/1.3.5")
        self.requires("etc2comp/cci.20170424")
        self.requires("gifcreator/2016.11@overte/stable")
        self.requires("glad/0.1.36")
        self.requires("gli/cci.20210515")
        self.requires("glslang/1.3.268.0")
        self.requires("liblo/0.30@overte/stable")
        self.requires("libnode/18.20.8@overte/stable")
        self.requires("nlohmann_json/3.11.2")
        self.requires("nvidia-texture-tools/2023.01@overte/stable")
        self.requires("onetbb/2021.10.0")
        self.requires("openexr/3.1.9")
        self.requires("openvr/2.2.3@overte/stable")
        self.requires("openxr/1.1.46@overte/stable")
        self.requires("opus/1.4")
        self.requires("polyvox/0.2.1@overte/stable")
        self.requires("quazip/1.4")
        self.requires("scribe/2019.02@overte/stable")
        self.requires("sdl/2.32.8")
        self.requires("spirv-cross/1.3.268.0")
        self.requires("spirv-tools/1.3.268.0")
        self.requires("steamworks/158a@overte/prebuild")
        self.requires("v-hacd/4.1.0")
        self.requires("vulkan-memory-allocator/3.0.1")
        self.requires("webrtc-audio-processing/2.1@overte/stable")
        self.requires("zlib/1.3.1")
        self.requires("glm/0.9.9.5", force=True)
        self.requires("jsoncpp/1.9.6", force=True)
        # Fixes build errors on GCC 15. Check if this is still required when upgrading from sdl/2.30.3.
        # https://github.com/conan-io/conan-center-index/issues/27265
        self.requires("libiconv/1.18", force=True)
        openssl = "openssl/1.1.1q"

        if self.options.qt_source == "system":
            self.requires("qt/5.15.2@overte/system", force=True)
            if self.settings.os == "Linux":
                openssl = "openssl/system@anotherfoxguy/stable"
        elif self.options.qt_source == "aqt":
            self.requires("qt/5.15.2@overte/aqt", force=True)
        else:
            self.requires("qt/5.15.17-2025.06.07@overte/stable#550a40fc9cbe089ea59a727a3f038a31", force=True)

        if self.settings.os == "Windows":
            self.requires("neuron/12.2@overte/prebuild")
            self.requires("ovr-skd/1.35.0@overte/prebuild")
            self.requires("ovr-platform-skd/1.10.0@overte/prebuild")

        self.requires(openssl, force=True)

    def generate(self):
        tc = CMakeToolchain(self)

        self.output.status("x86_64 architecture detected, setting default flags.")
        tc.cache_variables.update({
            # Enable function alignment to fix crashes in relation to V8 scripting engine and enable SSE3 architecture optimization.
            # TODO: Use `-fmin-function-alignment=16` once we switch to GCC 14 as minimum, which would be once we switch to Ubuntu 26.04 as our target.
            "CMAKE_CXX_FLAGS_INIT": "-falign-functions=32 -fPIC -m64 -msse3",
            "CMAKE_C_FLAGS_INIT": "-falign-functions=32 -fPIC -m64 -msse3",
            })
        self.output.status("GCC compiler detected, setting default flags.")
        tc.cache_variables.update({
            "CMAKE_CXX_FLAGS_DEBUG_INIT": "-Og -ggdb3",
            "CMAKE_C_FLAGS_DEBUG_INIT": "-Og -ggdb3",
            "CMAKE_CXX_FLAGS_RELWITHDEBINFO_INIT": "-O2 -DNDEBUG -ggdb2",
            "CMAKE_C_FLAGS_RELWITHDEBINFO_INIT": "-O2 -DNDEBUG -ggdb2",
            "CMAKE_CXX_FLAGS_RELEASE_INIT": "-O3 -DNDEBUG",
            "CMAKE_C_FLAGS_RELEASE_INIT": "-O3 -DNDEBUG",
            })

        tc.cache_variables.update({
            "CMAKE_COMPILE_WARNING_AS_ERROR": "OFF",
        })

        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()
        if self.settings.build_type == "Release":
            deps.configuration = "RelWithDebInfo"
            deps.generate()

        for dep in self.dependencies.values():
            for f in dep.cpp_info.bindirs:
                self.cp_libs(f)
            for f in dep.cpp_info.libdirs:
                self.cp_libs(f)

        toolspath = """
        set(GLSLANG_DIR "%s")
        set(SCRIBE_DIR "%s/tools")
        set(SPIRV_CROSS_DIR "%s")
        set(SPIRV_TOOLS_DIR "%s")
        """ % (
            ";".join(self.dependencies["glslang"].cpp_info.bindirs).replace("\\", "/"),
            self.dependencies["scribe"].package_folder.replace("\\", "/"),
            ";".join(self.dependencies["spirv-cross"].cpp_info.bindirs).replace(
                "\\", "/"
            ),
            ";".join(self.dependencies["spirv-tools"].cpp_info.bindirs).replace(
                "\\", "/"
            ),
        )
        save(
            self,
            os.path.join(self.build_folder, "cmake", "ConanToolsDirs.cmake"),
            toolspath,
        )

    def cp_libs(self, src):
        bindir = os.path.join(
            self.build_folder, "conanlibs", f"{self.settings.build_type}"
        )
        copy(self, "*.dll", src, bindir, False)
        copy(self, "*.so*", src, bindir, False)
        if self.settings.build_type == "Release":
            bindir = os.path.join(self.build_folder, "conanlibs", "RelWithDebInfo")
            copy(self, "*.dll", src, bindir, False)
            copy(self, "*.so*", src, bindir, False)
