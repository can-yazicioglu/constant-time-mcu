/* A16. Map the value 44 to 0 and keep 0 to 43, using the sign of (43 - a1) as a mask.
   Mirrors one line of decompose in the ML-DSA code that S4 Table 7 lists as fixed
   upstream. */
#include "../ctm.h"

int32_t ct_decompose_wrap(int32_t a1)
{
    int32_t mask = (int32_t)CTM_BARRIER32((uint32_t)((43 - a1) >> 31));
    a1 ^= mask & a1;
    return a1;
}
