#include "glob.h"
#include "../crow/mem.h"

#include <ctype.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>
#include <sys/stat.h>
#else
#include <dirent.h>
#include <sys/stat.h>
#endif

#define MAX_PATTERN_PARTS 128
#define MAX_RECURSION_DEPTH 128

typedef struct PathMatch {
    char *value;
    struct PathMatch *next;
} PathMatch;

typedef struct Expansion {
    char **parts;
    size_t count;
    size_t index;
    const char *prefix;
    size_t depth;
    PathMatch **head;
    PathMatch **tail;
} Expansion;

typedef void (*EntryCallback)(const char *name, int is_directory, void *data);

static char *copy_string(const char *value) {
    size_t length = strlen(value);
    char *copy = mem_allocate(length + 1);
    if (copy != NULL) {
        memcpy(copy, value, length + 1);
    }
    return copy;
}

static char *join_path(const char *directory, const char *name) {
    size_t directory_length = strlen(directory);
    size_t name_length = strlen(name);
    int separator = directory_length > 0
        && directory[directory_length - 1] != '/'
        && directory[directory_length - 1] != '\\';
    if (directory_length > (size_t)-1 - name_length - (size_t)separator - 1) {
        return NULL;
    }
    char *result = mem_allocate(directory_length + (size_t)separator
        + name_length + 1);
    if (result == NULL) {
        return NULL;
    }
    memcpy(result, directory, directory_length);
    if (separator) {
        result[directory_length] = '/';
    }
    memcpy(result + directory_length + (size_t)separator, name, name_length + 1);
    return result;
}

static int is_directory(const char *path) {
    struct stat status;
    if (stat(path, &status) != 0) {
        return 0;
    }
#ifdef _WIN32
    return (status.st_mode & _S_IFMT) == _S_IFDIR;
#else
    return S_ISDIR(status.st_mode);
#endif
}

static int is_regular_file(const char *path) {
    struct stat status;
    if (stat(path, &status) != 0) {
        return 0;
    }
#ifdef _WIN32
    return (status.st_mode & _S_IFMT) == _S_IFREG;
#else
    return S_ISREG(status.st_mode);
#endif
}

static int is_c_source(const char *path) {
    size_t length = strlen(path);
    return length >= 2 && path[length - 2] == '.'
        && (tolower((unsigned char)path[length - 1]) == 'c');
}

static int path_matches(const char *pattern, const char *value) {
    const char *star = NULL;
    const char *retry = NULL;
    while (*value != '\0') {
        if (*pattern == '?' || *pattern == *value) {
            pattern++;
            value++;
        } else if (*pattern == '*') {
            star = pattern++;
            retry = value;
        } else if (star != NULL) {
            pattern = star + 1;
            value = ++retry;
        } else {
            return 0;
        }
    }
    while (*pattern == '*') {
        pattern++;
    }
    return *pattern == '\0';
}

static int append_match(PathMatch **head, PathMatch **tail, const char *path) {
    for (PathMatch *item = *head; item != NULL; item = item->next) {
        if (strcmp(item->value, path) == 0) {
            return 1;
        }
    }
    PathMatch *item = mem_allocate(sizeof(*item));
    if (item == NULL) {
        return 0;
    }
    item->value = copy_string(path);
    if (item->value == NULL) {
        mem_free(item);
        return 0;
    }
    item->next = NULL;
    if (*tail == NULL) {
        *head = item;
    } else {
        (*tail)->next = item;
    }
    *tail = item;
    return 1;
}

void crowc_glob_free(void *matches) {
    PathMatch *item = matches;
    while (item != NULL) {
        PathMatch *next = item->next;
        mem_free(item->value);
        mem_free(item);
        item = next;
    }
}

static int expand(Expansion expansion);

static int expand_entry(
    const char *name,
    int directory,
    Expansion *expansion,
    int recursive
) {
    char *path = join_path(expansion->prefix, name);
    if (path == NULL) {
        return 0;
    }
    Expansion next = *expansion;
    next.prefix = path;
    next.depth++;
    int result = 1;
    if (recursive) {
        if (directory) {
            next.index = expansion->index;
            result = expand(next);
        } else if (expansion->index + 1 == expansion->count
            && is_c_source(path)) {
            result = append_match(
                expansion->head, expansion->tail, path
            );
        }
    } else if (path_matches(expansion->parts[expansion->index], name)) {
        next.index = expansion->index + 1;
        if (next.index < next.count && !directory) {
            result = 1;
        } else {
            result = expand(next);
        }
    }
    mem_free(path);
    return result;
}

typedef struct VisitContext {
    Expansion *expansion;
    int recursive;
    int failed;
} VisitContext;

static void visit_entry(const char *name, int is_dir, void *data) {
    VisitContext *context = data;
    if (context->failed || strcmp(name, ".") == 0 || strcmp(name, "..") == 0) {
        return;
    }
    if (!expand_entry(
        name, is_dir, context->expansion, context->recursive
    )) {
        context->failed = 1;
    }
}

static int visit_directory(
    const char *path,
    EntryCallback callback,
    void *data
) {
    const char *directory = path[0] == '\0' ? "." : path;
#ifdef _WIN32
    char *search = join_path(directory, "*");
    if (search == NULL) {
        return 0;
    }
    WIN32_FIND_DATAA entry;
    HANDLE handle = FindFirstFileA(search, &entry);
    mem_free(search);
    if (handle == INVALID_HANDLE_VALUE) {
        return 1;
    }
    do {
        callback(
            entry.cFileName,
            (entry.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0,
            data
        );
    } while (FindNextFileA(handle, &entry));
    FindClose(handle);
#else
    DIR *handle = opendir(directory);
    if (handle == NULL) {
        return 1;
    }
    struct dirent *entry;
    while ((entry = readdir(handle)) != NULL) {
        char *entry_path = join_path(directory, entry->d_name);
        if (entry_path == NULL) {
            closedir(handle);
            return 0;
        }
        int directory_entry = is_directory(entry_path);
        mem_free(entry_path);
        callback(entry->d_name, directory_entry, data);
    }
    closedir(handle);
#endif
    return 1;
}

static int expand(Expansion expansion) {
    if (expansion.depth > MAX_RECURSION_DEPTH) {
        return 1;
    }
    if (expansion.index == expansion.count) {
        if (is_regular_file(expansion.prefix)
            && is_c_source(expansion.prefix)) {
            return append_match(
                expansion.head, expansion.tail, expansion.prefix
            );
        }
        return 1;
    }

    const char *part = expansion.parts[expansion.index];
    if (strcmp(part, "**") == 0) {
        Expansion zero_depth = expansion;
        zero_depth.index++;
        if (!expand(zero_depth)) {
            return 0;
        }
        VisitContext context = {&expansion, 1, 0};
        return visit_directory(expansion.prefix, visit_entry, &context)
            && !context.failed;
    }

    if (strpbrk(part, "*?") == NULL) {
        char *path = join_path(expansion.prefix, part);
        if (path == NULL) {
            return 0;
        }
        Expansion next = expansion;
        next.prefix = path;
        next.index++;
        next.depth++;
        int result = 1;
        if (next.index == next.count || is_directory(path)) {
            result = expand(next);
        }
        mem_free(path);
        return result;
    }

    VisitContext context = {&expansion, 0, 0};
    return visit_directory(expansion.prefix, visit_entry, &context)
        && !context.failed;
}

int crowc_glob_sources(const char *pattern, void **matches) {
    if (pattern == NULL || matches == NULL) {
        return -1;
    }
    *matches = NULL;
    char *normalized = copy_string(pattern);
    if (normalized == NULL) {
        return -1;
    }
    for (char *character = normalized; *character != '\0'; character++) {
        if (*character == '\\') {
            *character = '/';
        }
    }

    char *prefix = "";
#ifdef _WIN32
    char drive_root[4] = {0, 0, 0, 0};
#endif
    size_t offset = 0;
    if (normalized[0] == '/') {
        prefix = "/";
        offset = 1;
#ifdef _WIN32
    } else if (normalized[0] != '\0' && normalized[1] == ':'
        && normalized[2] == '/') {
        drive_root[0] = normalized[0];
        drive_root[1] = ':';
        drive_root[2] = '/';
        prefix = drive_root;
        offset = 3;
#endif
    }

    char *parts[MAX_PATTERN_PARTS];
    size_t count = 0;
    char *part = strtok(normalized + offset, "/");
    while (part != NULL) {
        if (count == MAX_PATTERN_PARTS) {
            mem_free(normalized);
            return -1;
        }
        parts[count++] = part;
        part = strtok(NULL, "/");
    }

    PathMatch *head = NULL;
    PathMatch *tail = NULL;
    Expansion expansion = {
        parts, count, 0, prefix, 0, &head, &tail
    };
    int success = expand(expansion);
    mem_free(normalized);
    if (!success) {
        crowc_glob_free(head);
        return -1;
    }
    *matches = head;
    return 0;
}
