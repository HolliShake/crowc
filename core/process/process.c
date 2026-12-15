#include "process.h"
#include "../crow/mem.h"

#ifdef _WIN32
#include <process.h>
#include <stdint.h>

int crowc_process_run(const char *path) {
    const char *const arguments[] = {path, NULL};
    intptr_t status = _spawnv(_P_WAIT, path, arguments);
    return status < 0 ? -1 : (int)status;
}
#else
#include <errno.h>
#include <stdint.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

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

static char *absolute_path(const char *path) {
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *resolved = mem_allocate(length + 1);
        if (resolved != NULL) {
            memcpy(resolved, path, length + 1);
        }
        return resolved;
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
    char *result = mem_allocate(directory_length + path_length + 2);
    if (result == NULL) {
        mem_free(directory);
        return NULL;
    }
    memcpy(result, directory, directory_length);
    result[directory_length] = '/';
    memcpy(result + directory_length + 1, path, path_length + 1);
    mem_free(directory);
    return result;
}

int crowc_process_run(const char *path) {
    char *resolved = absolute_path(path);
    if (resolved == NULL) {
        return -1;
    }

    pid_t child = fork();
    if (child < 0) {
        mem_free(resolved);
        return -1;
    }
    if (child == 0) {
        char *const arguments[] = {resolved, NULL};
        execv(resolved, arguments);
        _exit(127);
    }

    int status;
    while (waitpid(child, &status, 0) < 0) {
        if (errno != EINTR) {
            mem_free(resolved);
            return -1;
        }
    }
    mem_free(resolved);
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    if (WIFSIGNALED(status)) {
        return 128 + WTERMSIG(status);
    }
    return 1;
}
#endif
