

#ifndef CROWC_EXTERN_H
#define CROWC_EXTERN_H


#pragma region GLOB_CODE
int crowc_glob_sources(const char *pattern, void **matches);
void crowc_glob_free(void *matches);
#pragma endregion


#pragma region PROCESS_CODE
int crowc_process_run(const char *path);
#pragma endregion


#pragma region PATH_CODE
char *crowc_absolute_path(const char *path);
int crowc_create_parent_directories(const char *path);
char *crowc_runtime_rpath_option(void);
#pragma endregion


#endif
