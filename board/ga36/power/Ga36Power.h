#pragma once
#include <string>
inline int ga36BatteryPercent(const std::string& value) {
    try {
        std::size_t end;
        int n=std::stoi(value,&end);
        if(value.find_first_not_of(" \t\r\n",end)!=std::string::npos || n<0 || n>100) return -1;
        return n;
    } catch(...) { return -1; }
}
inline bool ga36BatteryCharging(const std::string& value) {
    return value=="Charging" || value=="Charging\n";
}
