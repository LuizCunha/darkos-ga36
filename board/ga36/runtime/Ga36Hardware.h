#pragma once
#include <fstream>
#include <string>
#include <algorithm>
inline int ga36ReadInteger(const std::string& file) {
    std::ifstream in(file); long value; std::string extra;
    if (!(in >> value) || (in >> extra) || value < 0 || value > 65535) return -1;
    return static_cast<int>(value);
}
inline int ga36BrightnessPercent(const std::string& root="/sys/class/backlight/backlight") {
    int maximum=ga36ReadInteger(root+"/max_brightness"),raw=ga36ReadInteger(root+"/brightness");
    if(maximum<=0 || raw<0 || raw>maximum) return -1;
    return (raw*100+maximum/2)/maximum;
}
inline bool ga36SetBrightness(int percent,const std::string& root="/sys/class/backlight/backlight") {
    int maximum=ga36ReadInteger(root+"/max_brightness");
    if(maximum<=0 || percent<5 || percent>100) return false;
    int raw=std::max(1,std::min(maximum,(percent*maximum+50)/100));
    std::ofstream out(root+"/brightness"); out << raw << '\n'; out.flush();
    return out.good();
}
inline bool ga36LowBattery(int percent,bool charging) {
    return percent>=0 && percent<=15 && !charging;
}
