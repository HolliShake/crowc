#include "path.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#include <sys/stat.h>
#else
#include <sys/stat.h>
#include <unistd.h>
#endif

#ifndef _WIN32
static void normalize_absolute_path(char *path);
#endif

char *crowc_absolute_path(const char *path) {
    if (path == NULL) {
        return NULL;
    }
#ifdef _WIN32
    return _fullpath(NULL, path, 0);
#else
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *absolute = malloc(length + 1);
        if (absolute != NULL) {
            memcpy(absolute, path, length + 1);
            normalize_absolute_path(absolute);
        }
        return absolute;
    }

    char *directory = getcwd(NULL, 0);
    if (directory == NULL) {
        return NULL;
    }
    size_t directory_length = strlen(directory);
    size_t path_length = strlen(path);
    if (directory_length > (size_t)-1 - path_length - 2) {
        free(directory);
        errno = ENAMETOOLONG;
        return NULL;
    }
    char *absolute = malloc(directory_length + path_length + 2);
    if (absolute != NULL) {
        memcpy(absolute, directory, directory_length);
        absolute[directory_length] = '/';
        memcpy(absolute + directory_length + 1, path, path_length + 1);
        normalize_absolute_path(absolute);
    }
    free(directory);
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
    char *copy = malloc(strlen(path) + 1);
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
    free(copy);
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
