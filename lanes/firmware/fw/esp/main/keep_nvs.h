#ifndef KEEP_NVS_H
#define KEEP_NVS_H
#include <stdbool.h>
#include <stddef.h>
typedef enum { KEEP_OK = 0, KEEP_NEVER, KEEP_BAD } keep_t;   /* NEVER: flash works and holds neither the record nor its marker */
keep_t keep_load(const char *ns, void *o, size_t n);
bool keep_save(const char *ns, const void *b, size_t n);
#endif
