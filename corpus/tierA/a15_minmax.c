/* A15. Put the smaller of two signed words first, without a comparison. Mirrors the
   minmax function in polyvec.c of the HAETAE reference code, which a reply of
   15 July 2024 in the S5 thread discusses. The function follows its arithmetic in this
   repository's own form: the top bit of y - x, corrected where the signs of x and y
   differ, is 1 exactly when y < x. */
#include "../ctm.h"

void ct_minmax(int32_t *x, int32_t *y)
{
    uint32_t u = (uint32_t)*x, v = (uint32_t)*y;
    uint32_t differ = u ^ v;
    uint32_t sub = v - u;
    uint32_t y_less = (sub ^ (differ & (sub ^ v))) >> 31;
    uint32_t swap = CTM_BARRIER32(0u - y_less) & differ;
    *x = (int32_t)(u ^ swap);
    *y = (int32_t)(v ^ swap);
}
