/* Minimal string.h for freestanding builds of third-party code. The functions are
   defined in runtime/rt.c. */
#ifndef CTM_STRING_H
#define CTM_STRING_H
#include <stddef.h>
void *memcpy(void *dst, const void *src, size_t n);
void *memmove(void *dst, const void *src, size_t n);
void *memset(void *dst, int c, size_t n);
int memcmp(const void *a, const void *b, size_t n);
#endif
