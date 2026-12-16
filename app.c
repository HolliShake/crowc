#include <stddef.h>
typedef struct core_gpa_GeneralPurposeAllocator core_gpa_GeneralPurposeAllocator;
extern core_gpa_GeneralPurposeAllocator* core_gpa_runtime_allocator;
void core_gpa_GeneralPurposeAllocator_construct(core_gpa_GeneralPurposeAllocator*);
void* core_gpa_GeneralPurposeAllocator_allocate(core_gpa_GeneralPurposeAllocator*, size_t);
void core_gpa_GeneralPurposeAllocator_release(core_gpa_GeneralPurposeAllocator*, void*);
size_t core_gpa_GeneralPurposeAllocator_destroy(core_gpa_GeneralPurposeAllocator*);

#ifndef MODULE_core_c_stdlib
#define MODULE_core_c_stdlib

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif
#include <stdlib.h>
#define core_c_stdlib_c_malloc malloc
#define core_c_stdlib_c_calloc calloc
#define core_c_stdlib_c_realloc realloc
#define core_c_stdlib_c_free free
#define core_c_stdlib_c_abs abs
#define core_c_stdlib_c_llabs llabs
#define core_c_stdlib_c_atoi atoi
#define core_c_stdlib_c_atoll atoll
#define core_c_stdlib_c_atof atof
#define core_c_stdlib_c_strtoll strtoll
#define core_c_stdlib_c_strtoull strtoull
#define core_c_stdlib_c_strtod strtod
#define core_c_stdlib_c_rand rand
#define core_c_stdlib_c_srand srand
#define core_c_stdlib_c_getenv getenv
#define core_c_stdlib_c_system system
#define core_c_stdlib_c_exit exit
#define core_c_stdlib_c_abort abort




#line 22 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_malloc(size_t size);
#line 26 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_calloc(size_t count, size_t size);
#line 30 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_realloc(void* buffer, size_t size);
#line 34 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_free(void* p);
#line 38 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_abs(int32_t value);
#line 42 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_llabs(int64_t value);
#line 46 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_atoi(char* s);
#line 50 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_atoll(char* s);
#line 54 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
double core_c_stdlib_atof(char* s);
#line 58 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_strtoll(char* s, char** end, int32_t radix);
#line 62 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
uint64_t core_c_stdlib_strtoull(char* s, char** end, int32_t radix);
#line 66 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
double core_c_stdlib_strtod(char* s, char** end);
#line 70 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_rand(void);
#line 74 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_srand(uint32_t seed);
#line 78 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
char* core_c_stdlib_getenv(char* name);
#line 82 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_system(char* command);
#line 86 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_exit(int32_t code);
#line 90 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_abort(void);


void core_c_stdlib_initializer(void);

#line 22 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_malloc(size_t size) {
#line 23 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_malloc(size);
}

#line 26 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_calloc(size_t count, size_t size) {
#line 27 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_calloc(count, size);
}

#line 30 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void* core_c_stdlib_realloc(void* buffer, size_t size) {
#line 31 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_realloc(buffer, size);
}

#line 34 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_free(void* p) {
#line 35 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    core_c_stdlib_c_free(p);
}

#line 38 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_abs(int32_t value) {
#line 39 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_abs(value);
}

#line 42 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_llabs(int64_t value) {
#line 43 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_llabs(value);
}

#line 46 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_atoi(char* s) {
#line 47 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_atoi(s);
}

#line 50 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_atoll(char* s) {
#line 51 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_atoll(s);
}

#line 54 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
double core_c_stdlib_atof(char* s) {
#line 55 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_atof(s);
}

#line 58 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int64_t core_c_stdlib_strtoll(char* s, char** end, int32_t radix) {
#line 59 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_strtoll(s, end, radix);
}

#line 62 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
uint64_t core_c_stdlib_strtoull(char* s, char** end, int32_t radix) {
#line 63 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_strtoull(s, end, radix);
}

#line 66 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
double core_c_stdlib_strtod(char* s, char** end) {
#line 67 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_strtod(s, end);
}

#line 70 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_rand(void) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_rand();
}

#line 74 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_srand(uint32_t seed) {
#line 75 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    core_c_stdlib_c_srand(seed);
}

#line 78 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
char* core_c_stdlib_getenv(char* name) {
#line 79 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_getenv(name);
}

#line 82 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
int32_t core_c_stdlib_system(char* command) {
#line 83 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    return core_c_stdlib_c_system(command);
}

#line 86 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_exit(int32_t code) {
#line 87 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    core_c_stdlib_c_exit(code);
}

#line 90 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
void core_c_stdlib_abort(void) {
#line 91 "/home/andydevs69420/Documents/crowc/release/core/c/stdlib.rv"
    core_c_stdlib_c_abort();
}

void core_c_stdlib_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_c_string
#define MODULE_core_c_string

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif
#include <string.h>
#define core_c_string_c_strlen strlen
#define core_c_string_c_memcpy memcpy
#define core_c_string_c_memmove memmove
#define core_c_string_c_memset memset
#define core_c_string_c_memcmp memcmp
#define core_c_string_c_memchr memchr
#define core_c_string_c_strcmp strcmp
#define core_c_string_c_strncmp strncmp
#define core_c_string_c_strcoll strcoll
#define core_c_string_c_strchr strchr
#define core_c_string_c_strrchr strrchr
#define core_c_string_c_strstr strstr
#define core_c_string_c_strpbrk strpbrk
#define core_c_string_c_strspn strspn
#define core_c_string_c_strcspn strcspn
#define core_c_string_c_strcpy strcpy
#define core_c_string_c_strncpy strncpy
#define core_c_string_c_strcat strcat
#define core_c_string_c_strncat strncat
#define core_c_string_c_strtok strtok
#define core_c_string_c_strerror strerror




#line 25 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strlen(char* s);
#line 29 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memcpy(void* dst, void* src, size_t n);
#line 33 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memmove(void* dst, void* src, size_t n);
#line 37 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memset(void* dst, int32_t value, size_t n);
#line 41 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_memcmp(void* left, void* right, size_t n);
#line 45 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memchr(void* s, int32_t value, size_t n);
#line 49 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strcmp(char* s1, char* s2);
#line 53 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strncmp(char* s1, char* s2, size_t n);
#line 57 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strcoll(char* s1, char* s2);
#line 61 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strchr(char* s, int32_t character);
#line 65 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strrchr(char* s, int32_t character);
#line 69 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strstr(char* s, char* needle);
#line 73 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strpbrk(char* s, char* accept);
#line 77 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strspn(char* s, char* accept);
#line 81 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strcspn(char* s, char* reject);
#line 85 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strcpy(char* dst, char* src);
#line 89 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strncpy(char* dst, char* src, size_t n);
#line 93 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strcat(char* dst, char* src);
#line 97 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strncat(char* dst, char* src, size_t n);
#line 101 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strtok(char* s, char* delimiters);
#line 105 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strerror(int32_t code);


void core_c_string_initializer(void);

#line 25 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strlen(char* s) {
#line 26 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strlen(s);
}

#line 29 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memcpy(void* dst, void* src, size_t n) {
#line 30 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_memcpy(dst, src, n);
}

#line 33 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memmove(void* dst, void* src, size_t n) {
#line 34 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_memmove(dst, src, n);
}

#line 37 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memset(void* dst, int32_t value, size_t n) {
#line 38 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_memset(dst, value, n);
}

#line 41 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_memcmp(void* left, void* right, size_t n) {
#line 42 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_memcmp(left, right, n);
}

#line 45 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
void* core_c_string_memchr(void* s, int32_t value, size_t n) {
#line 46 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_memchr(s, value, n);
}

#line 49 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strcmp(char* s1, char* s2) {
#line 50 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strcmp(s1, s2);
}

#line 53 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strncmp(char* s1, char* s2, size_t n) {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strncmp(s1, s2, n);
}

#line 57 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
int32_t core_c_string_strcoll(char* s1, char* s2) {
#line 58 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strcoll(s1, s2);
}

#line 61 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strchr(char* s, int32_t character) {
#line 62 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strchr(s, character);
}

#line 65 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strrchr(char* s, int32_t character) {
#line 66 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strrchr(s, character);
}

#line 69 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strstr(char* s, char* needle) {
#line 70 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strstr(s, needle);
}

#line 73 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strpbrk(char* s, char* accept) {
#line 74 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strpbrk(s, accept);
}

#line 77 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strspn(char* s, char* accept) {
#line 78 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strspn(s, accept);
}

#line 81 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
size_t core_c_string_strcspn(char* s, char* reject) {
#line 82 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strcspn(s, reject);
}

#line 85 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strcpy(char* dst, char* src) {
#line 86 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strcpy(dst, src);
}

#line 89 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strncpy(char* dst, char* src, size_t n) {
#line 90 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strncpy(dst, src, n);
}

#line 93 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strcat(char* dst, char* src) {
#line 94 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strcat(dst, src);
}

#line 97 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strncat(char* dst, char* src, size_t n) {
#line 98 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strncat(dst, src, n);
}

#line 101 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strtok(char* s, char* delimiters) {
#line 102 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strtok(s, delimiters);
}

#line 105 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
char* core_c_string_strerror(int32_t code) {
#line 106 "/home/andydevs69420/Documents/crowc/release/core/c/string.rv"
    return core_c_string_c_strerror(code);
}

void core_c_string_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_c_stdio
#define MODULE_core_c_stdio

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif
#include <stdio.h>
#define core_c_stdio_c_fopen fopen
#define core_c_stdio_c_printf printf
#define core_c_stdio_c_fclose fclose
#define core_c_stdio_c_fread fread
#define core_c_stdio_c_fwrite fwrite
#define core_c_stdio_c_fgets fgets
#define core_c_stdio_c_fputs fputs
#define core_c_stdio_c_fgetc fgetc
#define core_c_stdio_c_fputc fputc
#define core_c_stdio_c_fflush fflush
#define core_c_stdio_c_feof feof
#define core_c_stdio_c_ferror ferror
#define core_c_stdio_c_clearerr clearerr
#define core_c_stdio_c_rewind rewind
#define core_c_stdio_c_remove remove
#define core_c_stdio_c_rename rename
#define core_c_stdio_c_puts puts
#define core_c_stdio_c_putchar putchar
#define core_c_stdio_c_getchar getchar
#define core_c_stdio_c_perror perror




#line 26 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void* core_c_stdio_fopen(char* path, char* mode);
#line 30 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_printf(char* format, char* value);
#line 34 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fclose(void* stream);
#line 38 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
size_t core_c_stdio_fread(void* buffer, size_t size, size_t count, void* stream);
#line 42 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
size_t core_c_stdio_fwrite(void* buffer, size_t size, size_t count, void* stream);
#line 46 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
char* core_c_stdio_fgets(char* buffer, int32_t size, void* stream);
#line 50 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fputs(char* s, void* stream);
#line 54 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fgetc(void* stream);
#line 58 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fputc(int32_t c, void* stream);
#line 62 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fflush(void* stream);
#line 66 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_feof(void* stream);
#line 70 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_ferror(void* stream);
#line 74 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_clearerr(void* stream);
#line 78 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_rewind(void* stream);
#line 82 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_remove(char* path);
#line 86 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_rename(char* old_path, char* new_path);
#line 90 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_puts(char* s);
#line 94 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_putchar(int32_t c);
#line 98 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_getchar(void);
#line 102 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_perror(char* prefix);
#line 106 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_console_write_error_string(char* value);


void core_c_stdio_initializer(void);

#line 26 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void* core_c_stdio_fopen(char* path, char* mode) {
#line 27 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fopen(path, mode);
}

#line 30 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_printf(char* format, char* value) {
#line 31 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_printf(format, value);
}

#line 34 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fclose(void* stream) {
#line 35 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fclose(stream);
}

#line 38 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
size_t core_c_stdio_fread(void* buffer, size_t size, size_t count, void* stream) {
#line 39 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fread(buffer, size, count, stream);
}

#line 42 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
size_t core_c_stdio_fwrite(void* buffer, size_t size, size_t count, void* stream) {
#line 43 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fwrite(buffer, size, count, stream);
}

#line 46 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
char* core_c_stdio_fgets(char* buffer, int32_t size, void* stream) {
#line 47 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fgets(buffer, size, stream);
}

#line 50 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fputs(char* s, void* stream) {
#line 51 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fputs(s, stream);
}

#line 54 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fgetc(void* stream) {
#line 55 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fgetc(stream);
}

#line 58 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fputc(int32_t c, void* stream) {
#line 59 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fputc(c, stream);
}

#line 62 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_fflush(void* stream) {
#line 63 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fflush(stream);
}

#line 66 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_feof(void* stream) {
#line 67 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_feof(stream);
}

#line 70 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_ferror(void* stream) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_ferror(stream);
}

#line 74 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_clearerr(void* stream) {
#line 75 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    core_c_stdio_c_clearerr(stream);
}

#line 78 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_rewind(void* stream) {
#line 79 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    core_c_stdio_c_rewind(stream);
}

#line 82 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_remove(char* path) {
#line 83 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_remove(path);
}

#line 86 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_rename(char* old_path, char* new_path) {
#line 87 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_rename(old_path, new_path);
}

#line 90 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_puts(char* s) {
#line 91 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_puts(s);
}

#line 94 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_putchar(int32_t c) {
#line 95 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_putchar(c);
}

#line 98 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_getchar(void) {
#line 99 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_getchar();
}

#line 102 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
void core_c_stdio_perror(char* prefix) {
#line 103 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    core_c_stdio_c_perror(prefix);
}

#line 106 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
int32_t core_c_stdio_console_write_error_string(char* value) {
#line 107 "/home/andydevs69420/Documents/crowc/release/core/c/stdio.rv"
    return core_c_stdio_c_fputs(value, stderr);
}

void core_c_stdio_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_gpa
#define MODULE_core_gpa

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct core_gpa_FreeNode core_gpa_FreeNode;
typedef struct core_gpa_Slab core_gpa_Slab;
typedef struct core_gpa_Bucket core_gpa_Bucket;
typedef struct core_gpa_GpaAllocHeader core_gpa_GpaAllocHeader;
typedef struct core_gpa_GeneralPurposeAllocator core_gpa_GeneralPurposeAllocator;

typedef struct Array_size_t_9 Array_size_t_9;
typedef struct Array_core_gpa_Bucket_9 Array_core_gpa_Bucket_9;


#line 53 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_construct(core_gpa_GeneralPurposeAllocator* self);
#line 63 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
int32_t core_gpa_GeneralPurposeAllocator_bucket_index_for_size(core_gpa_GeneralPurposeAllocator* self, size_t size);
#line 74 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_live_list_push(core_gpa_GeneralPurposeAllocator* self, core_gpa_GpaAllocHeader* header);
#line 83 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_live_list_remove(core_gpa_GeneralPurposeAllocator* self, core_gpa_GpaAllocHeader* header);
#line 94 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
bool core_gpa_GeneralPurposeAllocator_bucket_grow(core_gpa_GeneralPurposeAllocator* self, size_t bucket_index);
#line 131 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void* core_gpa_GeneralPurposeAllocator_allocate(core_gpa_GeneralPurposeAllocator* self, size_t size);
#line 182 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_release(core_gpa_GeneralPurposeAllocator* self, void* ptr);
#line 223 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void* core_gpa_GeneralPurposeAllocator_resize(core_gpa_GeneralPurposeAllocator* self, void* ptr, size_t new_size);
#line 266 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
size_t core_gpa_GeneralPurposeAllocator_destroy(core_gpa_GeneralPurposeAllocator* self);

#line 9 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
struct core_gpa_FreeNode {
    core_gpa_FreeNode* next;
    bool dynamic;
};

#line 13 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
struct core_gpa_Slab {
    core_gpa_Slab* next;
    void* base;
    bool dynamic;
};

#ifndef CROW_GENERATED_TYPE_size_t
#define CROW_GENERATED_TYPE_size_t
#endif

#line 18 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
struct core_gpa_Bucket {
    size_t slot_payload_size;
    core_gpa_FreeNode* free_list;
    core_gpa_Slab* slabs;
    size_t slots_per_slab;
    bool dynamic;
};

#line 25 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
struct core_gpa_GpaAllocHeader {
    core_gpa_GpaAllocHeader* prev;
    core_gpa_GpaAllocHeader* next;
    size_t size;
    int32_t bucket_index;
    uint32_t magic;
    bool dynamic;
};

#ifndef CROW_GENERATED_TYPE_Array_core_gpa_Bucket_9
#define CROW_GENERATED_TYPE_Array_core_gpa_Bucket_9
struct Array_core_gpa_Bucket_9 {
    core_gpa_Bucket elements[9];
    size_t capacity;
    size_t index;
};

Array_core_gpa_Bucket_9 Array_core_gpa_Bucket_9__create(Array_core_gpa_Bucket_9 i) { return i; }
size_t Array_core_gpa_Bucket_9_length(Array_core_gpa_Bucket_9 i) { return i.capacity; }

#endif

#line 44 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
struct core_gpa_GeneralPurposeAllocator {
    Array_core_gpa_Bucket_9 buckets;
    core_gpa_GpaAllocHeader* live_list;
    size_t live_allocations;
    size_t total_bytes_requested;
    size_t total_bytes_from_os;
    size_t alloc_count;
    size_t free_count;
    bool dynamic;
};

#ifndef CROW_GENERATED_TYPE_Array_size_t_9
#define CROW_GENERATED_TYPE_Array_size_t_9
struct Array_size_t_9 {
    size_t elements[9];
    size_t capacity;
    size_t index;
};

Array_size_t_9 Array_size_t_9__create(Array_size_t_9 i) { return i; }
size_t Array_size_t_9_length(Array_size_t_9 i) { return i.capacity; }

#endif

#ifndef CROW_GENERATED_HELPERS_core_gpa_FreeNode
#define CROW_GENERATED_HELPERS_core_gpa_FreeNode
core_gpa_FreeNode core_gpa_FreeNode__create(core_gpa_FreeNode i) {
    core_gpa_FreeNode instance = i;
    instance.dynamic = false;
    return instance;
}

core_gpa_FreeNode* core_gpa_FreeNode__new(core_gpa_FreeNode i) {
    core_gpa_FreeNode* instance = (core_gpa_FreeNode*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_gpa_FreeNode));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void core_gpa_FreeNode_free(core_gpa_FreeNode* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_GENERATED_HELPERS_core_gpa_Slab
#define CROW_GENERATED_HELPERS_core_gpa_Slab
core_gpa_Slab core_gpa_Slab__create(core_gpa_Slab i) {
    core_gpa_Slab instance = i;
    instance.dynamic = false;
    return instance;
}

core_gpa_Slab* core_gpa_Slab__new(core_gpa_Slab i) {
    core_gpa_Slab* instance = (core_gpa_Slab*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_gpa_Slab));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void core_gpa_Slab_free(core_gpa_Slab* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_GENERATED_HELPERS_core_gpa_Bucket
#define CROW_GENERATED_HELPERS_core_gpa_Bucket
core_gpa_Bucket core_gpa_Bucket__create(core_gpa_Bucket i) {
    core_gpa_Bucket instance = i;
    instance.dynamic = false;
    return instance;
}

core_gpa_Bucket* core_gpa_Bucket__new(core_gpa_Bucket i) {
    core_gpa_Bucket* instance = (core_gpa_Bucket*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_gpa_Bucket));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void core_gpa_Bucket_free(core_gpa_Bucket* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_GENERATED_HELPERS_core_gpa_GpaAllocHeader
#define CROW_GENERATED_HELPERS_core_gpa_GpaAllocHeader
core_gpa_GpaAllocHeader core_gpa_GpaAllocHeader__create(core_gpa_GpaAllocHeader i) {
    core_gpa_GpaAllocHeader instance = i;
    instance.dynamic = false;
    return instance;
}

core_gpa_GpaAllocHeader* core_gpa_GpaAllocHeader__new(core_gpa_GpaAllocHeader i) {
    core_gpa_GpaAllocHeader* instance = (core_gpa_GpaAllocHeader*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_gpa_GpaAllocHeader));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void core_gpa_GpaAllocHeader_free(core_gpa_GpaAllocHeader* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_GENERATED_HELPERS_core_gpa_GeneralPurposeAllocator
#define CROW_GENERATED_HELPERS_core_gpa_GeneralPurposeAllocator
core_gpa_GeneralPurposeAllocator core_gpa_GeneralPurposeAllocator__create(core_gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count) {
core_gpa_GeneralPurposeAllocator instance = {0};
    core_gpa_GeneralPurposeAllocator_construct(&instance);
    if (provided_buckets) instance.buckets = i.buckets;
    if (provided_live_list) instance.live_list = i.live_list;
    if (provided_live_allocations) instance.live_allocations = i.live_allocations;
    if (provided_total_bytes_requested) instance.total_bytes_requested = i.total_bytes_requested;
    if (provided_total_bytes_from_os) instance.total_bytes_from_os = i.total_bytes_from_os;
    if (provided_alloc_count) instance.alloc_count = i.alloc_count;
    if (provided_free_count) instance.free_count = i.free_count;
    instance.dynamic = false;
    return instance;
}

core_gpa_GeneralPurposeAllocator* core_gpa_GeneralPurposeAllocator__new(core_gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count) {
    core_gpa_GeneralPurposeAllocator* instance = (core_gpa_GeneralPurposeAllocator*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_gpa_GeneralPurposeAllocator));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (core_gpa_GeneralPurposeAllocator){0};
    core_gpa_GeneralPurposeAllocator_construct(instance);
    if (provided_buckets) instance->buckets = i.buckets;
    if (provided_live_list) instance->live_list = i.live_list;
    if (provided_live_allocations) instance->live_allocations = i.live_allocations;
    if (provided_total_bytes_requested) instance->total_bytes_requested = i.total_bytes_requested;
    if (provided_total_bytes_from_os) instance->total_bytes_from_os = i.total_bytes_from_os;
    if (provided_alloc_count) instance->alloc_count = i.alloc_count;
    if (provided_free_count) instance->free_count = i.free_count;
    instance->dynamic = true;
    return instance;
}

void core_gpa_GeneralPurposeAllocator_free(core_gpa_GeneralPurposeAllocator* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_ARRAY_HELPERS_Array_size_t_9
#define CROW_ARRAY_HELPERS_Array_size_t_9
#endif

#ifndef CROW_ARRAY_HELPERS_Array_core_gpa_Bucket_9
#define CROW_ARRAY_HELPERS_Array_core_gpa_Bucket_9
#endif

#line 33 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const size_t core_gpa_GPA_NUM_BUCKETS = 9;
#line 34 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const uint32_t core_gpa_GPA_MAGIC_ALIVE = 2702229505;
#line 35 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const uint32_t core_gpa_GPA_MAGIC_FREED = 3735928559;
#line 36 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const size_t core_gpa_GPA_SLOTS_PER_SLAB = 64;
#line 37 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const int32_t core_gpa_GPA_POISON_ALLOC = 170;
#line 38 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
const int32_t core_gpa_GPA_POISON_FREE = 221;
#line 39 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
size_t core_gpa_GPA_HEADER_SIZE;
#line 40 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
Array_size_t_9 core_gpa_GPA_BUCKET_SIZES;
#line 303 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
core_gpa_GeneralPurposeAllocator* core_gpa_runtime_allocator = NULL;

void core_gpa_initializer(void);

#line 53 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_construct(core_gpa_GeneralPurposeAllocator* self) {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_c_string_memset(self, 0, sizeof(core_gpa_GeneralPurposeAllocator));
#line 55 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t index = 0;
#line 56 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (index < core_gpa_GPA_NUM_BUCKETS) {
#line 56 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 57 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->buckets.elements[index].slot_payload_size = core_gpa_GPA_BUCKET_SIZES.elements[index];
#line 58 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->buckets.elements[index].slots_per_slab = core_gpa_GPA_SLOTS_PER_SLAB;
#line 59 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            index++;
        }
    }
}

#line 63 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
int32_t core_gpa_GeneralPurposeAllocator_bucket_index_for_size(core_gpa_GeneralPurposeAllocator* self, size_t size) {
#line 64 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t index = 0;
#line 65 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (index < core_gpa_GPA_NUM_BUCKETS) {
#line 65 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 66 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            if (size <= core_gpa_GPA_BUCKET_SIZES.elements[index]) {
#line 66 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 67 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    return ((int32_t)(index));
                }
            }
#line 69 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            index++;
        }
    }
#line 71 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    return -(1);
}

#line 74 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_live_list_push(core_gpa_GeneralPurposeAllocator* self, core_gpa_GpaAllocHeader* header) {
#line 75 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->prev = NULL;
#line 76 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->next = self->live_list;
#line 77 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (self->live_list != NULL) {
#line 77 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 78 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->live_list->prev = header;
        }
    }
#line 80 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->live_list = header;
}

#line 83 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_live_list_remove(core_gpa_GeneralPurposeAllocator* self, core_gpa_GpaAllocHeader* header) {
#line 84 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->prev != NULL) {
#line 84 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 85 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->prev->next = header->next;
        }
    } else {
#line 86 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 87 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->live_list = header->next;
        }
    }
#line 89 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->next != NULL) {
#line 89 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 90 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->next->prev = header->prev;
        }
    }
}

#line 94 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
bool core_gpa_GeneralPurposeAllocator_bucket_grow(core_gpa_GeneralPurposeAllocator* self, size_t bucket_index) {
#line 95 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_Bucket* bucket = &(self->buckets.elements[bucket_index]);
#line 96 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    const size_t slot_total = core_gpa_GPA_HEADER_SIZE + bucket->slot_payload_size;
#line 97 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    const size_t slab_bytes = slot_total * bucket->slots_per_slab;
#line 98 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    void* const memory = core_c_stdlib_malloc(slab_bytes);
#line 99 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (memory == NULL) {
#line 99 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 100 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return false;
        }
    }
#line 103 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    void* const slab_memory = core_c_stdlib_malloc(sizeof(core_gpa_Slab));
#line 104 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (slab_memory == NULL) {
#line 104 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 105 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdlib_free(memory);
#line 106 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return false;
        }
    }
#line 108 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_Slab* const slab = ((core_gpa_Slab*)(slab_memory));
#line 109 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    slab->base = memory;
#line 110 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    slab->next = bucket->slabs;
#line 111 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    bucket->slabs = slab;
#line 113 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t slot_index = 0;
#line 114 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (slot_index < bucket->slots_per_slab) {
#line 114 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 115 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            uint8_t* const slot = (((uint8_t*)(memory))) + slot_index * slot_total;
#line 116 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_GpaAllocHeader* const header = ((core_gpa_GpaAllocHeader*)(slot));
#line 117 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->magic = core_gpa_GPA_MAGIC_FREED;
#line 118 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->bucket_index = -(2);
#line 120 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            void* const payload = ((void*)((header + 1)));
#line 121 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_FreeNode* const node = ((core_gpa_FreeNode*)(payload));
#line 122 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            node->next = bucket->free_list;
#line 123 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            bucket->free_list = node;
#line 124 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            slot_index++;
        }
    }
#line 127 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->total_bytes_from_os += slab_bytes + sizeof(core_gpa_Slab);
#line 128 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    return true;
}

#line 131 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void* core_gpa_GeneralPurposeAllocator_allocate(core_gpa_GeneralPurposeAllocator* self, size_t size) {
#line 132 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t requested_size = size;
#line 133 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (requested_size == 0) {
#line 133 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 134 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            requested_size = 1;
        }
    }
#line 136 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->alloc_count++;
#line 138 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    const int32_t bucket_index = core_gpa_GeneralPurposeAllocator_bucket_index_for_size(self, requested_size);
#line 139 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (bucket_index == -(1)) {
#line 139 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 140 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            void* const memory = core_c_stdlib_malloc(core_gpa_GPA_HEADER_SIZE + requested_size);
#line 141 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            if (memory == NULL) {
#line 141 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 142 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    return NULL;
                }
            }
#line 144 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_GpaAllocHeader* const header = ((core_gpa_GpaAllocHeader*)(memory));
#line 145 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->size = requested_size;
#line 146 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->bucket_index = -(1);
#line 147 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->magic = core_gpa_GPA_MAGIC_ALIVE;
#line 148 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_GeneralPurposeAllocator_live_list_push(self, header);
#line 150 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->live_allocations++;
#line 151 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->total_bytes_requested += requested_size;
#line 152 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            self->total_bytes_from_os += core_gpa_GPA_HEADER_SIZE + requested_size;
#line 154 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            void* const payload = ((void*)((header + 1)));
#line 155 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_string_memset(payload, core_gpa_GPA_POISON_ALLOC, requested_size);
#line 156 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return payload;
        }
    }
#line 159 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_Bucket* const bucket = &(self->buckets.elements[((size_t)(bucket_index))]);
#line 160 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (bucket->free_list == NULL) {
#line 160 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 161 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            if (!(core_gpa_GeneralPurposeAllocator_bucket_grow(self, ((size_t)(bucket_index))))) {
#line 161 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 162 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    return NULL;
                }
            }
        }
    }
#line 166 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_FreeNode* const node = bucket->free_list;
#line 167 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    bucket->free_list = node->next;
#line 168 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    void* const payload = ((void*)(node));
#line 169 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GpaAllocHeader* const header = ((core_gpa_GpaAllocHeader*)(((((uint8_t*)(payload))) - core_gpa_GPA_HEADER_SIZE)));
#line 171 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->size = requested_size;
#line 172 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->bucket_index = bucket_index;
#line 173 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->magic = core_gpa_GPA_MAGIC_ALIVE;
#line 174 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GeneralPurposeAllocator_live_list_push(self, header);
#line 176 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->live_allocations++;
#line 177 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->total_bytes_requested += requested_size;
#line 178 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_c_string_memset(payload, core_gpa_GPA_POISON_ALLOC, bucket->slot_payload_size);
#line 179 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    return payload;
}

#line 182 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void core_gpa_GeneralPurposeAllocator_release(core_gpa_GeneralPurposeAllocator* self, void* ptr) {
#line 183 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (ptr == NULL) {
#line 183 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 184 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return;
        }
    }
#line 186 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->free_count++;
#line 188 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GpaAllocHeader* const header = ((core_gpa_GpaAllocHeader*)(((((uint8_t*)(ptr))) - core_gpa_GPA_HEADER_SIZE)));
#line 190 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->magic == core_gpa_GPA_MAGIC_FREED) {
#line 190 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 191 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdio_console_write_error_string("[gpa] FATAL: double free detected\n");
#line 194 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdlib_abort();
#line 195 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return;
        }
    }
#line 197 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->magic != core_gpa_GPA_MAGIC_ALIVE) {
#line 197 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 198 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdio_console_write_error_string("[gpa] FATAL: free on invalid or corrupted pointer\n");
#line 201 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdlib_abort();
#line 202 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return;
        }
    }
#line 205 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GeneralPurposeAllocator_live_list_remove(self, header);
#line 206 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->live_allocations--;
#line 207 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    self->total_bytes_requested -= header->size;
#line 209 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->bucket_index == -(1)) {
#line 209 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 210 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->magic = core_gpa_GPA_MAGIC_FREED;
#line 211 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdlib_free(((void*)(header)));
#line 212 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return;
        }
    }
#line 215 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_Bucket* const bucket = &(self->buckets.elements[((size_t)(header->bucket_index))]);
#line 216 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_c_string_memset(ptr, core_gpa_GPA_POISON_FREE, bucket->slot_payload_size);
#line 217 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header->magic = core_gpa_GPA_MAGIC_FREED;
#line 218 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_FreeNode* const node = ((core_gpa_FreeNode*)(ptr));
#line 219 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    node->next = bucket->free_list;
#line 220 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    bucket->free_list = node;
}

#line 223 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
void* core_gpa_GeneralPurposeAllocator_resize(core_gpa_GeneralPurposeAllocator* self, void* ptr, size_t new_size) {
#line 224 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (ptr == NULL) {
#line 224 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 225 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return core_gpa_GeneralPurposeAllocator_allocate(self, new_size);
        }
    }
#line 227 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (new_size == 0) {
#line 227 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 228 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_GeneralPurposeAllocator_release(self, ptr);
#line 229 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return NULL;
        }
    }
#line 232 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GpaAllocHeader* const header = ((core_gpa_GpaAllocHeader*)(((((uint8_t*)(ptr))) - core_gpa_GPA_HEADER_SIZE)));
#line 234 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->magic != core_gpa_GPA_MAGIC_ALIVE) {
#line 234 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 235 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdio_console_write_error_string("[gpa] FATAL: realloc on invalid pointer\n");
#line 238 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdlib_abort();
#line 239 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return NULL;
        }
    }
#line 242 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->bucket_index >= 0 && new_size <= self->buckets.elements[((size_t)(header->bucket_index))].slot_payload_size) {
#line 243 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 244 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            if (new_size >= header->size) {
#line 244 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 245 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    self->total_bytes_requested += new_size - header->size;
                }
            } else {
#line 246 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 247 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    self->total_bytes_requested -= header->size - new_size;
                }
            }
#line 249 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header->size = new_size;
#line 250 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return ptr;
        }
    }
#line 253 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    void* const new_ptr = core_gpa_GeneralPurposeAllocator_allocate(self, new_size);
#line 254 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (new_ptr == NULL) {
#line 254 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 255 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            return NULL;
        }
    }
#line 257 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t copy_size = new_size;
#line 258 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    if (header->size < new_size) {
#line 258 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 259 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            copy_size = header->size;
        }
    }
#line 261 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_c_string_memcpy(new_ptr, ptr, copy_size);
#line 262 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GeneralPurposeAllocator_release(self, ptr);
#line 263 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    return new_ptr;
}

#line 266 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
size_t core_gpa_GeneralPurposeAllocator_destroy(core_gpa_GeneralPurposeAllocator* self) {
#line 267 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t leaks = 0;
#line 268 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_gpa_GpaAllocHeader* header = self->live_list;
#line 269 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (header != NULL) {
#line 269 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 270 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            leaks++;
#line 271 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_c_stdio_console_write_error_string("[gpa] LEAK: outstanding allocation\n");
#line 272 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header = header->next;
        }
    }
#line 275 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    header = self->live_list;
#line 276 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (header != NULL) {
#line 276 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 277 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_GpaAllocHeader* const next = header->next;
#line 278 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            if (header->bucket_index == -(1)) {
#line 278 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 279 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    core_c_stdlib_free(((void*)(header)));
                }
            }
#line 281 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            header = next;
        }
    }
#line 284 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    size_t bucket_index = 0;
#line 285 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    while (bucket_index < core_gpa_GPA_NUM_BUCKETS) {
#line 285 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
        {
#line 286 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            core_gpa_Slab* slab = self->buckets.elements[bucket_index].slabs;
#line 287 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            while (slab != NULL) {
#line 287 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                {
#line 288 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    core_gpa_Slab* const next = slab->next;
#line 289 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    core_c_stdlib_free(slab->base);
#line 290 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    core_c_stdlib_free(((void*)(slab)));
#line 291 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
                    slab = next;
                }
            }
#line 293 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
            bucket_index++;
        }
    }
#line 296 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    core_c_string_memset(((void*)(self)), 0, sizeof(core_gpa_GeneralPurposeAllocator));
#line 297 "/home/andydevs69420/Documents/crowc/release/core/gpa.rv"
    return leaks;
}

void core_gpa_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
    core_gpa_GPA_HEADER_SIZE = sizeof(core_gpa_GpaAllocHeader);
    core_gpa_GPA_BUCKET_SIZES = Array_size_t_9__create((Array_size_t_9){ .capacity = 9, .index = 9, .elements = {16, 32, 64, 128, 256, 512, 1024, 2048, 4096} });
}

#endif

#ifndef MODULE_core_crow_mem
#define MODULE_core_crow_mem

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 8 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void* core_crow_mem_allocate(size_t size);
#line 12 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void* core_crow_mem_resize(void* ptr, size_t new_size);
#line 16 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void core_crow_mem_free(void* ptr);

#line 6 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
core_gpa_GeneralPurposeAllocator* core_crow_mem_GLOBAL_ALLOCATOR;

void core_crow_mem_initializer(void);

#line 8 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void* core_crow_mem_allocate(size_t size) {
#line 9 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
    return core_gpa_GeneralPurposeAllocator_allocate(core_crow_mem_GLOBAL_ALLOCATOR, size);
}

#line 12 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void* core_crow_mem_resize(void* ptr, size_t new_size) {
#line 13 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
    return core_gpa_GeneralPurposeAllocator_resize(core_crow_mem_GLOBAL_ALLOCATOR, ptr, new_size);
}

#line 16 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
void core_crow_mem_free(void* ptr) {
#line 17 "/home/andydevs69420/Documents/crowc/release/core/crow/mem.rv"
    core_gpa_GeneralPurposeAllocator_release(core_crow_mem_GLOBAL_ALLOCATOR, ptr);
}

void core_crow_mem_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
    core_crow_mem_GLOBAL_ALLOCATOR = core_gpa_runtime_allocator;
}

#endif

#ifndef MODULE_core_io
#define MODULE_core_io

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 5 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_print(char* s);
#line 9 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_println(char* s);
#line 13 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
char* core_io_scan(char* prompt);
#line 56 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_free_string(char* s);


void core_io_initializer(void);

#line 5 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_print(char* s) {
#line 6 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    core_c_stdio_printf("%s", s);
}

#line 9 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_println(char* s) {
#line 10 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    core_c_stdio_printf("%s\n", s);
}

#line 13 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
char* core_io_scan(char* prompt) {
#line 14 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    core_io_print(prompt);
#line 15 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    core_c_stdio_fflush(NULL);
#line 17 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    size_t capacity = 16;
#line 18 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    char* buffer = core_crow_mem_allocate(capacity);
#line 19 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    if (buffer == NULL) {
#line 19 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
        {
#line 20 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            return NULL;
        }
    }
#line 23 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    char* result = buffer;
#line 24 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    buffer[0] = '\000';
#line 26 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    size_t length = 0;
#line 27 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    int32_t character = core_c_stdio_getchar();
#line 28 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    while (character != -(1) && character != 10) {
#line 28 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
        {
#line 29 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            if (length + 1 >= capacity) {
#line 29 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                {
#line 30 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    size_t new_capacity = capacity * 2;
#line 31 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    if (new_capacity <= capacity) {
#line 31 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                        {
#line 32 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                            core_crow_mem_free(buffer);
#line 33 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                            return NULL;
                        }
                    }
#line 36 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    void* allocated = core_crow_mem_resize(buffer, new_capacity);
#line 37 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    if (allocated == NULL) {
#line 37 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                        {
#line 38 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                            core_crow_mem_free(buffer);
#line 39 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                            return NULL;
                        }
                    }
#line 42 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    buffer = allocated;
#line 43 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    result = buffer;
#line 44 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
                    capacity = new_capacity;
                }
            }
#line 47 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            buffer[length] = ((char)(character));
#line 48 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            length++;
#line 49 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            buffer[length] = '\000';
#line 50 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
            character = core_c_stdio_getchar();
        }
    }
#line 53 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    return result;
}

#line 56 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
void core_io_free_string(char* s) {
#line 57 "/home/andydevs69420/Documents/crowc/release/core/io.rv"
    core_crow_mem_free(s);
}

void core_io_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_file
#define MODULE_core_file

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct core_file_File core_file_File;



#line 7 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
char* core_file_read_file(char* path);
#line 75 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_construct(core_file_File* self);
#line 80 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_read(core_file_File* self);
#line 87 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_destroy(core_file_File* self);
#line 97 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
core_file_File core_file_file(char* path);

#line 71 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
struct core_file_File {
    char* file_path;
    char* file_data;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_core_file_File
#define CROW_GENERATED_HELPERS_core_file_File
core_file_File core_file_File__create(core_file_File i, bool provided_file_path, bool provided_file_data) {
core_file_File instance = {0};
    core_file_File_construct(&instance);
    if (provided_file_path) instance.file_path = i.file_path;
    if (provided_file_data) instance.file_data = i.file_data;
    instance.dynamic = false;
    return instance;
}

core_file_File* core_file_File__new(core_file_File i, bool provided_file_path, bool provided_file_data) {
    core_file_File* instance = (core_file_File*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_file_File));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (core_file_File){0};
    core_file_File_construct(instance);
    if (provided_file_path) instance->file_path = i.file_path;
    if (provided_file_data) instance->file_data = i.file_data;
    instance->dynamic = true;
    return instance;
}

void core_file_File_free(core_file_File* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif


void core_file_initializer(void);

#line 7 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
char* core_file_read_file(char* path) {
#line 8 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    void* stream = core_c_stdio_fopen(path, "rb");
#line 9 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (stream == NULL) {
#line 9 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 10 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return NULL;
        }
    }
#line 13 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    size_t chunk = 4096;
#line 14 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    char* buffer = core_crow_mem_allocate(chunk);
#line 15 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (buffer == NULL) {
#line 15 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 16 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_c_stdio_fclose(stream);
#line 17 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return NULL;
        }
    }
#line 21 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    size_t first = core_c_stdio_fread(buffer, 1, chunk, stream);
#line 22 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    size_t size = first;
#line 23 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    size_t count = first;
#line 25 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    while (count == chunk) {
#line 25 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 26 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            count = core_c_stdio_fread(buffer, 1, chunk, stream);
#line 27 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            size += count;
        }
    }
#line 30 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (core_c_stdio_ferror(stream) != 0) {
#line 30 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 31 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_crow_mem_free(buffer);
#line 32 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_c_stdio_fclose(stream);
#line 33 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return NULL;
        }
    }
#line 37 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (first < chunk) {
#line 37 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 38 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_c_stdio_fclose(stream);
#line 39 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            void* exact = core_crow_mem_resize(buffer, size + 1);
#line 40 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            if (exact == NULL) {
#line 40 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
                {
#line 41 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
                    core_crow_mem_free(buffer);
#line 42 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
                    return NULL;
                }
            }
#line 44 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            buffer = exact;
#line 45 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            buffer[size] = '\000';
#line 46 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return buffer;
        }
    }
#line 50 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    core_crow_mem_free(buffer);
#line 51 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    buffer = core_crow_mem_allocate(size + 1);
#line 52 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (buffer == NULL) {
#line 52 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 53 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_c_stdio_fclose(stream);
#line 54 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return NULL;
        }
    }
#line 58 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    core_c_stdio_rewind(stream);
#line 59 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    size_t bytes_read = core_c_stdio_fread(buffer, 1, size, stream);
#line 60 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    core_c_stdio_fclose(stream);
#line 62 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (bytes_read != size) {
#line 62 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        {
#line 63 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            core_crow_mem_free(buffer);
#line 64 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
            return NULL;
        }
    }
#line 67 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    buffer[size] = '\000';
#line 68 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    return buffer;
}

#line 75 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_construct(core_file_File* self) {
#line 76 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_path = NULL;
#line 77 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_data = NULL;
}

#line 80 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_read(core_file_File* self) {
#line 81 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (self == NULL) {
#line 81 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        return;
    }
#line 82 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    if (self->file_data != NULL) {
#line 82 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
        core_crow_mem_free(self->file_data);
    }
#line 83 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_data = NULL;
#line 84 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_data = core_file_read_file(self->file_path);
}

#line 87 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
void core_file_File_destroy(core_file_File* self) {
#line 88 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    core_crow_mem_free(self->file_data);
#line 89 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_path = NULL;
#line 90 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    self->file_data = NULL;
}

#line 97 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
core_file_File core_file_file(char* path) {
#line 98 "/home/andydevs69420/Documents/crowc/release/core/file.rv"
    return core_file_File__create((core_file_File){.file_path = path}, true, false);
}

void core_file_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_extern_extern
#define MODULE_core_extern_extern

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif
#include "./core/extern/extern.h"




#line 22 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_glob_sources(char* pattern, void** matches);
#line 26 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
void core_extern_extern_glob_free(void* matches);
#line 30 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_process_run(char* path);
#line 34 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_absolute_path(char* path);
#line 38 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_create_parent_directories(char* path);
#line 42 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_runtime_rpath_option(void);
#line 48 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_i32_to_string(int32_t value);
#line 52 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_i64_to_string(int64_t value);
#line 56 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_u32_to_string(uint32_t value);
#line 60 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_u64_to_string(uint64_t value);
#line 64 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_usize_to_string(size_t value);
#line 68 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_f32_to_string(float value);
#line 72 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_f64_to_string(double value);


void core_extern_extern_initializer(void);

#line 22 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_glob_sources(char* pattern, void** matches) {
#line 23 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_glob_sources(pattern, matches);
}

#line 26 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
void core_extern_extern_glob_free(void* matches) {
#line 27 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    crowc_glob_free(matches);
}

#line 30 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_process_run(char* path) {
#line 31 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_process_run(path);
}

#line 34 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_absolute_path(char* path) {
#line 35 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_absolute_path(path);
}

#line 38 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
int32_t core_extern_extern_create_parent_directories(char* path) {
#line 39 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_create_parent_directories(path);
}

#line 42 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_runtime_rpath_option(void) {
#line 43 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_runtime_rpath_option();
}

#line 48 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_i32_to_string(int32_t value) {
#line 49 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_i32_to_string(value);
}

#line 52 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_i64_to_string(int64_t value) {
#line 53 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_i64_to_string(value);
}

#line 56 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_u32_to_string(uint32_t value) {
#line 57 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_u32_to_string(value);
}

#line 60 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_u64_to_string(uint64_t value) {
#line 61 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_u64_to_string(value);
}

#line 64 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_usize_to_string(size_t value) {
#line 65 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_usize_to_string(value);
}

#line 68 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_f32_to_string(float value) {
#line 69 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_f32_to_string(value);
}

#line 72 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
char* core_extern_extern_f64_to_string(double value) {
#line 73 "/home/andydevs69420/Documents/crowc/release/core/extern/extern.rv"
    return crowc_strconv_f64_to_string(value);
}

void core_extern_extern_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_path
#define MODULE_core_path

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 21 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_absolute(char* path);
#line 25 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_create_parent_directories(char* path);
#line 29 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_runtime_rpath_option(void);
#line 39 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_length_of(char* value);
#line 43 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_sep(char ch);
#line 48 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_slice(char* value, int32_t start, int32_t end);
#line 61 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_duplicate(char* value);
#line 66 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_trimmed_end(char* value);
#line 75 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_component_start(char* value, int32_t end);
#line 85 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_dot_index(char* name);
#line 105 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_absolute(char* value);
#line 109 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_relative(char* value);
#line 114 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_basename(char* value);
#line 125 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_dirname(char* value);
#line 148 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_extension(char* value);
#line 160 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_stem(char* value);
#line 175 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_has_extension(char* value);
#line 188 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_join(char* left, char* right);
#line 228 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_normalize(char* value);

#line 33 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
const char core_path_separator = '/';

void core_path_initializer(void);

#line 21 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_absolute(char* path) {
#line 22 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_extern_extern_absolute_path(path);
}

#line 25 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_create_parent_directories(char* path) {
#line 26 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_extern_extern_create_parent_directories(path) != 0;
}

#line 29 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_runtime_rpath_option(void) {
#line 30 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_extern_extern_runtime_rpath_option();
}

#line 39 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_length_of(char* value) {
#line 40 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return ((int32_t)(core_c_string_strlen(value)));
}

#line 43 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_sep(char ch) {
#line 44 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return ch == '/' || ch == '\\';
}

#line 48 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_slice(char* value, int32_t start, int32_t end) {
#line 49 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t count = end > start ? end - start : 0;
#line 50 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* out = core_crow_mem_allocate(((size_t)((count + 1))));
#line 51 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (out == NULL) {
#line 51 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 52 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return NULL;
        }
    }
#line 54 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        int32_t index = 0;
    for (; index < count; index++) {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 55 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[index] = value[start + index];
        }
    }
    }
#line 57 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    out[count] = '\000';
#line 58 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return ((char*)(out));
}

#line 61 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_duplicate(char* value) {
#line 62 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_path_slice(value, 0, core_path_length_of(value));
}

#line 66 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_trimmed_end(char* value) {
#line 67 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t end = core_path_length_of(value);
#line 68 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    while (end > 0 && core_path_is_sep(value[end - 1])) {
#line 68 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 69 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            end--;
        }
    }
#line 71 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return end;
}

#line 75 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_component_start(char* value, int32_t end) {
#line 76 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t start = end;
#line 77 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    while (start > 0 && !(core_path_is_sep(value[start - 1]))) {
#line 77 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 78 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            start--;
        }
    }
#line 80 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return start;
}

#line 85 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
int32_t core_path_dot_index(char* name) {
#line 86 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t size = core_path_length_of(name);
#line 87 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (core_c_string_strcmp(name, "..") == 0) {
#line 87 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 88 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return -(1);
        }
    }
#line 90 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t index = size - 1;
#line 91 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    while (index > 0) {
#line 91 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 92 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            if (name[index] == '.') {
#line 92 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 93 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    return index;
                }
            }
#line 95 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            index--;
        }
    }
#line 97 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return -(1);
}

#line 105 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_absolute(char* value) {
#line 106 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return value != NULL && core_path_length_of(value) > 0 && core_path_is_sep(value[0]);
}

#line 109 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_is_relative(char* value) {
#line 110 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return !(core_path_is_absolute(value));
}

#line 114 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_basename(char* value) {
#line 115 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t size = core_path_length_of(value);
#line 116 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t end = core_path_trimmed_end(value);
#line 117 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (end == 0) {
#line 117 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 118 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return core_path_slice(value, 0, size > 0 ? 1 : 0);
        }
    }
#line 120 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_path_slice(value, core_path_component_start(value, end), end);
}

#line 125 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_dirname(char* value) {
#line 126 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t size = core_path_length_of(value);
#line 127 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t end = core_path_trimmed_end(value);
#line 128 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (end == 0) {
#line 128 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 129 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return size > 0 ? core_path_slice(value, 0, 1) : core_path_duplicate(".");
        }
    }
#line 132 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t start = core_path_component_start(value, end);
#line 133 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (start == 0) {
#line 133 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 134 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return core_path_duplicate(".");
        }
    }
#line 137 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t cut = start;
#line 138 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    while (cut > 0 && core_path_is_sep(value[cut - 1])) {
#line 138 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 139 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            cut--;
        }
    }
#line 141 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (cut == 0) {
#line 141 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 142 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return core_path_slice(value, 0, 1);
        }
    }
#line 144 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return core_path_slice(value, 0, cut);
}

#line 148 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_extension(char* value) {
#line 149 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* name = core_path_basename(value);
#line 150 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (name == NULL) {
#line 150 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 151 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return NULL;
        }
    }
#line 153 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t dot = core_path_dot_index(name);
#line 154 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* result = dot < 0 ? core_path_duplicate("") : core_path_slice(name, dot, core_path_length_of(name));
#line 155 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    core_crow_mem_free(name);
#line 156 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return result;
}

#line 160 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_stem(char* value) {
#line 161 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* name = core_path_basename(value);
#line 162 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (name == NULL) {
#line 162 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 163 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return NULL;
        }
    }
#line 165 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t dot = core_path_dot_index(name);
#line 166 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (dot < 0) {
#line 166 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 167 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return name;
        }
    }
#line 169 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* result = core_path_slice(name, 0, dot);
#line 170 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    core_crow_mem_free(name);
#line 171 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return result;
}

#line 175 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
bool core_path_has_extension(char* value) {
#line 176 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* name = core_path_basename(value);
#line 177 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (name == NULL) {
#line 177 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 178 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return false;
        }
    }
#line 180 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    bool found = core_path_dot_index(name) >= 0;
#line 181 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    core_crow_mem_free(name);
#line 182 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return found;
}

#line 188 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_join(char* left, char* right) {
#line 189 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t left_size = core_path_length_of(left);
#line 190 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t right_size = core_path_length_of(right);
#line 192 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (left_size == 0 || core_path_is_absolute(right)) {
#line 192 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 193 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return core_path_duplicate(right);
        }
    }
#line 195 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (right_size == 0) {
#line 195 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 196 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return core_path_duplicate(left);
        }
    }
#line 199 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    bool need_sep = !(core_path_is_sep(left[left_size - 1]));
#line 200 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t total = left_size + right_size + (need_sep ? 1 : 0);
#line 202 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* out = core_crow_mem_allocate(((size_t)((total + 1))));
#line 203 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (out == NULL) {
#line 203 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 204 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return NULL;
        }
    }
#line 207 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t cursor = 0;
#line 208 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    {
#line 208 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        int32_t index = 0;
    for (; index < left_size; index++) {
#line 208 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 209 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[cursor] = left[index];
#line 210 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            cursor++;
        }
    }
    }
#line 212 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (need_sep) {
#line 212 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 213 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[cursor] = '/';
#line 214 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            cursor++;
        }
    }
#line 216 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    {
#line 216 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        int32_t index = 0;
    for (; index < right_size; index++) {
#line 216 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 217 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[cursor] = right[index];
#line 218 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            cursor++;
        }
    }
    }
#line 220 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    out[cursor] = '\000';
#line 221 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return ((char*)(out));
}

#line 228 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
char* core_path_normalize(char* value) {
#line 229 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t size = core_path_length_of(value);
#line 230 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    char* out = core_crow_mem_allocate(((size_t)((size + 2))));
#line 231 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (out == NULL) {
#line 231 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 232 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            return NULL;
        }
    }
#line 235 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    bool absolute = size > 0 && core_path_is_sep(value[0]);
#line 236 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t floor = 0;
#line 237 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t used = 0;
#line 238 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (absolute) {
#line 238 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 239 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[0] = '/';
#line 240 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            used = 1;
#line 241 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            floor = 1;
        }
    }
#line 244 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    int32_t index = 0;
#line 245 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    while (index < size) {
#line 245 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 246 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            while (index < size && core_path_is_sep(value[index])) {
#line 246 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 247 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    index++;
                }
            }
#line 249 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            if (index >= size) {
#line 249 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 250 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    break;
                }
            }
#line 253 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            int32_t start = index;
#line 254 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            while (index < size && !(core_path_is_sep(value[index]))) {
#line 254 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 255 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    index++;
                }
            }
#line 257 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            int32_t end = index;
#line 258 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            int32_t width = end - start;
#line 261 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            if (width == 1 && value[start] == '.') {
#line 261 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 262 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    continue;
                }
            }
#line 266 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            if (width == 2 && value[start] == '.' && value[start + 1] == '.') {
#line 266 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 267 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    int32_t last = used;
#line 268 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    while (last > floor && out[last - 1] != '/') {
#line 268 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                        {
#line 269 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                            last--;
                        }
                    }
#line 271 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    bool has_component = used > floor;
#line 272 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    bool last_is_parent = has_component && (used - last) == 2 && out[last] == '.' && out[last + 1] == '.';
#line 277 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    if (has_component && !(last_is_parent)) {
#line 277 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                        {
#line 278 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                            used = last > floor ? last - 1 : floor;
                        }
                    } else {
#line 279 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                        if (!(absolute)) {
#line 279 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                            {
#line 280 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                if (used > floor) {
#line 280 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                    {
#line 281 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                        out[used] = '/';
#line 282 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                        used++;
                                    }
                                }
#line 284 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                out[used] = '.';
#line 285 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                out[used + 1] = '.';
#line 286 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                                used += 2;
                            }
                        }
                    }
#line 288 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    continue;
                }
            }
#line 292 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            if (used > floor) {
#line 292 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 293 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    out[used] = '/';
#line 294 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    used++;
                }
            }
#line 296 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            {
#line 296 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                int32_t k = start;
            for (; k < end; k++) {
#line 296 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                {
#line 297 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    out[used] = value[k];
#line 298 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
                    used++;
                }
            }
            }
        }
    }
#line 302 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    if (used == 0) {
#line 302 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
        {
#line 303 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            out[0] = '.';
#line 304 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
            used = 1;
        }
    }
#line 306 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    out[used] = '\000';
#line 307 "/home/andydevs69420/Documents/crowc/release/core/path.rv"
    return ((char*)(out));
}

void core_path_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_position
#define MODULE_position

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct position_Position position_Position;



#line 10 "/home/andydevs69420/Documents/crowc/bootstrapv2/position.rv"
position_Position position_create_position(uint32_t line, uint32_t colm);

#line 5 "/home/andydevs69420/Documents/crowc/bootstrapv2/position.rv"
struct position_Position {
    uint32_t line;
    uint32_t colm;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_position_Position
#define CROW_GENERATED_HELPERS_position_Position
position_Position position_Position__create(position_Position i) {
    position_Position instance = i;
    instance.dynamic = false;
    return instance;
}

position_Position* position_Position__new(position_Position i) {
    position_Position* instance = (position_Position*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(position_Position));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void position_Position_free(position_Position* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif


void position_initializer(void);

#line 10 "/home/andydevs69420/Documents/crowc/bootstrapv2/position.rv"
position_Position position_create_position(uint32_t line, uint32_t colm) {
#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/position.rv"
    return position_Position__create((position_Position){.line = line, .colm = colm});
}

void position_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_token
#define MODULE_token

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct token_Token token_Token;




#line 14 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
struct token_Token {
    uint8_t kind;
    char* value;
    position_Position pos;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_token_Token
#define CROW_GENERATED_HELPERS_token_Token
token_Token token_Token__create(token_Token i) {
    token_Token instance = i;
    instance.dynamic = false;
    return instance;
}

token_Token* token_Token__new(token_Token i) {
    token_Token* instance = (token_Token*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(token_Token));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void token_Token_free(token_Token* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#line 5 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_KEY = 0;
#line 6 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_IDN = 1;
#line 7 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_INT = 2;
#line 8 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_NUM = 3;
#line 9 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_STR = 4;
#line 10 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_SYM = 5;
#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/token.rv"
const uint8_t token_TK_EOF = 6;

void token_initializer(void);

void token_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_source
#define MODULE_source

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct source_Source source_Source;



#line 8 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
void source_Source_destroy(source_Source* self);

#line 4 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
struct source_Source {
    char* path;
    char* content;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_source_Source
#define CROW_GENERATED_HELPERS_source_Source
source_Source source_Source__create(source_Source i) {
    source_Source instance = i;
    instance.dynamic = false;
    return instance;
}

source_Source* source_Source__new(source_Source i) {
    source_Source* instance = (source_Source*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(source_Source));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

void source_Source_free(source_Source* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif


void source_initializer(void);

#line 8 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
void source_Source_destroy(source_Source* self) {
#line 9 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
    core_crow_mem_free(self->content);
#line 10 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
    self->path = NULL;
#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/source.rv"
    self->content = NULL;
}

void source_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_stringbuilder
#define MODULE_core_stringbuilder

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct core_stringbuilder_StringBuilder core_stringbuilder_StringBuilder;



#line 33 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_construct(core_stringbuilder_StringBuilder* self);
#line 53 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_destroy(core_stringbuilder_StringBuilder* self);
#line 70 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char* core_stringbuilder_StringBuilder_to_string(core_stringbuilder_StringBuilder* self);
#line 91 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
core_stringbuilder_StringBuilder core_stringbuilder_StringBuilder_clone(core_stringbuilder_StringBuilder* self);
#line 120 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
size_t core_stringbuilder_StringBuilder_length(core_stringbuilder_StringBuilder* self);
#line 128 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
size_t core_stringbuilder_StringBuilder_capacity(core_stringbuilder_StringBuilder* self);
#line 136 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_is_empty(core_stringbuilder_StringBuilder* self);
#line 146 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char core_stringbuilder_StringBuilder_char_at(core_stringbuilder_StringBuilder* self, size_t index);
#line 160 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_set_char_at(core_stringbuilder_StringBuilder* self, size_t index, char c);
#line 182 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append(core_stringbuilder_StringBuilder* self, char* s);
#line 218 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_char(core_stringbuilder_StringBuilder* self, char c);
#line 237 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_int(core_stringbuilder_StringBuilder* self, int32_t value);
#line 280 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_bool(core_stringbuilder_StringBuilder* self, bool value);
#line 301 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_insert(core_stringbuilder_StringBuilder* self, size_t index, char* s);
#line 351 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_delete_range(core_stringbuilder_StringBuilder* self, size_t start, size_t end);
#line 372 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_delete_char_at(core_stringbuilder_StringBuilder* self, size_t index);
#line 382 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_truncate(core_stringbuilder_StringBuilder* self, size_t new_length);
#line 397 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_clear(core_stringbuilder_StringBuilder* self);
#line 420 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_replace_all(core_stringbuilder_StringBuilder* self, char* old, char* replacement);
#line 485 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_reverse(core_stringbuilder_StringBuilder* self);
#line 504 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_trim(core_stringbuilder_StringBuilder* self);
#line 528 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_to_upper_case(core_stringbuilder_StringBuilder* self);
#line 546 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_to_lower_case(core_stringbuilder_StringBuilder* self);
#line 572 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_index_of(core_stringbuilder_StringBuilder* self, char* s);
#line 589 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_index_of_char(core_stringbuilder_StringBuilder* self, char c);
#line 611 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_last_index_of(core_stringbuilder_StringBuilder* self, char* s);
#line 638 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_contains(core_stringbuilder_StringBuilder* self, char* s);
#line 648 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_starts_with(core_stringbuilder_StringBuilder* self, char* s);
#line 668 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_ends_with(core_stringbuilder_StringBuilder* self, char* s);
#line 692 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_equals(core_stringbuilder_StringBuilder* self, char* other);
#line 712 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_compare_to(core_stringbuilder_StringBuilder* self, char* other);
#line 739 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char* core_stringbuilder_StringBuilder_substring(core_stringbuilder_StringBuilder* self, size_t start, size_t end);
#line 765 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_reserve(core_stringbuilder_StringBuilder* self, size_t additional);
#line 775 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_shrink_to_fit(core_stringbuilder_StringBuilder* self);
#line 802 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_ensure_capacity(core_stringbuilder_StringBuilder* self, size_t required);
#line 828 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_is_space(core_stringbuilder_StringBuilder* self, char c);
#line 839 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_owns(core_stringbuilder_StringBuilder* self, char* p);

#line 20 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
struct core_stringbuilder_StringBuilder {
    char* buffer;
    size_t len;
    size_t buffer_capacity;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_core_stringbuilder_StringBuilder
#define CROW_GENERATED_HELPERS_core_stringbuilder_StringBuilder
core_stringbuilder_StringBuilder core_stringbuilder_StringBuilder__create(core_stringbuilder_StringBuilder i, bool provided_buffer, bool provided_len, bool provided_buffer_capacity) {
core_stringbuilder_StringBuilder instance = {0};
    core_stringbuilder_StringBuilder_construct(&instance);
    if (provided_buffer) instance.buffer = i.buffer;
    if (provided_len) instance.len = i.len;
    if (provided_buffer_capacity) instance.buffer_capacity = i.buffer_capacity;
    instance.dynamic = false;
    return instance;
}

core_stringbuilder_StringBuilder* core_stringbuilder_StringBuilder__new(core_stringbuilder_StringBuilder i, bool provided_buffer, bool provided_len, bool provided_buffer_capacity) {
    core_stringbuilder_StringBuilder* instance = (core_stringbuilder_StringBuilder*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_stringbuilder_StringBuilder));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (core_stringbuilder_StringBuilder){0};
    core_stringbuilder_StringBuilder_construct(instance);
    if (provided_buffer) instance->buffer = i.buffer;
    if (provided_len) instance->len = i.len;
    if (provided_buffer_capacity) instance->buffer_capacity = i.buffer_capacity;
    instance->dynamic = true;
    return instance;
}

void core_stringbuilder_StringBuilder_free(core_stringbuilder_StringBuilder* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif


void core_stringbuilder_initializer(void);

#line 33 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_construct(core_stringbuilder_StringBuilder* self) {
#line 34 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = NULL;
#line 35 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = 0;
#line 36 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = 0;
#line 38 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    void* const allocated = core_crow_mem_allocate(1);
#line 39 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (allocated == NULL) {
#line 39 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 40 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 42 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = allocated;
#line 43 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer[0] = '\000';
#line 44 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = 1;
}

#line 53 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_destroy(core_stringbuilder_StringBuilder* self) {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer != NULL) {
#line 54 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 55 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_crow_mem_free(self->buffer);
        }
    }
#line 57 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = NULL;
#line 58 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = 0;
#line 59 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = 0;
}

#line 70 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char* core_stringbuilder_StringBuilder_to_string(core_stringbuilder_StringBuilder* self) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 72 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return NULL;
        }
    }
#line 75 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const copy = core_crow_mem_allocate(self->len + 1);
#line 76 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (copy == NULL) {
#line 76 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 77 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return NULL;
        }
    }
#line 79 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_c_string_memcpy(copy, self->buffer, self->len + 1);
#line 80 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return copy;
}

#line 91 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
core_stringbuilder_StringBuilder core_stringbuilder_StringBuilder_clone(core_stringbuilder_StringBuilder* self) {
#line 92 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_stringbuilder_StringBuilder copy = core_stringbuilder_StringBuilder__create((core_stringbuilder_StringBuilder){0}, false, false, false);
#line 93 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 93 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 94 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_stringbuilder_StringBuilder_destroy(&(copy));
#line 95 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return copy;
        }
    }
#line 98 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const text = core_stringbuilder_StringBuilder_to_string(self);
#line 99 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (text == NULL) {
#line 99 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 100 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_stringbuilder_StringBuilder_destroy(&(copy));
#line 101 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return copy;
        }
    }
#line 104 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const bool copied = core_stringbuilder_StringBuilder_append(&(copy), text);
#line 105 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_crow_mem_free(text);
#line 106 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (!(copied)) {
#line 106 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 107 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_stringbuilder_StringBuilder_destroy(&(copy));
        }
    }
#line 109 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return copy;
}

#line 120 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
size_t core_stringbuilder_StringBuilder_length(core_stringbuilder_StringBuilder* self) {
#line 121 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return self->len;
}

#line 128 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
size_t core_stringbuilder_StringBuilder_capacity(core_stringbuilder_StringBuilder* self) {
#line 129 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return self->buffer_capacity;
}

#line 136 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_is_empty(core_stringbuilder_StringBuilder* self) {
#line 137 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return self->len == 0;
}

#line 146 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char core_stringbuilder_StringBuilder_char_at(core_stringbuilder_StringBuilder* self, size_t index) {
#line 147 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL || index >= self->len) {
#line 147 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 148 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return '\000';
        }
    }
#line 150 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return self->buffer[index];
}

#line 160 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_set_char_at(core_stringbuilder_StringBuilder* self, size_t index, char c) {
#line 161 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL || index >= self->len) {
#line 161 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 162 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 164 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer[index] = c;
#line 165 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 182 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append(core_stringbuilder_StringBuilder* self, char* s) {
#line 183 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL) {
#line 183 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 184 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 187 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* source = s;
#line 188 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* temp = NULL;
#line 189 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (core_stringbuilder_StringBuilder_owns(self, s)) {
#line 189 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 190 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            const size_t n0 = core_c_string_strlen(s);
#line 191 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            temp = core_crow_mem_allocate(n0 + 1);
#line 192 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (temp == NULL) {
#line 192 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 193 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    return false;
                }
            }
#line 195 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(temp, s, n0 + 1);
#line 196 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            source = temp;
        }
    }
#line 199 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(source);
#line 200 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (!(core_stringbuilder_StringBuilder_ensure_capacity(self, self->len + n + 1))) {
#line 200 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 201 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (temp != NULL) {
#line 201 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 201 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    core_crow_mem_free(temp);
                }
            }
#line 202 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 205 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_c_string_memmove(self->buffer + self->len, source, n + 1);
#line 206 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = self->len + n;
#line 208 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (temp != NULL) {
#line 208 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 208 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_crow_mem_free(temp);
        }
    }
#line 209 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 218 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_char(core_stringbuilder_StringBuilder* self, char c) {
#line 219 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (!(core_stringbuilder_StringBuilder_ensure_capacity(self, self->len + 2))) {
#line 219 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 220 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 222 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer[self->len] = c;
#line 223 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = self->len + 1;
#line 224 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer[self->len] = '\000';
#line 225 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 237 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_int(core_stringbuilder_StringBuilder* self, int32_t value) {
#line 238 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const scratch = core_crow_mem_allocate(12);
#line 239 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (scratch == NULL) {
#line 239 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 240 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 243 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    bool negative = false;
#line 244 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t magnitude = 0;
#line 245 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (value < 0) {
#line 245 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 246 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            negative = true;
#line 247 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            magnitude = ((size_t)((-((value + 1)))));
#line 248 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            magnitude = magnitude + 1;
        }
    } else {
#line 249 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 250 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            magnitude = ((size_t)(value));
        }
    }
#line 253 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t at = 11;
#line 254 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    scratch[at] = '\000';
#line 255 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (magnitude == 0) {
#line 255 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 256 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            at = at - 1;
#line 257 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            scratch[at] = '0';
        }
    }
#line 259 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (magnitude > 0) {
#line 259 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 260 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            at = at - 1;
#line 261 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            scratch[at] = ((char)((((int32_t)('0')) + (magnitude % 10))));
#line 262 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            magnitude = magnitude / 10;
        }
    }
#line 264 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (negative) {
#line 264 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 265 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            at = at - 1;
#line 266 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            scratch[at] = '-';
        }
    }
#line 269 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const bool ok = core_stringbuilder_StringBuilder_append(self, scratch + at);
#line 270 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_crow_mem_free(scratch);
#line 271 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return ok;
}

#line 280 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_append_bool(core_stringbuilder_StringBuilder* self, bool value) {
#line 281 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (value) {
#line 281 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 282 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return core_stringbuilder_StringBuilder_append(self, "true");
        }
    }
#line 284 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_stringbuilder_StringBuilder_append(self, "false");
}

#line 301 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_insert(core_stringbuilder_StringBuilder* self, size_t index, char* s) {
#line 302 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL || index > self->len) {
#line 302 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 303 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 306 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* source = s;
#line 307 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* temp = NULL;
#line 308 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (core_stringbuilder_StringBuilder_owns(self, s)) {
#line 308 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 309 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            const size_t n0 = core_c_string_strlen(s);
#line 310 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            temp = core_crow_mem_allocate(n0 + 1);
#line 311 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (temp == NULL) {
#line 311 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 312 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    return false;
                }
            }
#line 314 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(temp, s, n0 + 1);
#line 315 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            source = temp;
        }
    }
#line 318 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(source);
#line 319 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n == 0) {
#line 319 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 320 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (temp != NULL) {
#line 320 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 320 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    core_crow_mem_free(temp);
                }
            }
#line 321 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 323 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (!(core_stringbuilder_StringBuilder_ensure_capacity(self, self->len + n + 1))) {
#line 323 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 324 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (temp != NULL) {
#line 324 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 324 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    core_crow_mem_free(temp);
                }
            }
#line 325 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 328 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->len == 0) {
#line 328 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 329 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(self->buffer, source, n);
#line 330 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->buffer[n] = '\000';
#line 331 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->len = n;
        }
    } else {
#line 332 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 333 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(self->buffer + index + n, self->buffer + index, self->len - index + 1);
#line 336 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(self->buffer + index, source, n);
#line 337 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->len = self->len + n;
        }
    }
#line 340 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (temp != NULL) {
#line 340 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 340 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_crow_mem_free(temp);
        }
    }
#line 341 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 351 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_delete_range(core_stringbuilder_StringBuilder* self, size_t start, size_t end) {
#line 352 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 352 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 353 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return start == 0 && end == 0;
        }
    }
#line 355 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (start > end || end > self->len) {
#line 355 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 356 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 358 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (start == end) {
#line 358 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 359 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 361 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_c_string_memmove(self->buffer + start, self->buffer + end, self->len - end + 1);
#line 362 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = self->len - (end - start);
#line 363 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 372 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_delete_char_at(core_stringbuilder_StringBuilder* self, size_t index) {
#line 373 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_stringbuilder_StringBuilder_delete_range(self, index, index + 1);
}

#line 382 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_truncate(core_stringbuilder_StringBuilder* self, size_t new_length) {
#line 383 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (new_length > self->len) {
#line 383 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 384 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 386 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = new_length;
#line 387 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer != NULL) {
#line 387 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 388 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->buffer[new_length] = '\000';
        }
    }
#line 390 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 397 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_clear(core_stringbuilder_StringBuilder* self) {
#line 398 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = 0;
#line 399 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer != NULL) {
#line 399 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 400 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->buffer[0] = '\000';
        }
    }
}

#line 420 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_replace_all(core_stringbuilder_StringBuilder* self, char* old, char* replacement) {
#line 421 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (old == NULL || replacement == NULL) {
#line 421 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 422 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 424 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t old_len = core_c_string_strlen(old);
#line 425 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t new_len = core_c_string_strlen(replacement);
#line 426 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (old_len == 0) {
#line 426 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 427 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 429 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 429 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 430 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return self->len == 0;
        }
    }
#line 433 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t count = 0;
#line 434 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t scan = 0;
#line 435 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (scan + old_len <= self->len) {
#line 435 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 436 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (core_c_string_memcmp(self->buffer + scan, old, old_len) == 0) {
#line 436 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 437 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    count = count + 1;
#line 438 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    scan = scan + old_len;
                }
            } else {
#line 439 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 440 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    scan = scan + 1;
                }
            }
        }
    }
#line 443 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (count == 0) {
#line 443 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 444 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 447 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t final_len = 0;
#line 448 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (new_len >= old_len) {
#line 448 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 449 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            final_len = self->len + count * (new_len - old_len);
        }
    } else {
#line 450 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 451 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            final_len = self->len - count * (old_len - new_len);
        }
    }
#line 454 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const out = core_crow_mem_allocate(final_len + 1);
#line 455 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (out == NULL) {
#line 455 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 456 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 458 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t read = 0;
#line 459 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t write = 0;
#line 460 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (read < self->len) {
#line 460 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 461 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (read + old_len <= self->len && core_c_string_memcmp(self->buffer + read, old, old_len) == 0) {
#line 462 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 463 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    core_c_string_memmove(out + write, replacement, new_len);
#line 464 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    write = write + new_len;
#line 465 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    read = read + old_len;
                }
            } else {
#line 466 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 467 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    out[write] = self->buffer[read];
#line 468 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    write = write + 1;
#line 469 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    read = read + 1;
                }
            }
        }
    }
#line 472 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    out[final_len] = '\000';
#line 474 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    core_crow_mem_free(self->buffer);
#line 475 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = out;
#line 476 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = final_len + 1;
#line 477 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = final_len;
#line 478 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 485 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_reverse(core_stringbuilder_StringBuilder* self) {
#line 486 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL || self->len < 2) {
#line 486 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 487 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 489 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t i = 0;
#line 490 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t j = self->len - 1;
#line 491 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (i < j) {
#line 491 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 492 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            const char tmp = self->buffer[i];
#line 493 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->buffer[i] = self->buffer[j];
#line 494 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            self->buffer[j] = tmp;
#line 495 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            i = i + 1;
#line 496 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            j = j - 1;
        }
    }
}

#line 504 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_trim(core_stringbuilder_StringBuilder* self) {
#line 505 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 505 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 506 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 508 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t start = 0;
#line 509 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (start < self->len && core_stringbuilder_StringBuilder_is_space(self, self->buffer[start])) {
#line 509 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 510 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            start = start + 1;
        }
    }
#line 512 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t end = self->len;
#line 513 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (end > start && core_stringbuilder_StringBuilder_is_space(self, self->buffer[end - 1])) {
#line 513 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 514 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            end = end - 1;
        }
    }
#line 516 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = end - start;
#line 517 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (start > 0 && n > 0) {
#line 517 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 518 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(self->buffer, self->buffer + start, n);
        }
    }
#line 520 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer[n] = '\000';
#line 521 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->len = n;
}

#line 528 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_to_upper_case(core_stringbuilder_StringBuilder* self) {
#line 529 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 529 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 530 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 532 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t i = 0;
#line 533 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (i < self->len) {
#line 533 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 534 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            const char c = self->buffer[i];
#line 535 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (c >= 'a' && c <= 'z') {
#line 535 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 536 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    self->buffer[i] = ((char)((((int32_t)(c)) - 32)));
                }
            }
#line 538 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            i = i + 1;
        }
    }
}

#line 546 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_to_lower_case(core_stringbuilder_StringBuilder* self) {
#line 547 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 547 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 548 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 550 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t i = 0;
#line 551 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (i < self->len) {
#line 551 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 552 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            const char c = self->buffer[i];
#line 553 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (c >= 'A' && c <= 'Z') {
#line 553 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 554 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    self->buffer[i] = ((char)((((int32_t)(c)) + 32)));
                }
            }
#line 556 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            i = i + 1;
        }
    }
}

#line 572 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_index_of(core_stringbuilder_StringBuilder* self, char* s) {
#line 573 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL || self->buffer == NULL) {
#line 573 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 574 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 576 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const found = core_c_string_strstr(self->buffer, s);
#line 577 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (found == NULL) {
#line 577 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 578 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 580 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return ((int32_t)((found - self->buffer)));
}

#line 589 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_index_of_char(core_stringbuilder_StringBuilder* self, char c) {
#line 590 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 590 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 591 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 593 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t i = 0;
#line 594 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (i < self->len) {
#line 594 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 595 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (self->buffer[i] == c) {
#line 595 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 596 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    return ((int32_t)(i));
                }
            }
#line 598 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            i = i + 1;
        }
    }
#line 600 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return -(1);
}

#line 611 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_last_index_of(core_stringbuilder_StringBuilder* self, char* s) {
#line 612 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL || self->buffer == NULL) {
#line 612 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 613 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 615 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(s);
#line 616 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n == 0) {
#line 616 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 617 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return ((int32_t)(self->len));
        }
    }
#line 619 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n > self->len) {
#line 619 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 620 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 622 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    int32_t i = ((int32_t)((self->len - n)));
#line 623 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (i >= 0) {
#line 623 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 624 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (core_c_string_memcmp(self->buffer + (((size_t)(i))), s, n) == 0) {
#line 624 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 625 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    return i;
                }
            }
#line 627 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            i = i - 1;
        }
    }
#line 629 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return -(1);
}

#line 638 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_contains(core_stringbuilder_StringBuilder* self, char* s) {
#line 639 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_stringbuilder_StringBuilder_index_of(self, s) >= 0;
}

#line 648 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_starts_with(core_stringbuilder_StringBuilder* self, char* s) {
#line 649 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL) {
#line 649 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 650 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 652 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(s);
#line 653 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n > self->len) {
#line 653 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 654 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 656 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n == 0) {
#line 656 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 657 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 659 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_c_string_memcmp(self->buffer, s, n) == 0;
}

#line 668 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_ends_with(core_stringbuilder_StringBuilder* self, char* s) {
#line 669 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (s == NULL) {
#line 669 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 670 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 672 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(s);
#line 673 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n > self->len) {
#line 673 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 674 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 676 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n == 0) {
#line 676 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 677 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 679 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_c_string_memcmp(self->buffer + (self->len - n), s, n) == 0;
}

#line 692 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_equals(core_stringbuilder_StringBuilder* self, char* other) {
#line 693 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (other == NULL) {
#line 693 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 694 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 696 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = core_c_string_strlen(other);
#line 697 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n != self->len) {
#line 697 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 698 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 700 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n == 0) {
#line 700 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 701 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 703 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_c_string_memcmp(self->buffer, other, n) == 0;
}

#line 712 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
int32_t core_stringbuilder_StringBuilder_compare_to(core_stringbuilder_StringBuilder* self, char* other) {
#line 713 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (other == NULL) {
#line 713 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 714 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return 1;
        }
    }
#line 716 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 716 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 717 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            if (core_c_string_strlen(other) == 0) {
#line 717 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                {
#line 718 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
                    return 0;
                }
            }
#line 720 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return -(1);
        }
    }
#line 722 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_c_string_strcmp(self->buffer, other);
}

#line 739 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
char* core_stringbuilder_StringBuilder_substring(core_stringbuilder_StringBuilder* self, size_t start, size_t end) {
#line 740 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (start > end || end > self->len) {
#line 740 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 741 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return NULL;
        }
    }
#line 743 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t n = end - start;
#line 744 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const copy = core_crow_mem_allocate(n + 1);
#line 745 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (copy == NULL) {
#line 745 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 746 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return NULL;
        }
    }
#line 748 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (n > 0 && self->buffer != NULL) {
#line 748 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 749 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            core_c_string_memmove(copy, self->buffer + start, n);
        }
    }
#line 751 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    copy[n] = '\000';
#line 752 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return copy;
}

#line 765 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_reserve(core_stringbuilder_StringBuilder* self, size_t additional) {
#line 766 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return core_stringbuilder_StringBuilder_ensure_capacity(self, self->len + additional + 1);
}

#line 775 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
void core_stringbuilder_StringBuilder_shrink_to_fit(core_stringbuilder_StringBuilder* self) {
#line 776 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer == NULL) {
#line 776 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 777 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 779 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    const size_t needed = self->len + 1;
#line 780 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer_capacity <= needed) {
#line 780 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 781 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 783 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    char* const shrunk = core_crow_mem_resize(self->buffer, needed);
#line 784 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (shrunk == NULL) {
#line 784 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 785 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return;
        }
    }
#line 787 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = shrunk;
#line 788 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = needed;
}

#line 802 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_ensure_capacity(core_stringbuilder_StringBuilder* self, size_t required) {
#line 803 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (self->buffer_capacity >= required) {
#line 803 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 804 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return true;
        }
    }
#line 806 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    size_t next = self->buffer_capacity;
#line 807 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (next < 8) {
#line 807 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 808 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            next = 8;
        }
    }
#line 810 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    while (next < required) {
#line 810 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 811 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            next = next * 2;
        }
    }
#line 813 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    void* const grown = core_crow_mem_resize(self->buffer, next);
#line 814 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    if (grown == NULL) {
#line 814 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
        {
#line 815 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
            return false;
        }
    }
#line 817 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer = grown;
#line 818 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    self->buffer_capacity = next;
#line 819 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return true;
}

#line 828 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_is_space(core_stringbuilder_StringBuilder* self, char c) {
#line 829 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f';
}

#line 839 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
bool core_stringbuilder_StringBuilder_owns(core_stringbuilder_StringBuilder* self, char* p) {
#line 840 "/home/andydevs69420/Documents/crowc/release/core/stringbuilder.rv"
    return self->buffer != NULL && p >= self->buffer && p < self->buffer + self->buffer_capacity;
}

void core_stringbuilder_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_strconv
#define MODULE_core_strconv

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 4 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_i32_to_string(int32_t value);
#line 8 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_i64_to_string(int64_t value);
#line 12 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_u32_to_string(uint32_t value);
#line 16 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_u64_to_string(uint64_t value);
#line 20 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_usize_to_string(size_t value);
#line 24 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_f32_to_string(float value);
#line 28 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_f64_to_string(double value);


void core_strconv_initializer(void);

#line 4 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_i32_to_string(int32_t value) {
#line 5 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_i32_to_string(value);
}

#line 8 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_i64_to_string(int64_t value) {
#line 9 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_i64_to_string(value);
}

#line 12 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_u32_to_string(uint32_t value) {
#line 13 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_u32_to_string(value);
}

#line 16 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_u64_to_string(uint64_t value) {
#line 17 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_u64_to_string(value);
}

#line 20 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_usize_to_string(size_t value) {
#line 21 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_usize_to_string(value);
}

#line 24 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_f32_to_string(float value) {
#line 25 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_f32_to_string(value);
}

#line 28 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
char* core_strconv_f64_to_string(double value) {
#line 29 "/home/andydevs69420/Documents/crowc/release/core/strconv.rv"
    return crowc_strconv_f64_to_string(value);
}

void core_strconv_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_compile_error
#define MODULE_compile_error

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
void compile_error_raise_compile_error(source_Source* src, position_Position pos, char* msg);


void compile_error_initializer(void);

#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
void compile_error_raise_compile_error(source_Source* src, position_Position pos, char* msg) {
#line 12 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder strb = core_stringbuilder_StringBuilder__create((core_stringbuilder_StringBuilder){0}, false, false, false);
#line 13 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), "[");
#line 14 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), core_strconv_u32_to_string(pos.line));
#line 15 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), ":");
#line 16 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), core_strconv_u32_to_string(pos.colm));
#line 17 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), "] Error: ");
#line 18 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_stringbuilder_StringBuilder_append(&(strb), msg);
#line 19 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_io_println(core_stringbuilder_StringBuilder_to_string(&(strb)));
#line 21 "/home/andydevs69420/Documents/crowc/bootstrapv2/compile_error.rv"
    core_c_stdlib_abort();
}

void compile_error_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_core_string
#define MODULE_core_string

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct core_string_String core_string_String;



#line 5 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_string_equal(char* left, char* right);
#line 44 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
void core_string_String_construct(core_string_String* self);
#line 56 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_String_equal(core_string_String* self, char* other);
#line 70 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
char core_string_String_char_at(core_string_String* self, size_t index);
#line 83 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
char* core_string_String_to_string(core_string_String* self);
#line 106 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_String_append(core_string_String* self, char* other);
#line 131 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
size_t core_string_String_length(core_string_String* self);
#line 143 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
void core_string_String_destroy(core_string_String* self);
#line 162 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
core_string_String core_string_string(char* s);

#line 23 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
struct core_string_String {
    char* buffer;
    size_t len;
    size_t capacity;
    bool destroyed;
    bool dynamic;
};

#ifndef CROW_GENERATED_HELPERS_core_string_String
#define CROW_GENERATED_HELPERS_core_string_String
core_string_String core_string_String__create(core_string_String i, bool provided_buffer, bool provided_len, bool provided_capacity, bool provided_destroyed) {
core_string_String instance = {0};
    core_string_String_construct(&instance);
    if (provided_buffer) instance.buffer = i.buffer;
    if (provided_len) instance.len = i.len;
    if (provided_capacity) instance.capacity = i.capacity;
    if (provided_destroyed) instance.destroyed = i.destroyed;
    instance.dynamic = false;
    return instance;
}

core_string_String* core_string_String__new(core_string_String i, bool provided_buffer, bool provided_len, bool provided_capacity, bool provided_destroyed) {
    core_string_String* instance = (core_string_String*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(core_string_String));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (core_string_String){0};
    core_string_String_construct(instance);
    if (provided_buffer) instance->buffer = i.buffer;
    if (provided_len) instance->len = i.len;
    if (provided_capacity) instance->capacity = i.capacity;
    if (provided_destroyed) instance->destroyed = i.destroyed;
    instance->dynamic = true;
    return instance;
}

void core_string_String_free(core_string_String* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif


void core_string_initializer(void);

#line 5 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_string_equal(char* left, char* right) {
#line 6 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (left == NULL || right == NULL) {
#line 6 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        return left == right;
    }
#line 7 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return core_c_string_strcmp(left, right) == 0;
}

#line 44 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
void core_string_String_construct(core_string_String* self) {
#line 45 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->destroyed = false;
}

#line 56 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_String_equal(core_string_String* self, char* other) {
#line 57 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return core_c_string_strcmp(self->buffer, other) == 0;
}

#line 70 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
char core_string_String_char_at(core_string_String* self, size_t index) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (index >= self->len) {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        {
#line 71 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            return '\000';
        }
    }
#line 72 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return self->buffer[index];
}

#line 83 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
char* core_string_String_to_string(core_string_String* self) {
#line 84 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (self->buffer == NULL) {
#line 84 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        {
#line 85 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            return NULL;
        }
    }
#line 88 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    char* const copy = core_crow_mem_allocate(self->len + 1);
#line 89 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (copy == NULL) {
#line 89 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        {
#line 90 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            return NULL;
        }
    }
#line 92 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    core_c_string_memcpy(copy, self->buffer, self->len + 1);
#line 93 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return copy;
}

#line 106 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
bool core_string_String_append(core_string_String* self, char* other) {
#line 107 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    const size_t other_len = core_c_string_strlen(other);
#line 108 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    const size_t needed = self->len + other_len + 1;
#line 110 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (needed > self->capacity) {
#line 110 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        {
#line 111 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            size_t new_cap = self->capacity * 2;
#line 112 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            if (new_cap < needed) {
#line 112 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
                {
#line 112 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
                    new_cap = needed;
                }
            }
#line 114 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            char* const p = core_crow_mem_resize(self->buffer, new_cap);
#line 115 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            if (p == NULL) {
#line 115 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
                {
#line 115 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
                    return false;
                }
            }
#line 117 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            self->buffer = p;
#line 118 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            self->capacity = new_cap;
        }
    }
#line 121 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    core_c_string_memcpy(self->buffer + self->len, other, other_len + 1);
#line 122 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->len = self->len + other_len;
#line 123 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return true;
}

#line 131 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
size_t core_string_String_length(core_string_String* self) {
#line 132 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return self->len;
}

#line 143 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
void core_string_String_destroy(core_string_String* self) {
#line 144 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (self->destroyed) {
#line 144 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        return;
    }
#line 145 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->destroyed = true;
#line 146 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    core_crow_mem_free(self->buffer);
#line 147 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->buffer = NULL;
#line 148 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->len = 0;
#line 149 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    self->capacity = 0;
}

#line 162 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
core_string_String core_string_string(char* s) {
#line 163 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    core_string_String value = core_string_String__create((core_string_String){0}, false, false, false, false);
#line 164 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    if (!(core_string_String_append(&(value), s))) {
#line 164 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
        {
#line 165 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
            core_string_String_destroy(&(value));
        }
    }
#line 167 "/home/andydevs69420/Documents/crowc/release/core/string.rv"
    return value;
}

void core_string_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

#endif

#ifndef MODULE_keyword
#define MODULE_keyword

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif


typedef struct Array_char__ptr_10 Array_char__ptr_10;


#line 17 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
bool keyword_is_keyword(char* ident);

#ifndef CROW_GENERATED_TYPE_char*
#define CROW_GENERATED_TYPE_char*
#endif

#ifndef CROW_GENERATED_TYPE_Array_char__ptr_10
#define CROW_GENERATED_TYPE_Array_char__ptr_10
struct Array_char__ptr_10 {
    char* elements[10];
    size_t capacity;
    size_t index;
};

Array_char__ptr_10 Array_char__ptr_10__create(Array_char__ptr_10 i) { return i; }
size_t Array_char__ptr_10_length(Array_char__ptr_10 i) { return i.capacity; }

#endif

#ifndef CROW_ARRAY_HELPERS_Array_char__ptr_10
#define CROW_ARRAY_HELPERS_Array_char__ptr_10
#endif

#line 3 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
char* const keyword_KEY_CLASS = "class";
#line 4 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
char* const keyword_KEY_FN = "fn";
#line 5 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
char* const keyword_KEY_IF = "if";
#line 6 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
char* const keyword_KEY_ELSE = "else";
#line 9 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
Array_char__ptr_10 keyword_KEYWORDS;

void keyword_initializer(void);

#line 17 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
bool keyword_is_keyword(char* ident) {
#line 18 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
    {
#line 18 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
        int32_t i = 0;
    for (; i < Array_char__ptr_10_length(keyword_KEYWORDS); i += 1) {
#line 18 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
        {
#line 19 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
            if (core_string_string_equal(keyword_KEYWORDS.elements[i], ident)) {
#line 19 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
                {
#line 20 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
                    return true;
                }
            }
        }
    }
    }
#line 23 "/home/andydevs69420/Documents/crowc/bootstrapv2/keyword.rv"
    return false;
}

void keyword_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
    keyword_KEYWORDS = Array_char__ptr_10__create((Array_char__ptr_10){ .capacity = 10, .index = 4, .elements = {keyword_KEY_CLASS, keyword_KEY_FN, keyword_KEY_IF, keyword_KEY_ELSE, 0, 0, 0, 0, 0, 0} });
}

#endif

#ifndef MODULE_parser
#define MODULE_parser

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif

typedef struct parser_Parser parser_Parser;

typedef struct Array_int32_t_19 Array_int32_t_19;


#line 90 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_construct(parser_Parser* self);
#line 97 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_init(parser_Parser* self);
#line 103 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_Parser_next_rune(parser_Parser* self);
#line 122 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_forward(parser_Parser* self);
#line 126 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_eof(parser_Parser* self);
#line 130 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_whitespace(parser_Parser* self, int32_t ch);
#line 139 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_identifier_start(parser_Parser* self, int32_t ch);
#line 143 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_identifier_part(parser_Parser* self, int32_t ch);
#line 147 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_digit(parser_Parser* self, int32_t ch);
#line 151 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_symbol(parser_Parser* self, int32_t ch);
#line 159 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_identifier(parser_Parser* self);
#line 181 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_number(parser_Parser* self);
#line 258 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_symbol(parser_Parser* self);
#line 380 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_token(parser_Parser* self);
#line 402 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_parse(parser_Parser* self);

#ifndef CROW_GENERATED_TYPE_int32_t
#define CROW_GENERATED_TYPE_int32_t
#endif

#line 82 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
struct parser_Parser {
    source_Source* source;
    size_t source_len;
    int32_t rune;
    size_t indx;
    position_Position pos;
    bool dynamic;
};

#ifndef CROW_GENERATED_TYPE_Array_int32_t_19
#define CROW_GENERATED_TYPE_Array_int32_t_19
struct Array_int32_t_19 {
    int32_t elements[19];
    size_t capacity;
    size_t index;
};

Array_int32_t_19 Array_int32_t_19__create(Array_int32_t_19 i) { return i; }
size_t Array_int32_t_19_length(Array_int32_t_19 i) { return i.capacity; }

#endif

#ifndef CROW_GENERATED_HELPERS_parser_Parser
#define CROW_GENERATED_HELPERS_parser_Parser
parser_Parser parser_Parser__create(parser_Parser i, bool provided_source, bool provided_source_len, bool provided_rune, bool provided_indx, bool provided_pos) {
parser_Parser instance = {0};
    parser_Parser_construct(&instance);
    if (provided_source) instance.source = i.source;
    if (provided_source_len) instance.source_len = i.source_len;
    if (provided_rune) instance.rune = i.rune;
    if (provided_indx) instance.indx = i.indx;
    if (provided_pos) instance.pos = i.pos;
    instance.dynamic = false;
    return instance;
}

parser_Parser* parser_Parser__new(parser_Parser i, bool provided_source, bool provided_source_len, bool provided_rune, bool provided_indx, bool provided_pos) {
    parser_Parser* instance = (parser_Parser*)core_gpa_GeneralPurposeAllocator_allocate(core_gpa_runtime_allocator, sizeof(parser_Parser));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (parser_Parser){0};
    parser_Parser_construct(instance);
    if (provided_source) instance->source = i.source;
    if (provided_source_len) instance->source_len = i.source_len;
    if (provided_rune) instance->rune = i.rune;
    if (provided_indx) instance->indx = i.indx;
    if (provided_pos) instance->pos = i.pos;
    instance->dynamic = true;
    return instance;
}

void parser_Parser_free(parser_Parser* self) {
    if (self != NULL && self->dynamic) core_gpa_GeneralPurposeAllocator_release(core_gpa_runtime_allocator, self);
}

#endif

#ifndef CROW_ARRAY_HELPERS_Array_int32_t_19
#define CROW_ARRAY_HELPERS_Array_int32_t_19
#endif

#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_A;
#line 12 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_B;
#line 13 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_F;
#line 14 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_O;
#line 15 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_X;
#line 16 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_Z;
#line 17 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_a;
#line 18 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_b;
#line 19 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_f;
#line 20 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_o;
#line 21 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_x;
#line 22 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_z;
#line 23 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_ID_U;
#line 24 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_DI_0;
#line 25 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_DI_1;
#line 26 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_DI_7;
#line 27 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_DI_9;
#line 29 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_NULL_CHAR;
#line 30 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_CARRIAGE_RETURN;
#line 31 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_NEW_LINE;
#line 32 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_TAB;
#line 33 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_SPACE;
#line 36 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_LPAREN;
#line 37 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_RPAREN;
#line 38 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_LBRACE;
#line 39 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_RBRACE;
#line 40 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_LBRACK;
#line 41 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_RBRACK;
#line 42 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_DOT;
#line 43 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_BANG;
#line 44 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_STAR;
#line 45 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_SLASH;
#line 46 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_PERCENT;
#line 47 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_PLUS;
#line 48 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_MINUS;
#line 49 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_CHEVR;
#line 50 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_CHEVL;
#line 51 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_EQUAL;
#line 52 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_AMPERSAND;
#line 53 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_PIPE;
#line 54 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_CARET;
#line 55 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_COMMA;
#line 56 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_COLON;
#line 57 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_SEMICOLON;
#line 59 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
Array_int32_t_19 parser_SYMBOLS;

void parser_initializer(void);

#line 90 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_construct(parser_Parser* self) {
#line 91 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->source = NULL;
#line 92 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->source_len = 0;
#line 93 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->rune = 0;
#line 94 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->indx = 0;
}

#line 97 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_init(parser_Parser* self) {
#line 98 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->source_len = core_c_string_strlen(self->source->content);
#line 99 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->rune = parser_Parser_next_rune(self);
#line 100 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->pos = position_create_position(1, 1);
}

#line 103 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
int32_t parser_Parser_next_rune(parser_Parser* self) {
#line 104 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    if (self->indx >= self->source_len) {
#line 104 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 105 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            self->rune = parser_NULL_CHAR;
#line 106 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            return self->rune;
        }
    }
#line 109 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    const int32_t ch = ((int32_t)(self->source->content[self->indx]));
#line 110 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->indx += 1;
#line 112 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    if (ch == parser_NEW_LINE) {
#line 112 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 113 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            self->pos.line += 1;
#line 114 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            self->pos.colm = 1;
        }
    } else {
#line 115 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 116 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            self->pos.colm += 1;
        }
    }
#line 119 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return ((int32_t)(ch));
}

#line 122 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_forward(parser_Parser* self) {
#line 123 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    self->rune = parser_Parser_next_rune(self);
}

#line 126 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_eof(parser_Parser* self) {
#line 127 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return self->rune == parser_NULL_CHAR;
}

#line 130 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_whitespace(parser_Parser* self, int32_t ch) {
#line 131 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return ch == parser_SPACE || ch == parser_TAB || ch == parser_NEW_LINE || ch == parser_NULL_CHAR || ch == parser_CARRIAGE_RETURN;
}

#line 139 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_identifier_start(parser_Parser* self, int32_t ch) {
#line 140 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return (ch >= parser_ID_a && ch <= parser_ID_z) || (ch >= parser_ID_A && ch <= parser_ID_Z) || ch == parser_ID_U;
}

#line 143 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_identifier_part(parser_Parser* self, int32_t ch) {
#line 144 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return parser_Parser_is_identifier_start(self, ch) || (ch >= parser_DI_0 && ch <= parser_DI_9);
}

#line 147 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_digit(parser_Parser* self, int32_t ch) {
#line 148 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return ch >= parser_DI_0 && ch <= parser_DI_9;
}

#line 151 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
bool parser_Parser_is_symbol(parser_Parser* self, int32_t ch) {
#line 152 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    {
#line 152 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        size_t i = 0;
    for (; i < Array_int32_t_19_length(parser_SYMBOLS); i += 1) {
#line 152 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 153 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (ch == parser_SYMBOLS.elements[i]) {
#line 154 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                return true;
            }
        }
    }
    }
#line 156 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return false;
}

#line 159 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_identifier(parser_Parser* self) {
#line 160 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder strb = core_stringbuilder_StringBuilder__create((core_stringbuilder_StringBuilder){0}, false, false, false);
#line 161 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    position_Position position = self->pos;
#line 162 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    bool id_started = parser_Parser_is_identifier_start(self, self->rune);
#line 164 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    while ((!(parser_Parser_is_eof(self))) && id_started && parser_Parser_is_identifier_part(self, self->rune)) {
#line 164 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 165 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 166 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            parser_Parser_forward(self);
        }
    }
#line 169 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    char* const ident = core_stringbuilder_StringBuilder_to_string(&(strb));
#line 170 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    const token_Token tok = token_Token__create((token_Token){.kind = keyword_is_keyword(ident) ? token_TK_KEY : token_TK_IDN, .value = ident, .pos = position});
#line 176 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder_destroy(&(strb));
#line 178 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return tok;
}

#line 181 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_number(parser_Parser* self) {
#line 182 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder strb = core_stringbuilder_StringBuilder__create((core_stringbuilder_StringBuilder){0}, false, false, false);
#line 183 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    position_Position position = self->pos;
#line 185 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    while ((!(parser_Parser_is_eof(self))) && parser_Parser_is_digit(self, self->rune)) {
#line 185 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 186 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 187 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            parser_Parser_forward(self);
        }
    }
#line 190 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    if (core_stringbuilder_StringBuilder_equals(&(strb), "0")) {
#line 190 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 192 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (self->rune == parser_ID_x || self->rune == parser_ID_X) {
#line 192 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                {
#line 193 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 194 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    parser_Parser_forward(self);
#line 196 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    if ((self->rune < parser_DI_0 || self->rune > parser_DI_9) && (self->rune < parser_ID_a || self->rune > parser_ID_f) && (self->rune < parser_ID_A || self->rune > parser_ID_F)) {
#line 196 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        {
#line 198 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            compile_error_raise_compile_error(self->source, self->pos, "Invalid hex number, must be 0-9, a-f or A-F");
                        }
                    }
#line 201 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    while ((!(parser_Parser_is_eof(self))) && ((self->rune >= parser_DI_0 && self->rune <= parser_DI_9) || (self->rune >= parser_ID_a && self->rune <= parser_ID_f) || (self->rune >= parser_ID_A && self->rune <= parser_ID_F))) {
#line 201 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        {
#line 202 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 203 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            parser_Parser_forward(self);
                        }
                    }
                }
            } else {
#line 205 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                if (self->rune == parser_ID_o || self->rune == parser_ID_O) {
#line 205 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    {
#line 206 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 207 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        parser_Parser_forward(self);
#line 209 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        if (self->rune < parser_DI_0 || self->rune > parser_DI_7) {
#line 209 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            {
#line 211 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                compile_error_raise_compile_error(self->source, self->pos, "Invalid octal number, must be 0-7");
                            }
                        }
#line 214 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        while ((!(parser_Parser_is_eof(self))) && (self->rune >= parser_DI_0 && self->rune <= parser_DI_7)) {
#line 214 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            {
#line 215 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 216 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                parser_Parser_forward(self);
                            }
                        }
                    }
                } else {
#line 218 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    if (self->rune == parser_ID_b || self->rune == parser_ID_B) {
#line 218 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        {
#line 219 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 220 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            parser_Parser_forward(self);
#line 222 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            if (self->rune != parser_DI_0 && self->rune != parser_DI_1) {
#line 222 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                {
#line 224 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    compile_error_raise_compile_error(self->source, self->pos, "Invalid binary number, must be 0 or 1");
                                }
                            }
#line 227 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            while ((!(parser_Parser_is_eof(self))) && (self->rune == parser_DI_0 || self->rune == parser_DI_1)) {
#line 227 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                {
#line 228 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 229 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    parser_Parser_forward(self);
                                }
                            }
                        }
                    }
                }
            }
#line 233 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (!(core_stringbuilder_StringBuilder_equals(&(strb), "0"))) {
#line 233 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                {
#line 235 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    char* const num_str = core_stringbuilder_StringBuilder_to_string(&(strb));
#line 236 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    core_stringbuilder_StringBuilder_destroy(&(strb));
#line 238 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    return token_Token__create((token_Token){.kind = token_TK_INT, .value = num_str, .pos = position});
                }
            }
        }
    }
#line 246 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    char* const num_str = core_stringbuilder_StringBuilder_to_string(&(strb));
#line 247 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    const token_Token tok = token_Token__create((token_Token){.kind = token_TK_NUM, .value = num_str, .pos = position});
#line 253 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder_destroy(&(strb));
#line 255 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return tok;
}

#line 258 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_symbol(parser_Parser* self) {
#line 259 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder strb = core_stringbuilder_StringBuilder__create((core_stringbuilder_StringBuilder){0}, false, false, false);
#line 260 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    position_Position position = self->pos;
#line 262 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    while ((!(parser_Parser_is_eof(self))) && parser_Parser_is_symbol(self, self->rune)) {
#line 262 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 263 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (self->rune == parser_BANG) {
#line 263 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                {
#line 264 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 265 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    parser_Parser_forward(self);
#line 267 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    if (self->rune == parser_EQUAL) {
#line 267 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        {
#line 268 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 269 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            parser_Parser_forward(self);
                        }
                    }
                }
            } else {
#line 271 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                if (self->rune == parser_STAR) {
#line 271 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    {
#line 272 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 273 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        parser_Parser_forward(self);
#line 275 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        if (self->rune == parser_EQUAL) {
#line 275 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            {
#line 276 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 277 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                parser_Parser_forward(self);
                            }
                        }
                    }
                } else {
#line 279 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                    if (self->rune == parser_SLASH) {
#line 279 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        {
#line 280 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 281 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            parser_Parser_forward(self);
#line 283 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            if (self->rune == parser_EQUAL) {
#line 283 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                {
#line 284 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 285 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    parser_Parser_forward(self);
                                }
                            }
                        }
                    } else {
#line 287 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                        if (self->rune == parser_PERCENT) {
#line 287 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            {
#line 288 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 289 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                parser_Parser_forward(self);
#line 291 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                if (self->rune == parser_EQUAL) {
#line 291 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    {
#line 292 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 293 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        parser_Parser_forward(self);
                                    }
                                }
                            }
                        } else {
#line 295 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                            if (self->rune == parser_PLUS) {
#line 295 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                {
#line 296 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 297 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    parser_Parser_forward(self);
#line 299 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    if (self->rune == parser_PLUS || self->rune == parser_EQUAL) {
#line 299 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        {
#line 300 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 301 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            parser_Parser_forward(self);
                                        }
                                    }
                                }
                            } else {
#line 303 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                if (self->rune == parser_MINUS) {
#line 303 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    {
#line 304 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 305 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        parser_Parser_forward(self);
#line 307 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        if (self->rune == parser_MINUS || self->rune == parser_EQUAL) {
#line 307 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            {
#line 308 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 309 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                parser_Parser_forward(self);
                                            }
                                        }
                                    }
                                } else {
#line 311 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                    if (self->rune == parser_CHEVR) {
#line 311 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        {
#line 312 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 313 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            parser_Parser_forward(self);
#line 315 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            if (self->rune == parser_CHEVR) {
#line 315 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                {
#line 316 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 317 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    parser_Parser_forward(self);
                                                }
                                            }
#line 320 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            if (self->rune == parser_EQUAL) {
#line 320 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                {
#line 321 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 322 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    parser_Parser_forward(self);
                                                }
                                            }
                                        }
                                    } else {
#line 324 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                        if (self->rune == parser_CHEVL) {
#line 324 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            {
#line 325 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 326 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                parser_Parser_forward(self);
#line 328 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                if (self->rune == parser_CHEVL) {
#line 328 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    {
#line 329 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 330 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        parser_Parser_forward(self);
                                                    }
                                                }
#line 333 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                if (self->rune == parser_EQUAL) {
#line 333 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    {
#line 334 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 335 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        parser_Parser_forward(self);
                                                    }
                                                }
                                            }
                                        } else {
#line 337 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                            if (self->rune == parser_EQUAL) {
#line 337 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                {
#line 338 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 339 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    parser_Parser_forward(self);
#line 341 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    if (self->rune == parser_EQUAL) {
#line 341 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        {
#line 342 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 343 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            parser_Parser_forward(self);
                                                        }
                                                    }
                                                }
                                            } else {
#line 345 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                if (self->rune == parser_AMPERSAND) {
#line 345 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    {
#line 346 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 347 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        parser_Parser_forward(self);
#line 349 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        if (self->rune == parser_AMPERSAND || self->rune == parser_EQUAL) {
#line 349 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            {
#line 350 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 351 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                parser_Parser_forward(self);
                                                            }
                                                        }
                                                    }
                                                } else {
#line 353 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                    if (self->rune == parser_PIPE) {
#line 353 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        {
#line 354 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 355 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            parser_Parser_forward(self);
#line 357 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            if (self->rune == parser_PIPE || self->rune == parser_EQUAL) {
#line 357 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                {
#line 358 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                    core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 359 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                    parser_Parser_forward(self);
                                                                }
                                                            }
                                                        }
                                                    } else {
#line 361 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                        if (self->rune == parser_CARET) {
#line 361 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            {
#line 362 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 363 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                parser_Parser_forward(self);
                                                            }
                                                        } else {
#line 364 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                            {
#line 365 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                core_stringbuilder_StringBuilder_append_char(&(strb), ((char)(self->rune)));
#line 366 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                                                                parser_Parser_forward(self);
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
#line 368 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            break;
        }
    }
#line 371 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    core_stringbuilder_StringBuilder_destroy(&(strb));
#line 373 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return token_Token__create((token_Token){.kind = token_TK_SYM, .value = core_stringbuilder_StringBuilder_to_string(&(strb)), .pos = position});
}

#line 380 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
token_Token parser_Parser_next_token(parser_Parser* self) {
#line 381 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    while (!(parser_Parser_is_eof(self))) {
#line 381 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
        {
#line 383 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            while (parser_Parser_is_whitespace(self, self->rune)) {
#line 384 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                parser_Parser_forward(self);
            }
#line 386 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (parser_Parser_is_identifier_start(self, self->rune)) {
#line 387 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                return parser_Parser_next_identifier(self);
            }
#line 389 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (parser_Parser_is_digit(self, self->rune)) {
#line 390 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                return parser_Parser_next_number(self);
            }
#line 392 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
            if (parser_Parser_is_symbol(self, self->rune)) {
#line 393 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
                return parser_Parser_next_symbol(self);
            }
        }
    }
#line 395 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
    return token_Token__create((token_Token){.kind = token_TK_EOF, .value = NULL, .pos = self->pos});
}

#line 402 "/home/andydevs69420/Documents/crowc/bootstrapv2/parser.rv"
void parser_Parser_parse(parser_Parser* self) {
}

void parser_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
    parser_ID_A = ((int32_t)('A'));
    parser_ID_B = ((int32_t)('B'));
    parser_ID_F = ((int32_t)('F'));
    parser_ID_O = ((int32_t)('O'));
    parser_ID_X = ((int32_t)('X'));
    parser_ID_Z = ((int32_t)('Z'));
    parser_ID_a = ((int32_t)('a'));
    parser_ID_b = ((int32_t)('b'));
    parser_ID_f = ((int32_t)('f'));
    parser_ID_o = ((int32_t)('o'));
    parser_ID_x = ((int32_t)('x'));
    parser_ID_z = ((int32_t)('z'));
    parser_ID_U = ((int32_t)('_'));
    parser_DI_0 = ((int32_t)('0'));
    parser_DI_1 = ((int32_t)('1'));
    parser_DI_7 = ((int32_t)('7'));
    parser_DI_9 = ((int32_t)('9'));
    parser_NULL_CHAR = ((int32_t)('\000'));
    parser_CARRIAGE_RETURN = ((int32_t)('\r'));
    parser_NEW_LINE = ((int32_t)('\n'));
    parser_TAB = ((int32_t)('\t'));
    parser_SPACE = ((int32_t)(' '));
    parser_LPAREN = ((int32_t)('('));
    parser_RPAREN = ((int32_t)(')'));
    parser_LBRACE = ((int32_t)('{'));
    parser_RBRACE = ((int32_t)('}'));
    parser_LBRACK = ((int32_t)('['));
    parser_RBRACK = ((int32_t)(']'));
    parser_DOT = ((int32_t)('.'));
    parser_BANG = ((int32_t)('!'));
    parser_STAR = ((int32_t)('*'));
    parser_SLASH = ((int32_t)('/'));
    parser_PERCENT = ((int32_t)('%'));
    parser_PLUS = ((int32_t)('+'));
    parser_MINUS = ((int32_t)('-'));
    parser_CHEVR = ((int32_t)('>'));
    parser_CHEVL = ((int32_t)('<'));
    parser_EQUAL = ((int32_t)('='));
    parser_AMPERSAND = ((int32_t)('&'));
    parser_PIPE = ((int32_t)('|'));
    parser_CARET = ((int32_t)('^'));
    parser_COMMA = ((int32_t)(','));
    parser_COLON = ((int32_t)(':'));
    parser_SEMICOLON = ((int32_t)(';'));
    parser_SYMBOLS = Array_int32_t_19__create((Array_int32_t_19){ .capacity = 19, .index = 19, .elements = {parser_LPAREN, parser_RPAREN, parser_LBRACE, parser_RBRACE, parser_LBRACK, parser_RBRACK, parser_DOT, parser_BANG, parser_STAR, parser_SLASH, parser_PERCENT, parser_PLUS, parser_MINUS, parser_CHEVR, parser_CHEVL, parser_EQUAL, parser_COMMA, parser_COLON, parser_SEMICOLON} });
}

#endif

#ifndef MODULE_crow
#define MODULE_crow

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif
#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif
#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif
#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif
#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif
#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif
#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif




#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
source_Source* crow_read_source_file(char* path);
#line 30 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
int32_t crow_main(void);


void crow_initializer(void);

#line 11 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
source_Source* crow_read_source_file(char* path) {
#line 14 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    core_file_File f = core_file_file(path);
#line 15 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    core_file_File_read(&(f));
#line 17 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    char* content = core_crow_mem_allocate(core_c_string_strlen(f.file_data) + 1);
#line 19 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    core_c_string_strcpy(content, f.file_data);
#line 21 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    core_file_File_destroy(&(f));
#line 23 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    return source_Source__new((source_Source){.path = path, .content = content});
}

#line 30 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
int32_t crow_main(void) {
#line 31 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    core_io_println("Crow Bootstrap Compiler v2");
#line 33 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    source_Source* src = crow_read_source_file("/home/andydevs69420/Documents/crowc/bootstrapv2/test.txt");
#line 35 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    parser_Parser p = parser_Parser__create((parser_Parser){.source = src}, true, false, false, false, false);
#line 39 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    parser_Parser_init(&(p));
#line 41 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    while (true) {
#line 41 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
        {
#line 42 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
            token_Token tok = parser_Parser_next_token(&(p));
#line 43 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
            if (tok.kind == token_TK_EOF) {
#line 43 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
                {
#line 44 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
                    break;
                }
            }
#line 46 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
            core_io_println(tok.value);
#line 47 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
            core_crow_mem_free(tok.value);
        }
    }
#line 50 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    source_Source_destroy(src);
#line 51 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    source_Source_free(src);
#line 54 "/home/andydevs69420/Documents/crowc/bootstrapv2/crow.rv"
    return 0;
}

void crow_initializer(void) {
    static bool initialized = false;
    if (initialized) return;
    initialized = true;
}

int main(void) {
    static core_gpa_GeneralPurposeAllocator core_gpa_runtime_allocator_storage;
    core_gpa_initializer();
    core_gpa_runtime_allocator = &core_gpa_runtime_allocator_storage;
    core_gpa_GeneralPurposeAllocator_construct(core_gpa_runtime_allocator);
    core_c_stdlib_initializer();
    core_c_string_initializer();
    core_c_stdio_initializer();
    core_gpa_initializer();
    core_crow_mem_initializer();
    core_io_initializer();
    core_file_initializer();
    core_extern_extern_initializer();
    core_path_initializer();
    position_initializer();
    token_initializer();
    source_initializer();
    core_stringbuilder_initializer();
    core_strconv_initializer();
    compile_error_initializer();
    core_string_initializer();
    keyword_initializer();
    parser_initializer();
    crow_initializer();
    int crowc_main_result = crow_main();
    core_gpa_GeneralPurposeAllocator_destroy(core_gpa_runtime_allocator);
    core_gpa_runtime_allocator = NULL;
    return crowc_main_result;
}

#endif
