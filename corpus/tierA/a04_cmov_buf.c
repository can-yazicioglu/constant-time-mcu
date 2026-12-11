/* A04. Conditional copy of a 32-byte buffer with a byte mask. Mirrors cmov in the
   Kyber reference verify.c. At both pinned Kyber commits that cmov puts an empty asm
   statement on b before the negation. The plain form here leaves it out, and the
   barrier variants put CTM_BARRIER32 on the negated mask instead. */
#include "../ctm.h"

void ct_cmov_buf(uint8_t *r, const uint8_t *x, uint32_t b)
{
    uint8_t mask = (uint8_t)CTM_BARRIER32(-(uint8_t)b);
    for (int i = 0; i < 32; i++)
        r[i] ^= mask & (r[i] ^ x[i]);
}
