from pathlib import Path
import json
s=Path('/src/es')
def function(text,signature,body):
    a=text.index(signature);start=text.index('{',a);level=1;i=start+1
    while level:
        if text[i]=='{':level+=1
        elif text[i]=='}':level-=1
        i+=1
    return text[:a]+signature+'\n{\n'+body+'\n}'+text[i:]
p=s/'es-app/src/ApiSystem.cpp';t=p.read_text();t='#include "Ga36Hardware.h"\n'+t
t=function(t,'int ApiSystem::getBrightnessLevel()','    return ga36BrightnessPercent();')
t=function(t,'bool ApiSystem::getBrighness(int& value)','    value=ga36BrightnessPercent(); return value>=0;')
t=function(t,'void ApiSystem::setBrighness(int value)','    if(!ga36SetBrightness(value)) LOG(LogError) << "GA36: brightness write failed";')
p.write_text(t)
p=s/'es-core/src/DisplayPanelControl.cpp';t=p.read_text();t='#include "Ga36Hardware.h"\n'+t
t=function(t,'int DisplayPanelControl::getBrightness()','    return ga36ReadInteger(std::string(BACKLIGHT_BRIGHTNESS_NAME));')
t=function(t,'int DisplayPanelControl::getMaxBrightness() const','    return ga36ReadInteger(std::string(BACKLIGHT_BRIGHTNESS_MAX_NAME));')
t=function(t,'int DisplayPanelControl::getBrightnessLevel()','    return ga36BrightnessPercent();')
t=function(t,'void DisplayPanelControl::setBrightnessLevel(int brightness_level)','    if(!ga36SetBrightness(brightness_level)) LOG(LogError) << "GA36: brightness write failed";')
p.write_text(t)
p=s/'es-app/src/guis/GuiMenu.cpp';t=p.read_text()
a=t.index('\taddEntry(_("BAT")');b=t.index('\n\taddChild(&mMenu);',a)
t=t[:a]+'''    auto battery = ApiSystem::getInstance()->getBatteryInformation(true);
    std::string batteryText = _("BATTERY") + ": " + (battery.hasBattery ? std::to_string(battery.level)+"%" : _("UNAVAILABLE"));
    if (battery.hasBattery && battery.isCharging) batteryText += " - " + _("CHARGING");
    addEntry(batteryText, false, [this] {});
    addEntry("dArkOS-GA36", false, [this] {});
'''+t[b:]
t=t.replace('1.0f, 100.f, 1.0f, "%"','10.0f, 100.f, 10.0f, "%"',1)
t=t.replace('brightnessComponent->setValue((float) ApiSystem::getInstance()->getBrightnessLevel());','brightnessComponent->setValue((float) std::max(10, ApiSystem::getInstance()->getBrightnessLevel()));',1)
# Fixed GA36 codec/output, avoid exposing desktop ALSA device names as user choices.
a=t.index('\t\t// audio card',t.index('void GuiMenu::openSoundSettings'))
b=t.index('#endif',a)
# The first #endif belongs to _RPI_; select the one following the device UI.
b=t.index('#endif',t.index('auto vol_dev',a))
t=t[:a]+'''        auto output = std::make_shared<OptionListComponent<std::string>>(mWindow, _("AUDIO OUTPUT"), false);
        std::string current = Utils::String::trim(getShOutput("/usr/local/bin/ga36-audio output"));
        if (current != "speaker" && current != "headphones") output->add(_("UNAVAILABLE"), "unknown", true);
        output->add(_("SPEAKER"), "speaker", current == "speaker");
        output->add(_("HEADPHONES"), "headphones", current == "headphones");
        s->addWithLabel(_("AUDIO OUTPUT"), output);
        s->addSaveFunc([this, output, current] {
            std::string selected=output->getSelected();
            if (selected != current && (selected == "speaker" || selected == "headphones")) {
                if (!executeSystemScript("/usr/local/bin/ga36-audio " + selected))
                    mWindow->pushGui(new GuiMsgBox(mWindow, _("AUDIO OUTPUT CHANGE FAILED")));
            }
        });
'''+t[b:]
p.write_text(t)
p=s/'es-core/src/components/ControllerActivityComponent.cpp';t=p.read_text();t='#include "Ga36Hardware.h"\n#include "Window.h"\n'+t
anchor='\tBatteryInformation info = queryBatteryInformation(false);'
assert anchor in t
t=t.replace(anchor,anchor+'''
    static bool lowBatteryWarned = false;
    if (!info.hasBattery || info.isCharging || info.level >= 20) lowBatteryWarned=false;
    if (info.hasBattery && ga36LowBattery(info.level,info.isCharging) && !lowBatteryWarned) {
        lowBatteryWarned=true;
        mWindow->displayNotificationMessage(_("LOW BATTERY. SAVE YOUR GAME AND CONNECT THE CHARGER."),10000);
    }
''');p.write_text(t)
p=s/'es-app/src/main.cpp';t=p.read_text()
a=t.index('\t\t*errorString = "IT LOOKS');b=t.index(';',a)+1
t=t[:a]+'''        static std::string configError;
        configError = _("GAME SYSTEM CONFIGURATION IS INVALID. CHECK ES_SYSTEMS.CFG.");
        *errorString = configError.c_str();'''+t[b:]
a=t.index('\t\t*errorString = "WE CAN');b=t.index(';',a)+1
t=t[:a]+'''        static std::string noGames;
        noGames = _("NO GAMES FOUND. COPY A COMPATIBLE GAME TO ITS FOLDER ON EASYROMS AND RESTART THE MENU.");
        *errorString = noGames.c_str();'''+t[b:]
line='\tLog::init();'
assert line in t;t=t.replace(line,line+'\n    LOG(LogInfo) << "GA36 locale: " << _("MAIN MENU");',1);p.write_text(t)
p=s/'resources/locale/pt/emulationstation2.po';t=p.read_text()
translations={
'BATTERY':'BATERIA','UNAVAILABLE':'INDISPONÍVEL','CHARGING':'CARREGANDO',
'AUDIO OUTPUT':'SAÍDA DE ÁUDIO','SPEAKER':'ALTO-FALANTE','HEADPHONES':'FONES DE OUVIDO',
'AUDIO OUTPUT CHANGE FAILED':'NÃO FOI POSSÍVEL ALTERAR A SAÍDA DE ÁUDIO.',
'LOW BATTERY. SAVE YOUR GAME AND CONNECT THE CHARGER.':'BATERIA BAIXA. SALVE O JOGO E CONECTE O CARREGADOR.',
'GAME SYSTEM CONFIGURATION IS INVALID. CHECK ES_SYSTEMS.CFG.':'CONFIGURAÇÃO DOS SISTEMAS INVÁLIDA. VERIFIQUE O ARQUIVO ES_SYSTEMS.CFG.',
'NO GAMES FOUND. COPY A COMPATIBLE GAME TO ITS FOLDER ON EASYROMS AND RESTART THE MENU.':'NENHUM JOGO ENCONTRADO. COPIE UM JOGO COMPATÍVEL PARA A PASTA DO CONSOLE EM EASYROMS E REINICIE O MENU.'}
import re
for key,value in translations.items():
    pattern=r'(?m)^msgid '+re.escape(json.dumps(key))+r'\nmsgstr "[^"\n]*"'
    entry='msgid '+json.dumps(key,ensure_ascii=False)+'\nmsgstr '+json.dumps(value,ensure_ascii=False)
    if re.search(pattern,t):t=re.sub(pattern,lambda m:entry,t)
    else:t+='\n'+entry+'\n'
t=t.replace('CONFIGURAÇÕES DE EXIBIÇÃO E INFORMAÇÂO','TELA E BATERIA').replace('CONFIGURAÇÕES DO INTERFACE','CONFIGURAÇÕES DA INTERFACE').replace('CONFIGURAR A ENTRADA','CONFIGURAR CONTROLE')
p.write_text(t)
print('GA36 runtime patches applied.')

import runpy
runpy.run_path(str(Path(__file__).with_name('normalize-catalog.py')))['normalize'](p)
