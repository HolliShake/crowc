

#ifndef CROWC_EXTERN_H
#define CROWC_EXTERN_H


#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <stddef.h>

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


#pragma region STRCONV_CODE
char* crowc_strconv_i32_to_string(int32_t value);
char* crowc_strconv_i64_to_string(int64_t value);
char* crowc_strconv_u32_to_string(uint32_t value);
char* crowc_strconv_u64_to_string(uint64_t value);
char* crowc_strconv_usize_to_string(size_t value);
char* crowc_strconv_f32_to_string(float value);
char* crowc_strconv_f64_to_string(double value);
#pragma endregion


#endif
