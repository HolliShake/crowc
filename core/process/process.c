#include "process.h"

#ifdef _WIN32
#include <process.h>
#include <stdlib.h>
#include <stdint.h>

int crowc_process_run(const char *path) {
    const char *const arguments[] = {path, NULL};
    intptr_t status = _spawnv(_P_WAIT, path, arguments);
    return status < 0 ? -1 : (int)status;
}
#else
#include <errno.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

static char *absolute_path(const char *path) {
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *resolved = malloc(length + 1);
        if (resolved != NULL) {
            memcpy(resolved, path, length + 1);
        }
        return resolved;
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
    char *result = malloc(directory_length + path_length + 2);
    if (result == NULL) {
        free(directory);
        return NULL;
    }
    memcpy(result, directory, directory_length);
    result[directory_length] = '/';
    memcpy(result + directory_length + 1, path, path_length + 1);
    free(directory);
    return result;
}

int crowc_process_run(const char *path) {
    char *resolved = absolute_path(path);
    if (resolved == NULL) {
        return -1;
    }

    pid_t child = fork();
    if (child < 0) {
        free(resolved);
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
            free(resolved);
            return -1;
        }
    }
    free(resolved);
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    if (WIFSIGNALED(status)) {
        return 128 + WTERMSIG(status);
    }
    return 1;
}
#endif
