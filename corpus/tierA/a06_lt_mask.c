/* A06. Unsigned less-than as an all-ones or all-zero mask. Mirrors
   constant_time_lt_w in BoringSSL crypto/internal.h. */
#include "../ctm.h"

uint32_t ct_lt_mask(uint32_t a, uint32_t b)
{
    uint32_t t = a ^ ((a ^ b) | ((a - b) ^ a));
    return CTM_BARRIER32(0u - (t >> 31));
}
