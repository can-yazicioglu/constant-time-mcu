/* A11. Expand four message bytes into 32 coefficients, each 0 or 1665, through a mask
   made from one message bit. Mirrors poly_frommsg of the Kyber reference before the
   fix of 3 June 2024, on a smaller size. */
#include "../ctm.h"

void ct_frommsg_bits(int16_t *r, const uint8_t *msg)
{
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 8; j++) {
            int16_t mask = (int16_t)CTM_BARRIER32(-(int16_t)((msg[i] >> j) & 1));
            r[8 * i + j] = mask & 1665;
        }
    }
}
