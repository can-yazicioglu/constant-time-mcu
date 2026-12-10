/* A09. Read entry idx of a sixteen-word table by reading every entry and keeping one
   with a mask. Mirrors the constant-time table access of BearSSL modular
   exponentiation that S3 analyses. */
#include "../ctm.h"

static uint32_t eq_mask(uint32_t a, uint32_t b)
{
    uint32_t q = a ^ b;
    return ((q | -q) >> 31) - 1u;
}

uint32_t ct_table_scan(const uint32_t *table, uint32_t idx)
{
    uint32_t acc = 0;
    for (uint32_t i = 0; i < 16; i++) {
        uint32_t mask = CTM_BARRIER32(eq_mask(i, idx));
        acc |= mask & table[i];
    }
    return acc;
}
