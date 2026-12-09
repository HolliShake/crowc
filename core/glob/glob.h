#ifndef CROWC_GLOB_H
#define CROWC_GLOB_H

int crowc_glob_sources(const char *pattern, void **matches);
void crowc_glob_free(void *matches);

#endif
