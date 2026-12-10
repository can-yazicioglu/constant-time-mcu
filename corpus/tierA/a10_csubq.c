/* A10. Conditional subtraction of q = 3329: subtract, then add q back when the result
   is negative, using the sign as a mask. Mirrors the line that adds q under a sign
   mask in the Libgcrypt Kyber code that S4 Table 10 lists. */
#include "../ctm.h"

int32_t ct_csubq(int32_t a)
{
    a -= 3329;
    int32_t mask = (int32_t)CTM_BARRIER32((uint32_t)(a >> 31));
    a += mask & 3329;
    return a;
}
