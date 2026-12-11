FROM darkos-ga36:integration-prototype
COPY --chmod=755 overlay /
RUN chmod 644 /etc/asound.conf /etc/systemd/system/ga36-audio.service && \
    systemctl mask alsa-restore.service alsa-state.service && \
    systemctl enable ga36-audio.service
RUN python3 - <<'PY'
import xml.etree.ElementTree as ET
p='/home/player/.emulationstation/es_settings.cfg'
t=ET.parse(p)
for name,value in [('AudioCard','hw:GA36mbAudio'),('AudioDevice','Headphone')]:
    old=t.getroot().find("string[@name='%s']"%name)
    if old is None: old=ET.SubElement(t.getroot(),'string',name=name)
    old.set('value',value)
t.write(p,encoding='utf-8',xml_declaration=True)
PY

RUN chmod 755 /usr/local/bin/ga36-volume-keys && chmod 644 /etc/systemd/system/ga36-volume-keys.service && systemctl enable ga36-volume-keys.service
