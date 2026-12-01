// Test fixture of G2: the satisfy relationship names a part that the pump does not own.
package Unknown {
    part def <'X-ME01'> Thing;
    part def <'X-ME02'> Pump {
        part thing : Thing;
    }
    requirement def <'X-R01'> Need;
    part pump : Pump;
    requirement r01 : Need;
    satisfy r01 by pump.ghost;
}
