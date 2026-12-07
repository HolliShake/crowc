#ifndef CROWC_PATH_H
#define CROWC_PATH_H

char *crowc_absolute_path(const char *path);
int crowc_create_parent_directories(const char *path);
char *crowc_runtime_rpath_option(void);

#endif
