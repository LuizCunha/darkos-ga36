#include "Ga36Hardware.h"
#include "Ga36Power.h"
#include <cassert>
#include <iostream>
int main(int argc,char**argv){
 assert(argc==2);std::string root=argv[1];
 {std::ofstream f(root+"/max_brightness");f<<10;}
 {std::ofstream f(root+"/brightness");f<<5;}
 assert(ga36BrightnessPercent(root)==50);
 assert(ga36SetBrightness(5,root));assert(ga36ReadInteger(root+"/brightness")==1);
 assert(ga36SetBrightness(100,root));assert(ga36BrightnessPercent(root)==100);
 assert(!ga36SetBrightness(0,root));assert(!ga36SetBrightness(101,root));
 {std::ofstream f(root+"/max_brightness");f<<"bad";}
 assert(ga36BrightnessPercent(root)==-1);assert(!ga36SetBrightness(50,root));
 assert(ga36BrightnessPercent(root+"/absent")==-1);
 assert(ga36LowBattery(0,false));assert(ga36LowBattery(15,false));
 assert(!ga36LowBattery(-1,false));assert(!ga36LowBattery(16,false));assert(!ga36LowBattery(5,true));
 assert(ga36BatteryPercent("55\n")==55);assert(ga36BatteryPercent("invalid")==-1);
 assert(ga36BatteryCharging("Charging\n"));assert(!ga36BatteryCharging("Full"));
 std::cout<<"PASS: brightness minimum/maximum/invalid input and battery low/charging/unknown\n";
}
