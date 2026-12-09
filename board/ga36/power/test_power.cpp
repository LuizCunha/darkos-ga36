#include "Ga36Power.h"
#include <cassert>
int main() {
    assert(ga36BatteryPercent("42\n")==42);
    assert(ga36BatteryPercent("0")==0);
    assert(ga36BatteryPercent("100")==100);
    for(auto s:{"", "bad", "101", "-1", "20bad"}) assert(ga36BatteryPercent(s)==-1);
    assert(ga36BatteryCharging("Charging\n"));
    for(auto s:{"Discharging\n","Full\n","Not charging\n","Unknown\n",""}) assert(!ga36BatteryCharging(s));
}
