/* A05. Equality of two words as 1 or 0, from the top bit of (q OR -q). Mirrors EQ
   in BearSSL src/inner.h. */
#include "../ctm.h"

uint32_t ct_eq(uint32_t a, uint32_t b)
{
    uint32_t q = a ^ b;
    uint32_t neq = CTM_BARRIER32((q | -q) >> 31);
    return neq ^ 1u;
}
