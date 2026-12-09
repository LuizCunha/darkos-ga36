from pathlib import Path
p=Path('/src/es/es-core/src/platform.cpp')
s=p.read_text()
old='if (Utils::String::toLower(file).find("/bat") != std::string::npos)'
assert old in s
s=s.replace(old,'if (Utils::String::replace(Utils::FileSystem::readAllText(file + "/type"), "\\n", "") == "Battery")')
s='#include "Ga36Power.h"\n'+s
start=s.index('int queryBatteryLevel()\n{')
end=s.index('float queryBatteryVoltage()',start)
s=s[:start]+'''int queryBatteryLevel()
{
    return ga36BatteryPercent(Utils::FileSystem::readAllText(queryBatteryRootPath() + "/capacity"));
}

bool queryBatteryCharging()
{
    return ga36BatteryCharging(Utils::FileSystem::readAllText(queryBatteryRootPath() + "/status"));
}

'''+s[end:]
old='ret.level = queryBatteryLevel();'
assert old in s
s=s.replace(old,old+'\n            if (ret.level < 0) { ret.hasBattery = false; return ret; }')
p.write_text(s)
