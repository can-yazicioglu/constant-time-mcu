/* A07. Zero test as a mask, from the top bit of (NOT a AND (a - 1)). Mirrors
   constant_time_is_zero_w in BoringSSL crypto/internal.h. */
#include "../ctm.h"

uint32_t ct_is_zero_mask(uint32_t a)
{
    uint32_t t = ~a & (a - 1u);
    return CTM_BARRIER32(0u - (t >> 31));
}
