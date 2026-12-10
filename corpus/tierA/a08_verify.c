/* A08. Comparison of two 32-byte buffers that returns 0 when equal and 1 otherwise,
   with no early exit. Mirrors verify in the Kyber reference verify.c. */
#include "../ctm.h"

uint32_t ct_verify(const uint8_t *a, const uint8_t *b)
{
    uint8_t r = 0;
    for (int i = 0; i < 32; i++)
        r |= a[i] ^ b[i];
    uint64_t wide = CTM_BARRIER64(r);
    return (uint32_t)((-wide) >> 63);
}
