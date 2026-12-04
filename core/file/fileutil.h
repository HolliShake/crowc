#ifndef CROW_FILEUTIL_H
#define CROW_FILEUTIL_H

#include <stdio.h>
#include <stdlib.h>

/**
 * Reads the contents of a file at the given path.
 * Returns a dynamically allocated string containing the file contents.
 * The caller is responsible for freeing the returned string.
 */
char* read_file(const char* path);

#endif // CROW_FILEUTIL_H