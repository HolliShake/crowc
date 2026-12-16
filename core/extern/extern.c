#include <math.h>
#include <ctype.h>
#include <errno.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef CROW_MEM_EXTERN_DECLS
#define CROW_MEM_EXTERN_DECLS
extern void *core_crow_mem_allocate(size_t size);
extern void *core_crow_mem_resize(void *ptr, size_t new_size);
extern void core_crow_mem_free(void *ptr);
#endif

#ifdef _WIN32
#include <direct.h>
#include <process.h>
#include <sys/stat.h>
#include <windows.h>
#else
#include <dirent.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>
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
    char *copy = core_crow_mem_allocate(length + 1);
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
    char *result = core_crow_mem_allocate(directory_length + (size_t)separator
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
    PathMatch *item = core_crow_mem_allocate(sizeof(*item));
    if (item == NULL) {
        return 0;
    }
    item->value = copy_string(path);
    if (item->value == NULL) {
        core_crow_mem_free(item);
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
        core_crow_mem_free(item->value);
        core_crow_mem_free(item);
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
    core_crow_mem_free(path);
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
    core_crow_mem_free(search);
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
        core_crow_mem_free(entry_path);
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
        core_crow_mem_free(path);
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
            core_crow_mem_free(normalized);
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
    core_crow_mem_free(normalized);
    if (!success) {
        crowc_glob_free(head);
        return -1;
    }
    *matches = head;
    return 0;
}

#ifndef _WIN32
static void normalize_absolute_path(char *path);

static char *get_current_directory(void) {
    size_t capacity = 256;
    for (;;) {
        char *directory = core_crow_mem_allocate(capacity);
        if (directory == NULL) {
            return NULL;
        }
        if (getcwd(directory, capacity) != NULL) {
            return directory;
        }
        int error = errno;
        core_crow_mem_free(directory);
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
    char *absolute = core_crow_mem_allocate((size_t)required);
    if (absolute == NULL) {
        return NULL;
    }
    DWORD written = GetFullPathNameA(path, required, absolute, NULL);
    if (written == 0 || written >= required) {
        core_crow_mem_free(absolute);
        return NULL;
    }
    return absolute;
#else
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *absolute = core_crow_mem_allocate(length + 1);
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
        core_crow_mem_free(directory);
        errno = ENAMETOOLONG;
        return NULL;
    }
    char *absolute = core_crow_mem_allocate(directory_length + path_length + 2);
    if (absolute != NULL) {
        memcpy(absolute, directory, directory_length);
        absolute[directory_length] = '/';
        memcpy(absolute + directory_length + 1, path, path_length + 1);
        normalize_absolute_path(absolute);
    }
    core_crow_mem_free(directory);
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
    char *copy = core_crow_mem_allocate(strlen(path) + 1);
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
    core_crow_mem_free(copy);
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

#ifdef _WIN32
int crowc_process_run(const char *path) {
    const char *const arguments[] = {path, NULL};
    intptr_t status = _spawnv(_P_WAIT, path, arguments);
    return status < 0 ? -1 : (int)status;
}
#else
static char *absolute_path(const char *path) {
    if (path[0] == '/') {
        size_t length = strlen(path);
        char *resolved = core_crow_mem_allocate(length + 1);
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
        core_crow_mem_free(directory);
        errno = ENAMETOOLONG;
        return NULL;
    }
    char *result = core_crow_mem_allocate(directory_length + path_length + 2);
    if (result == NULL) {
        core_crow_mem_free(directory);
        return NULL;
    }
    memcpy(result, directory, directory_length);
    result[directory_length] = '/';
    memcpy(result + directory_length + 1, path, path_length + 1);
    core_crow_mem_free(directory);
    return result;
}

int crowc_process_run(const char *path) {
    char *resolved = absolute_path(path);
    if (resolved == NULL) {
        return -1;
    }

    pid_t child = fork();
    if (child < 0) {
        core_crow_mem_free(resolved);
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
            core_crow_mem_free(resolved);
            return -1;
        }
    }
    core_crow_mem_free(resolved);
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    if (WIFSIGNALED(status)) {
        return 128 + WTERMSIG(status);
    }
    return 1;
}
#endif



#pragma region STRCONV_CODE
 
/* ------------------------------------------------------------------------- */
/* Integer conversion                                                        */
/* ------------------------------------------------------------------------- */
 
/* Longest output: "-9223372036854775808" = 20 chars, "18446744073709551615" = 20 chars. */
#define CROWC_STRCONV_BUF_SIZE 24
 
/* Converts an unsigned magnitude (with optional '-' prefix) to a heap string. */
static char* crowc_strconv_u64_impl(uint64_t value, int negative)
{
    char buf[CROWC_STRCONV_BUF_SIZE];
    char* end = buf + CROWC_STRCONV_BUF_SIZE;
    char* p = end;
 
    *--p = '\0';
 
    do {
        *--p = (char)('0' + (value % 10));
        value /= 10;
    } while (value != 0);
 
    if (negative) {
        *--p = '-';
    }
 
    size_t len = (size_t)(end - p); /* includes null terminator */
    char* result = (char*)malloc(len);
    if (result == NULL) {
        return NULL;
    }
 
    memcpy(result, p, len);
    return result;
}
 
char* crowc_strconv_i32_to_string(int32_t value)
{
    if (value < 0) {
        /* Negate in unsigned space so INT32_MIN is safe. */
        return crowc_strconv_u64_impl((uint64_t)0 - (uint64_t)(int64_t)value, 1);
    }
    return crowc_strconv_u64_impl((uint64_t)value, 0);
}
 
char* crowc_strconv_i64_to_string(int64_t value)
{
    if (value < 0) {
        /* Unsigned negation is well-defined, even for INT64_MIN. */
        return crowc_strconv_u64_impl((uint64_t)0 - (uint64_t)value, 1);
    }
    return crowc_strconv_u64_impl((uint64_t)value, 0);
}
 
char* crowc_strconv_u32_to_string(uint32_t value)
{
    return crowc_strconv_u64_impl((uint64_t)value, 0);
}
 
char* crowc_strconv_u64_to_string(uint64_t value)
{
    return crowc_strconv_u64_impl(value, 0);
}
 
char* crowc_strconv_usize_to_string(size_t value)
{
    return crowc_strconv_u64_impl((uint64_t)value, 0);
}
 
/* ------------------------------------------------------------------------- */
/* Floating-point conversion                                                 */
/* ------------------------------------------------------------------------- */
 
/* Longest: "-1.7976931348623157e+308" = 24 chars, plus ".0" margin and '\0'. */
#define CROWC_STRCONV_FP_BUF_SIZE 32
 
/* Fixes locale separators, appends ".0" to integral-looking output, returns heap copy. */
static char* crowc_strconv_fp_finish(char* buf)
{
    int looks_integral = 1;
 
    for (char* c = buf; *c != '\0'; ++c) {
        if (*c == ',') {
            *c = '.'; /* guard against locales that use ',' as decimal separator */
        }
        if (*c == '.' || *c == 'e' || *c == 'E') {
            looks_integral = 0;
        }
    }
 
    if (looks_integral) {
        size_t n = strlen(buf);
        buf[n]     = '.';
        buf[n + 1] = '0';
        buf[n + 2] = '\0';
    }
 
    size_t len = strlen(buf) + 1;
    char* result = (char*)malloc(len);
    if (result == NULL) {
        return NULL;
    }
    memcpy(result, buf, len);
    return result;
}
 
static char* crowc_strconv_nonfinite(double value)
{
    const char* s = isnan(value) ? "nan" : (value < 0 ? "-inf" : "inf");
    size_t len = strlen(s) + 1;
    char* result = (char*)malloc(len);
    if (result == NULL) {
        return NULL;
    }
    memcpy(result, s, len);
    return result;
}
 
char* crowc_strconv_f32_to_string(float value)
{
    char buf[CROWC_STRCONV_FP_BUF_SIZE];
 
    if (!isfinite(value)) {
        return crowc_strconv_nonfinite((double)value);
    }
 
    /* A float needs at most 9 significant digits to round-trip. */
    for (int prec = 1; prec <= 9; ++prec) {
        snprintf(buf, sizeof buf, "%.*g", prec, (double)value);
        if (strtof(buf, NULL) == value) {
            break;
        }
    }
 
    return crowc_strconv_fp_finish(buf);
}
 
char* crowc_strconv_f64_to_string(double value)
{
    char buf[CROWC_STRCONV_FP_BUF_SIZE];
 
    if (!isfinite(value)) {
        return crowc_strconv_nonfinite(value);
    }
 
    /* A double needs at most 17 significant digits to round-trip. */
    for (int prec = 1; prec <= 17; ++prec) {
        snprintf(buf, sizeof buf, "%.*g", prec, value);
        if (strtod(buf, NULL) == value) {
            break;
        }
    }
 
    return crowc_strconv_fp_finish(buf);
}
 
#pragma endregion