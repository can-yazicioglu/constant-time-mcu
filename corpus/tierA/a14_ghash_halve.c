/* A14. One GHASH key-schedule step: shift right by one and fold the lost bit back with
   a multiplication by that bit. Mirrors the Botan GHASH code of S1 Section 6.2
   (CVE-2024-50382). */
#include "../ctm.h"

void ct_ghash_halve(const uint64_t *h, uint64_t *out)
{
    const uint64_t R = 0xE100000000000000u;
    uint64_t carry = R * CTM_BARRIER64(h[1] & 1u);
    out[0] = (h[0] >> 1) ^ carry;
}
