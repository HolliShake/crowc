#include "path.h"
#include "../crow/mem.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#include <sys/stat.h>
#include <windows.h>
#else
#include <sys/stat.h>
#include <unistd.h>
#endif

#ifndef _WIN32
static void normalize_absolute_path(char *path);

static char *get_current_directory(void) {
    size_t capacity = 256;
    for (;;) {
        char *directory = mem_allocate(capacity);
        if (directory == NULL) {
            return NULL;
        }
        if (getcwd(directory, capacity) != NULL) {
            return directory;
        }
        int error = errno;
        mem_free(directory);
        if (error != ERANGE) {
            errno = error;
            return NULL;
        }
        if (capacity > (size_t)-1 / 2) {
            errno = ERANGE;
            return NULL;
        }
        capacity *= 2;
    }
}
#endif

char *crowc_absolute_path(const char *path) {
    if (path == NULL) {
        return NULL;
    }
#ifdef _WIN32
    DWORD required = GetFullPathNameA(path, 0, NULL, NULL);
    if (required == 0) {
        return NULL;
    }
    char *absolute = mem_allocate((size_t)required);
    if (absolute == NULL) {
        return NULL;
    }
    DWORD written = GetFullPathNameA(path, required, absolute, NULL);
    if (written == 0 || written >= required) {
        mem_free(absolute);
        return NULL;
    }
    return absolute;
#else
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *absolute = mem_allocate(length + 1);
        if (absolute != NULL) {
            memcpy(absolute, path, length + 1);
            normalize_absolute_path(absolute);
        }
        return absolute;
    }

    char *directory = get_current_directory();
    if (directory == NULL) {
        return NULL;
    }
    size_t directory_length = strlen(directory);
    size_t path_length = strlen(path);
    if (directory_length > (size_t)-1 - path_length - 2) {
        mem_free(directory);
        errno = ENAMETOOLONG;
        return NULL;
    }
    char *absolute = mem_allocate(directory_length + path_length + 2);
    if (absolute != NULL) {
        memcpy(absolute, directory, directory_length);
        absolute[directory_length] = '/';
        memcpy(absolute + directory_length + 1, path, path_length + 1);
        normalize_absolute_path(absolute);
    }
    mem_free(directory);
    return absolute;
#endif
}

static int make_directory(const char *path) {
#ifdef _WIN32
    if (_mkdir(path) == 0 || errno == EEXIST) {
#else
    if (mkdir(path, 0777) == 0 || errno == EEXIST) {
#endif
        struct stat status;
        return stat(path, &status) == 0
#ifdef _WIN32
            && (status.st_mode & _S_IFMT) == _S_IFDIR;
#else
            && S_ISDIR(status.st_mode);
#endif
    }
    return 0;
}

#ifndef _WIN32
static void normalize_absolute_path(char *path) {
    size_t read_index = 0;
    size_t write_index = 1;
    path[0] = '/';
    while (path[read_index] != '\0') {
        while (path[read_index] == '/') {
            read_index++;
        }
        size_t start = read_index;
        while (path[read_index] != '\0' && path[read_index] != '/') {
            read_index++;
        }
        size_t length = read_index - start;
        if (length == 0 || (length == 1 && path[start] == '.')) {
            continue;
        }
        if (length == 2 && path[start] == '.' && path[start + 1] == '.') {
            if (write_index > 1) {
                write_index--;
                while (write_index > 1 && path[write_index - 1] != '/') {
                    write_index--;
                }
            }
            continue;
        }
        if (write_index > 1) {
            path[write_index++] = '/';
        }
        memmove(path + write_index, path + start, length);
        write_index += length;
    }
    path[write_index] = '\0';
}
#endif

int crowc_create_parent_directories(const char *path) {
    if (path == NULL) {
        return 0;
    }
    char *copy = mem_allocate(strlen(path) + 1);
    if (copy == NULL) {
        return 0;
    }
    strcpy(copy, path);
    size_t start = 1;
#ifdef _WIN32
    if (copy[0] != '\0' && copy[1] == ':') {
        start = 3;
    }
#endif
    int success = 1;
    for (size_t index = start; copy[index] != '\0'; index++) {
        if (copy[index] != '/' && copy[index] != '\\') {
            continue;
        }
        char separator = copy[index];
        copy[index] = '\0';
        if (copy[0] != '\0' && !make_directory(copy)) {
            success = 0;
            copy[index] = separator;
            break;
        }
        copy[index] = separator;
    }
    mem_free(copy);
    return success;
}

char *crowc_runtime_rpath_option(void) {
#if defined(__linux__)
    return "-Wl,-rpath=$ORIGIN/third_party/tinycc-runtime";
#elif defined(__APPLE__)
    return "-Wl,-rpath,@loader_path/third_party/tinycc-runtime";
#else
    return "";
#endif
}
