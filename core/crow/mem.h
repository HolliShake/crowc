#ifndef CROW_MEM_H
#define CROW_MEM_H

#include <stddef.h>

void *mem_allocate(size_t size);
void *mem_resize(void *ptr, size_t new_size);
void mem_free(void *ptr);

#endif
