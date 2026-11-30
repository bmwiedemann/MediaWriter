set(LIBWINDISK_SRCS
    windisk.cpp
)

add_library(libwindisk STATIC ${LIBWINDISK_SRCS})

target_link_libraries(libwindisk
    Qt6::Core
)

# MSVC links these through #pragma comment(lib), which GCC ignores
if (MINGW)
    target_link_libraries(libwindisk wbemuuid ole32 oleaut32)
endif()
