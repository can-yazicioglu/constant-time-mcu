/* A13. Addition of two 128-bit numbers held as two 64-bit words, with the carry taken
   from a comparison. Mirrors the 128-bit helper type of Botan that S1 Section 6.2
   analyses. */
#include "../ctm.h"

void ct_add128(uint64_t *x, const uint64_t *y)
{
    x[0] += y[0];
    uint64_t carry = CTM_BARRIER64(x[0] < y[0]);
    x[1] += y[1] + carry;
}
