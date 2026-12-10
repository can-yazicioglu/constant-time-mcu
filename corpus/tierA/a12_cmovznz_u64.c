/* A12. Four-limb conditional move of 64-bit words, selected by whether cin is zero.
   Mirrors cmovznz4 of HACL* P-256, which S1 Section 6.1 analyses. The equality mask
   follows the arithmetic of FStar_UInt64_eq_mask in the karamel support library that
   HACL* uses: the top bit of (d OR -d) is set exactly when d is not zero. */
#include "../ctm.h"

static uint64_t eq_mask64(uint64_t a, uint64_t b)
{
    uint64_t d = a ^ b;
    return ((d | (0 - d)) >> 63) - 1u;
}

void ct_cmovznz_u64(uint32_t cin, const uint64_t *x, const uint64_t *y, uint64_t *r)
{
    uint64_t mask = CTM_BARRIER64(~eq_mask64(cin, 0));
    for (int k = 0; k < 4; k++)
        r[k] = (y[k] & mask) | (x[k] & ~mask);
}
